#!/usr/bin/env python3
"""Inspect a committed release snapshot without running its build."""
import argparse
import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import frontmatter
import yaml

RELEASES = {"matt": "matt-codex", "pstack": "codex-noCloud"}
SOURCES = {"matt": "mattpocock-skills", "pstack": "cursor-plugins"}


class Blocked(Exception):
    """A dependency or a human decision is missing."""


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args, cwd=".", data=None):
    return subprocess.check_output(["git", *args], cwd=cwd, input=data, timeout=90)


def oid(spec, cwd="."):
    return git("rev-parse", "--verify", "--end-of-options", spec, cwd=cwd).decode().strip()


def read(spec, cwd="."):
    return git("show", spec, cwd=cwd).decode()


def files(tree, cwd="."):
    result = {}
    for row in git("ls-tree", "-rz", tree, cwd=cwd).split(b"\0"):
        if row:
            meta, name = row.split(b"\t", 1)
            result[name.decode()] = meta  # mode, type and Git object ID
    return result


def source(commit, name):
    path = f"sources/{name}"
    pin = oid(f"{commit}:{path}")
    if not (Path(path) / ".git").exists() or oid("HEAD", path) != pin:
        raise Blocked(f"Initialize {path} at {pin}")
    print(path, pin)
    return path, pin


def blob_id(data):
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def replace_meta_object(meta, object_id):
    parts = meta.split()
    return b" ".join(parts[:2] + [object_id.encode()])


def extraction(suite, commit, result):
    path, pin = source(commit, SOURCES[suite])
    if suite == "matt":
        manifest = json.loads(read(f"{pin}:.claude-plugin/plugin.json", path))
        paths = [p.removeprefix("./") for p in manifest["skills"]]
        copies = {Path(p).name: p for p in paths}
        require(copies and len(copies) == len(paths), "Empty or duplicate Matt selection")
        for name in ("writing-beats", "writing-fragments", "writing-shape"):
            copies.setdefault(name, f"skills/in-progress/{name}")
    else:
        copies = {k: f"harness/pstack/claude-code/{k}" for k in ("skills", "agents")}
        for name in ("deslop", "control-ui", "control-cli", "verify-this"):
            copies[f"skills/{name}"] = f"cursor-team-kit/skills/{name}"
    expected = {}
    for dest, src in copies.items():
        for name, meta in files(f"{pin}:{src}", path).items():
            key = f"{dest}/{name}"
            require(key not in expected, f"Extraction collision at {key}")
            expected[key] = meta
    setup_prefix = "skills/setup-pstack/"
    for key in list(expected):
        if key.startswith(setup_prefix):
            del expected[key]
    mine = f"{commit}:sources/mine/setup-pstack-models"
    for name, meta in files(mine).items():
        key = f"{setup_prefix}{name}"
        if name == "SKILL.md":
            text = read(f"{mine}/{name}").replace(
                "name: setup-pstack-models",
                "name: setup-pstack\ndisable-model-invocation: true",
                1,
            ).encode()
            meta = replace_meta_object(meta, blob_id(text))
        expected[key] = meta
    actual = files(result)
    diff = sorted(k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k))
    require(not diff, f"Source and extraction differ at {diff}")
    print(f"Matched {len(actual)} files including modes")
    return pin


def skills(suite, result):
    return result + (":skills" if suite == "pstack" else "")


def names(tree):
    return set(git("ls-tree", "--name-only", tree).decode().splitlines())


def policies(tree, selected):
    entries = files(tree)
    paths = [f"{name}/{part}" for name in sorted(selected)
             for part in ("SKILL.md", "agents/openai.yaml")]
    for path in paths:
        require(path in entries and entries[path].startswith(b"100"), f"Missing regular file {path}")
    ids = [entries[p].split()[-1] for p in paths]
    # Read all metadata in one Git process.
    data = git("cat-file", "--batch", data=b"\n".join(ids) + b"\n")
    offset = 0
    for path in paths:
        end = data.index(b"\n", offset)
        offset = end + 1 + int(data[offset:end].split()[-1])
        text = data[end + 1:offset].decode()
        offset += 1
        if path.endswith("SKILL.md"):
            ok = frontmatter.loads(text).get("disable-model-invocation") is True
        else:
            doc = yaml.safe_load(text)
            ok = (isinstance(doc, dict) and isinstance(doc.get("policy"), dict)
                  and doc["policy"].get("allow_implicit_invocation") is False)
        require(ok, f"Invalid invocation policy in {path}")
    print(f"Both invocation flags set on {len(selected)} skills")


