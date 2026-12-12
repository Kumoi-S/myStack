#!/usr/bin/env python3
"""Verify all seven coding tasks locally and, on request, on private PR refs."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import sandbox_pr
from app_threads import Server
from verify import Blocked, cli, files, git, require, source

PIN = "6f46d7c3712164276caef3102ddc07a1310e6276"
# Only these files can vary. Tests and build files always come from the pin.
# Test counts cover both languages of task 10.
TASKS = {
    "00-smoke-test": (("math_utils.py",), {"py": 2}),
    "01-python-bugfix-csv": (("csv_parser.py",), {"py": 8}),
    "04-python-feature-pagination": (("store.py",), {"py": 10}),
    "05-typescript-scratch-task-queue": (("task_queue.js",), {"js": 8}),
    "07-python-refactor-monolith": (("processor.py",), {"py": 12}),
    "09-c-multifile-segfault": (("hashmap.c",), {"c": 8}),
    "10-fullstack-angular-python": (("api.py", "todo_service.js"), {"py": 10, "js": 7}),
}


def inputs(commit):
    path, pin = source(commit, "coding-agent-benchmark")
    require(pin == PIN, "Review the task files and test counts before changing the benchmark pin")
    prompts, parent, tests = {}, {}, {}
    for task in TASKS:
        tree = f"{pin}:tasks/{task}"
        for name in files(tree, path):
            if name == "prompt.md":
                prompts[task] = git("show", f"{tree}/{name}", cwd=path)
            elif name.startswith(("repo/", "tests/")):
                folder, leaf = name.split("/", 1)
                dest = parent if folder == "repo" else tests
                dest[f"{task}/{leaf}"] = git("show", f"{tree}/{name}", cwd=path)
    print("Reviewed tasks", *TASKS)
    return prompts, parent, tests


def prepare(root, prompts, parent):
    root.mkdir()
    for task, prompt in prompts.items():
        (root / task / "repo").mkdir(parents=True)
        (root / task / "prompt.md").write_bytes(prompt)
    for path, content in parent.items():
        task, leaf = path.split("/")
        (root / task / "repo" / leaf).write_bytes(content)
    print("Worker copies", root.resolve())


def candidates(root, parent):
    head = {}
    for task, (editable, _) in TASKS.items():
        repo = root / task / "repo"
        expected = {p.split("/")[1] for p in parent if p.startswith(task + "/")}
        require(repo.is_dir() and repo.resolve() == repo.absolute(), f"Missing or redirected {task}")
        require({p.name for p in repo.iterdir()} == expected, f"Unexpected file list for {task}")
        for name in sorted(expected):
            p = repo / name
            require(p.is_file() and p.resolve() == p.absolute(), f"Invalid source {p}")
            key = f"{task}/{name}"
            head[key] = p.read_bytes()
            require((head[key] != parent[key]) == (name in editable),
                    f"{key}: change only the requested source files and complete every task")
    return head


def digest(head):
    result = hashlib.sha256()
    for key, content in sorted(head.items()):
        result.update(key.encode() + b"\0" + hashlib.sha256(content).digest())
    return result.hexdigest()


def tools(jest):
    if not importlib.util.find_spec("pytest"):
        raise Blocked("Run with pytest available to this Python interpreter")
    for name in ("node", "gcc", "make"):
        if not shutil.which(name):
            raise Blocked(f"Missing {name} on PATH")
    if not jest or not jest.is_file():
        raise Blocked("Specify --jest with the path to the Jest 29 bin/jest.js file")
    jest = jest.resolve()
    version = subprocess.check_output(["node", jest, "--version"], text=True, timeout=20).strip()
    require(version.startswith("29."), "The pinned tasks require Jest 29")
    print("Jest", version)
    return jest


def execute(folder, command):
    # These are reviewed solutions. A temporary directory is not an OS sandbox.
    env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "ComSpec", "PATHEXT")
           if k in os.environ}
    env.update({k: str(folder) for k in ("HOME", "USERPROFILE", "TMP", "TEMP", "TMPDIR")})
    proc = subprocess.run(command, cwd=folder, env=env, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=120,
                          text=True, encoding="utf8", errors="replace")
    output = proc.stdout + proc.stderr
    print("exit", proc.returncode, *command, "\n", output, flush=True)
    return proc.returncode, output


def grade(folder, task, lang, count, jest, original):
    """Require a real failing control and a complete green run, never an empty suite."""
    if lang == "py":
        code, log = execute(folder, [sys.executable, "-I", "-B", "-m", "pytest",
                                     "-q", "--tb=short", "-p", "no:cacheprovider",
                                     "--disable-plugin-autoload", "--junitxml=report.xml", "tests"])
        if original and task.startswith("07-"):
            require(code == 2 and "cannot import name 'CsvReader'" in log,
                    "Expected the original missing CsvReader at collection")
            return "missing CsvReader"
        cases = ET.parse(folder / "report.xml").findall(".//testcase")
        require(not any(c.find("skipped") is not None or c.find("error") is not None for c in cases),
                "Python tests skipped or errored")
        failed = sum(c.find("failure") is not None for c in cases)
        passed = len(cases) - failed
    elif lang == "js":
        code, _ = execute(folder, ["node", jest, "--ci", "--no-cache", "--runInBand",
                                   "--json", "--outputFile=report.json", "tests"])
        report = json.loads((folder / "report.json").read_text(encoding="utf8"))
        require(report["numTotalTests"] == count and not report["numRuntimeErrorTestSuites"],
                "Jest did not run the full test suite")
        passed, failed = report["numPassedTests"], report["numFailedTests"]
    else:
        code, log = execute(folder, ["make", "test"])
        if original:
            require(code != 0 and "./test_runner" in log
                    and re.search(r"Segmentation fault|Aborted|Error -107374(1819|0940)|"
                                  r"double free|invalid pointer|free\(\):|Assertion .*failed", log, re.I),
                    "Expected the original compiled hashmap program to fail at runtime")
            return "runtime failure"
        require(code == 0 and f"Results: {count}/{count} passed" in log
                and log.count("[PASS]") == count, "Incomplete C results")
        return f"{count}/{count}"
    require(passed + failed == count, f"Expected {count} completed tests")
    require((code == 1 and failed > 0) if original else (code == 0 and passed == count),
            "Unexpected control or candidate result")
    return f"{passed}/{count}"


def expected_results():
    for task, (_, groups) in TASKS.items():
        for lang, count in groups.items():
            if task.startswith("07-"):
                control = "missing CsvReader"
            elif lang == "c":
                control = "runtime failure"
            else:
                control = "(?:" + "|".join(str(n) for n in range(count)) + f")/{count}"
            yield rf"RESULT {task} {lang} parent {control}"
            yield f"RESULT {task} {lang} head {count}/{count}"


def check_evidence(lines):
    results = [line for line in lines if line.startswith("RESULT ")]
    expected = list(expected_results())
    require(len(results) == len(expected) and all(
        re.fullmatch(pattern, line) for pattern, line in zip(expected, results)
    ), "Incomplete or unexpected test results")


def exercise(parent, head, tests, jest):
    failures = []
    results = []
    for task, (_, groups) in TASKS.items():
        for lang, count in groups.items():
            for label, code in (("parent", parent), ("head", head)):
                print(task, lang, label, flush=True)
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        root = Path(tmp)
                        (root / "tests").mkdir()
                        for dest, inputs_ in [(root, code), (root / "tests", tests)]:
                            for key, content in inputs_.items():
                                if key.startswith(task + "/"):
                                    path = dest / key.split("/")[1]
                                    path.write_bytes(content)
                                    path.chmod(0o444)
                        result = grade(root, task, lang, count, jest, label == "parent")
                        for path in (root / "tests").iterdir():
                            require(not path.is_symlink(), "Redirected test")
                        actual = {f"{task}/{p.name}": p.read_bytes()
                                  for p in (root / "tests").iterdir() if p.is_file()}
                        require(actual == {k: v for k, v in tests.items() if k.startswith(task + "/")},
                                "The verifier's tests changed during execution")
                    results.append(f"RESULT {task} {lang} {label} {result}")
                    print(results[-1])
                except (OSError, ValueError, KeyError, ET.ParseError, subprocess.SubprocessError) as exc:
                    failures.append(f"{task} {lang} {label}: {exc}")
                    print("ERROR", failures[-1])
    require(not failures, "\n".join(failures))
    check_evidence(results)
    print("All seven tasks passed on the candidate. All eight original controls failed as expected.")


def require_local(proof, commit, fingerprint):
    lines = (proof / "suite.txt").read_text(encoding="utf8").splitlines()
    require(lines[1:3] == [f"Revision {commit}", f"sources/coding-agent-benchmark {PIN}"],
            "Local tests cover a different commit or benchmark")
    check_evidence(lines)
    require(lines[-2:] == [f"Candidate SHA256 {fingerprint}", "PASS suite"],
            "Run the full local suite on these same candidates before the private PR")


def receipt(proof, state, commit, fingerprint):
    data = json.loads((proof / "threads.json").read_text(encoding="utf8"))
    jobs = data["tasks"]
    require(set(jobs) == set(TASKS) and all(
        job["status"] == "completed" and job["thread"] and job["turn"] for job in jobs.values())
        and len({j["thread"] for j in jobs.values()}) == len(TASKS)
        and len({j["turn"] for j in jobs.values()}) == len(TASKS),
        "Expected one distinct completed thread and turn per task")
    require(data["revision"] == state["revision"] == commit and data["pin"] == PIN
            and data["id"] == state["id"] and data["base"] == state["refs"]["main"]
            and data["digest"] == fingerprint and data["model"] and data["effort"],
            "Thread evidence does not match this repository, revision or solution")
    lines = (proof / "threads.txt").read_text(encoding="utf8").splitlines()
    require(lines[-1:] == ["PASS threads"], "Thread drive did not finish")


def dispatch(args, proof, account, commit, prompts, parent):
    require(not (proof / "repo.json").exists() and not (proof / "candidates").exists(),
            "Use a fresh run ID. Never reuse a repository or candidates.")
    state = None
    try:
        with tempfile.TemporaryDirectory() as tmp, Server(tmp) as server:
            server.doctor(args.model, args.effort)
            state = sandbox_pr.create(proof, account, commit)
            sandbox_pr.identify(account, state)
            work = sandbox_pr.seed(proof, state, Path(tmp), parent, TASKS)
            jobs = server.solve(work, prompts, TASKS, args.model, args.effort)
            root = proof / "candidates"
            prepare(root, prompts, parent)
            for task, folder in work.items():
                names = {p.split("/")[1] for p in parent if p.startswith(task + "/")}
                require({p.name for p in folder.iterdir()} == names, f"Unexpected files in {task}")
                for path in folder.iterdir():
                    require(path.is_file() and path.resolve() == path.absolute()
                            and path.stat().st_nlink == 1, f"Redirected source in {task}")
                    (root / task / "repo" / path.name).write_bytes(path.read_bytes())
            fingerprint = digest(candidates(root, parent))
            data = dict(revision=commit, pin=PIN, id=state["id"], base=state["refs"]["main"],
                        model=args.model, effort=args.effort, tasks=jobs, digest=fingerprint)
            (proof / "threads.json").write_text(json.dumps(data, indent=2), encoding="utf8")
            print("Review candidate SHA256", fingerprint)
    except BaseException:
        if state is not None:
            sandbox_pr.cleanup(account, state)
        raise


def check(args, commit):
    proof = Path(".agents/verify-mystack") / (args.run or "")
    if args.action != "suite":
        account = sandbox_pr.preflight()
    if args.action in ("pr", "cleanup"):
        state = json.loads((proof / "repo.json").read_text(encoding="utf8"))
        require(state["revision"] == commit, "Wrong run revision")
        if args.action == "cleanup":
            sandbox_pr.cleanup(account, state)
            return
    prompts, parent, tests = inputs(commit)
    jest = tools(args.jest)
    if args.action in ("doctor", "threads"):
        if not args.model or not args.effort or not shutil.which("codex"):
            raise Blocked("Check codex on PATH and specify the confirmed --model and --effort")
        if args.action == "doctor":
            with tempfile.TemporaryDirectory() as tmp, Server(tmp) as server:
                server.doctor(args.model, args.effort)
        else:
            dispatch(args, proof, account, commit, prompts, parent)
        return
    head = candidates(proof / "candidates", parent)
    fingerprint = digest(head)
    if args.action == "suite":
        require(args.reviewed == fingerprint, "Review the candidate files and specify --reviewed SHA256")
        exercise(parent, head, tests, jest)
    elif args.action == "pr":
        receipt(proof, state, commit, fingerprint)
        require_local(proof, commit, fingerprint)
        sandbox_pr.identify(account, state)
        try:
            sandbox_pr.private_pr(proof, state, parent, head,
                                  lambda before, after: exercise(before, after, tests, jest))
        finally:
            sandbox_pr.cleanup(account, state)
    print("Candidate SHA256", fingerprint)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["doctor", "threads", "suite", "pr", "cleanup"])
    parser.add_argument("--jest", type=Path, help="Path to Jest 29 bin/jest.js")
    parser.add_argument("--model", help="Confirmed app-server model ID")
    parser.add_argument("--effort", help="Confirmed reasoning effort")
    parser.add_argument("--reviewed", help="SHA256 of the solutions reviewed before local execution")
    cli(parser, check)