def build_rows(commit, suite):
    plan = read(f"{commit}:releases/{RELEASES[suite]}/orchestration.md")
    require(plan.count("## Build\n") == 1, "Expected one Build section")
    table = plan.split("## Build\n")[1].split("\n## ", 1)[0]
    rows = []
    for line in table.splitlines():
        if not line.startswith("|") or line.startswith(("| Step ", "| ---")):
            continue
        link, start, end = line.strip("|").split("|")
        match = re.search(rf"stages/{suite}/([\w-]+)/requirements\.md\)", link)
        require(match and end.strip().startswith("`"), f"Unrecognized step {line}")
        stage, dest = match[1], end.split("`")[1].rstrip("/")
        if stage == "codex-naming-map":
            require(end.strip() == "`output/`", "The naming stage must write directly to output/")
        if rows:
            require(start.strip().startswith(f"`{rows[-1][1]}/`"), f"{stage}: wrong input")
        for doc in ("requirements.md", "verification.md"):
            oid(f"{commit}:stages/{suite}/{stage}/{doc}")
        rows.append((stage, dest))
    stages = {stage for stage, _ in rows}
    require(rows and rows[0][0] == "extract" and len(stages) == len(rows)
            and "codex-skill-invocation" in stages, "Check the build table")
    if suite == "pstack":
        require(rows[-1] == ("codex-naming-map", "output"),
                "The naming stage must write directly to output/")
        for doc in ("requirements.md", "verification.md"):
            oid(f"{commit}:stages/pstack/check/{doc}")
    return rows


def record(work, stage):
    try:
        return read(f"{work}/verification/{stage}/result.md")
    except subprocess.CalledProcessError as exc:
        raise Blocked(f"Cannot read the {stage} verdict at this revision") from exc


def verdict(stage, report, **expected):
    for key, value in expected.items():
        fields = re.findall(rf"^- {key} `([^`\n]+)`$", report, re.M)
        require(fields == [value], f"{stage}: expected {key} {value}, got {fields}")
    require(re.search(r"^Independent (check|verification) passed on ", report, re.M),
            f"{stage}: inspect verdict")


def reviewed_map(work, report, source_tree):
    folder = f"{work}/codex-naming-map"
    path = f"{folder}/cursor-codex.md"
    current = frontmatter.loads(read(path))
    if current.get("status") != "reviewed":
        raise Blocked("Complete both internal reviews before generating the final files")
    rounds = re.findall(r"^- Review `(review_comments_\d{8}_\d{6}/\d+)`$", report, re.M)
    require(len(rounds) == 1, "Identify one review round for the naming map")
    prefix = f"{folder}/{rounds[0]}"
    draft = f"{prefix}-送检稿.md"
    require(frontmatter.loads(read(draft)).content == current.content,
            "Map changed since the two reviews")
    for label in ("写法", "完备性"):
        require(read(f"{prefix}-{label}.md").strip(), f"Missing review: {label}")
    decision = read(f"{prefix}-裁定.md")
    require(source_tree in decision and oid(draft) in decision, "Review covers a different draft or input")
    current_id = oid(path)
    verdict("codex-naming-map", report, Map=current_id)
    print("Reviewed map", current_id, rounds[0])


def release(commit, suite):
    root = f"releases/{RELEASES[suite]}"
    work = f"{commit}:{root}/processing"
    previous = None
    explicit = False
    for stage, dest in build_rows(commit, suite):
        report = record(work, stage)
        if stage == "codex-naming-map":
            reviewed_map(work, report, previous)
            result = oid(f"{commit}:{root}/{dest}")
        else:
            result = oid(f"{work}/{dest}")
        if previous is None:
            previous = extraction(suite, commit, result)
            selected = names(skills(suite, result))
        else:
            checked = subprocess.run([sys.executable, "tools/check_file_modes.py", previous, result],
                                     text=True, capture_output=True)
            require(checked.returncode == 0, checked.stdout + checked.stderr)
        verdict(stage, report, Input=previous, Result=result)
        print(f"{stage} {previous} -> {result}")
        if stage == "local-pr-fallback":
            selected.add("open-a-pr")
        if stage == "codex-heartbeat":
            require("make-bot-ui" in selected, "Check the heartbeat input")
            selected.remove("make-bot-ui")
        if stage == "codex-skill-tools":
            selected.add("create-skill")
        explicit |= stage == "codex-skill-invocation"
        tree = skills(suite, result)
        current = names(tree)
        require(current == selected, f"{stage}: skill set changed {current ^ selected}")
        if explicit:
            policies(tree, selected)
        previous = result
    actual = oid(f"{commit}:{root}/output")
    require(actual == previous, f"Output {actual} differs from last result {previous}")
    if suite == "pstack":
        final = record(work, "check")
        verdict("check", final, Result=actual, Evidence=oid(f"{work}/verification/codex-naming-map/result.md"))
        print("The final check covers this output and naming verdict.")
    print(f"Exact output tree {actual}")


def audit(commit):
    script = "skills/poteto-mode/scripts/worktree-audit.sh"
    book = "skills/poteto-mode/playbooks/worktree-cleanup.md"
    root = f"{commit}:releases/codex-noCloud/processing"
    if ("worktree-audit", "worktree-audit") not in build_rows(commit, "pstack"):
        raise Blocked("No worktree-audit stage at this revision")
    shell = os.getenv("VERIFY_BASH") or shutil.which("bash")
    if not shell or not shutil.which("jq"):
        raise Blocked("Put Bash and jq on PATH or select Git Bash with VERIFY_BASH")
    before, after = [oid(f"{root}/{p}") for p in ("role-models", "worktree-audit")]
    a, b = files(before), files(after)
    print(f"Audit {before} -> {after}")
    require(a.keys() == b.keys() and {p for p in a if a[p] != b[p]} == {script, book},
            "Expected changes only to the audit and cleanup playbook")
    require(b[script].startswith(b"100755 ") and all(a[p][:6] == b[p][:6] for p in a),
            "Check executable modes")
    with tempfile.TemporaryDirectory() as tmp:
        for name, spec in (("audit.sh", f"{after}:{script}"),
                           ("test.sh", f"{commit}:stages/pstack/worktree-audit/test.sh")):
            Path(tmp, name).write_bytes(git("show", spec))
        for command in (["-n", "audit.sh"], ["test.sh", "audit.sh"]):
            p = subprocess.run([shell, *command], cwd=tmp, capture_output=True, text=True, timeout=120)
            print(shell, *command, "exit", p.returncode, p.stdout, p.stderr)
            require(p.returncode == 0, "Audit fixture failed")
        require("Worktree audit checks passed." in p.stdout, "No fixture completion message")
    print("Simulated Git, clock, PRs and activity. No live thread coverage.")


def run(args, drive):
    require(Path.cwd() == Path(__file__).resolve().parents[4], "Run from the myStack root")
    commit = oid(args.ref + "^{commit}")
    if args.action == "doctor":
        print("Revision", commit, sys.version.split()[0], git("--version").decode().strip())
        drive(commit)
        return
    require(args.run and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.run),
            "Choose a run ID with --run")
    folder = Path(".agents/verify-mystack") / args.run
    require(folder.resolve() == Path.cwd() / folder, "Refusing redirected evidence path")
    folder.mkdir(parents=True, exist_ok=True)
    revision = folder / "revision.txt"
    try:
        with revision.open("x", encoding="ascii") as f:
            f.write(commit + "\n")
    except FileExistsError:
        require(revision.read_text(encoding="ascii").strip() == commit,
                "Choose a new run ID for another revision")
    proof = folder / f"{args.action}.txt"
    print(proof.resolve(), flush=True)
    with proof.open("x", encoding="utf-8") as log, contextlib.redirect_stdout(log):
        print(sys.orig_argv, "\nRevision", commit, flush=True)
        try:
            drive(commit)
        except Blocked as e:
            print("BLOCKED", e)
            raise
        except BaseException as e:
            print("FAIL", e)
            raise
        print("PASS", args.action)
    print("PASS", args.action)


def cli(parser, drive):
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--run")
    args = parser.parse_args()
    try:
        run(args, lambda commit: drive(args, commit))
    except Blocked as e:
        print(f"BLOCKED: {e}", file=sys.stderr)
        sys.exit(2)
    except (OSError, ValueError, subprocess.SubprocessError, yaml.YAMLError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)


def check(args, commit):
    if args.action == "doctor":
        for suite, name in SOURCES.items():
            source(commit, name)
            print(suite, [stage for stage, _ in build_rows(commit, suite)])
    elif args.action == "audit":
        audit(commit)
    else:
        release(commit, args.action)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["doctor", "matt", "pstack", "audit"])
    cli(parser, check)
