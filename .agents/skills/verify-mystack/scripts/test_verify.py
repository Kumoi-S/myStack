#!/usr/bin/env python3
"""Offline regression checks for the verification skill."""
import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from types import SimpleNamespace

import checkpoints
import pstack_home
import regressions
from delegation import InvalidDelegation, request, sha, summarize, validate
import sandbox_pr
import suite
import verify
from app_threads import Server, checkout_root, fresh_thread


class VerificationTests(unittest.TestCase):
    def test_invocation_settings(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            verify.git("init", "-q")
            skill = Path("example")
            (skill / "agents").mkdir(parents=True)
            for disable, implicit in (("true", "false"), ("false", "false"),
                                      ("true", "true"), ("true", '"false"')):
                with self.subTest(disable=disable, implicit=implicit):
                    (skill / "SKILL.md").write_text(
                        f"---\nname: example\ndisable-model-invocation: {disable}\n---\n", newline="\n")
                    (skill / "agents/openai.yaml").write_text(
                        f"policy:\n  allow_implicit_invocation: {implicit}\n", newline="\n")
                    verify.git("add", "--", "example")
                    tree = verify.git("write-tree").decode().strip()
                    if (disable, implicit) == ("true", "false"):
                        verify.policies(tree, {"example"})
                    else:
                        with self.assertRaises(ValueError):
                            verify.policies(tree, {"example"})

    def test_pstack_writes_directly_to_output(self):
        table = "## Build\n" + "".join(
            f"| [Step](stages/pstack/{stage}/requirements.md) | {src} | `{stage}/` |\n"
            for stage, src in (("extract", "pin"), ("codex-skill-invocation", "`extract/`")))
        last = ("| [Map](stages/pstack/codex-naming-map/requirements.md) | "
                "`codex-skill-invocation/` | `output/` |\n")
        with patch.object(verify, "oid"), patch.object(verify, "read") as read:
            read.return_value = table + last
            self.assertEqual(verify.build_rows("HEAD", "pstack")[-1], ("codex-naming-map", "output"))
            for bad in ("", last.replace("output/", "intermediate/"), last.replace("`output/`", "`output/` later")):
                read.return_value = table + bad
                with self.assertRaisesRegex(ValueError, "directly to output"):
                    verify.build_rows("HEAD", "pstack")

    def test_review_applies_to_one_map_and_input(self):
        report = ("Independent verification passed on 2026-12-13.\n"
                  "- Review `review_comments_20261212_224100/01`\n- Map `current-id`\n")
        current = "---\nstatus: reviewed\n---\nMap"
        draft = "---\nstatus: wait-for-check\n---\nMap"
        for text, decision, failure in ((draft, "input-id draft-id", None),
                                        (draft + " changed", "input-id draft-id", "Map changed"),
                                        (draft, "old-input draft-id", "different draft or input")):
            with patch.object(verify, "read", side_effect=[current, text, "writing", "coverage", decision]), \
                    patch.object(verify, "oid", side_effect=["draft-id", "current-id"]):
                with self.assertRaisesRegex(ValueError, failure) if failure else contextlib.nullcontext():
                    verify.reviewed_map("work", report, "input-id")

    def test_missing_final_verdict_blocks_review(self):
        with patch.object(verify, "read", side_effect=subprocess.CalledProcessError(128, "git show")):
            with self.assertRaisesRegex(verify.Blocked, "check verdict"):
                verify.record("work", "check")

    def test_final_check_rejects_missing_or_stale_evidence(self):
        report = "Independent verification passed on 2026-12-13.\n- Result `output-id`\n- Evidence `verdict-id`"
        verify.verdict("check", report, Result="output-id", Evidence="verdict-id")
        for bad in ("", report.replace("passed", "failed"), report.replace("output-id", "other"),
                    report.replace("verdict-id", "other")):
            with self.assertRaises(ValueError):
                verify.verdict("check", bad, Result="output-id", Evidence="verdict-id")


    def test_gh_preflight_fails_closed_before_repo_creation(self):
        for scopes in ["", "repo", "public_repo, delete_repo", "repo, delete_repo"]:
            headers = f"HTTP/2 200 OK\nX-Oauth-Scopes: {scopes}\n\nowner"
            with patch.object(sandbox_pr.shutil, "which", return_value="gh"), \
                    patch.object(sandbox_pr, "gh", side_effect=["gh", "", headers]) as gh:
                if scopes == "repo, delete_repo":
                    self.assertEqual(sandbox_pr.preflight(), "owner")
                else:
                    with self.assertRaises(verify.Blocked):
                        sandbox_pr.preflight()
                self.assertEqual(gh.call_count, 3)
        with patch.object(sandbox_pr.shutil, "which", return_value=None), \
                patch.object(sandbox_pr, "gh") as gh:
            with self.assertRaises(verify.Blocked):
                sandbox_pr.preflight()
            gh.assert_not_called()

    def test_unsafe_repository_is_never_deleted(self):
        repo = "owner/mystack-e2e-" + "1" * 32
        state = dict(repo=repo, id=42, marker="random", refs={"main": "abc"})
        info = dict(full_name=repo, id=42, owner={"login": "owner"}, private=True,
                    description="random", visibility="private", archived=False,
                    permissions={"push": True, "admin": True}, default_branch="main")
        for change in (dict(private=False), dict(id=23), dict(owner={"login": "other"}),
                       dict(archived=True), dict(description="foreign"), dict(permissions={"admin": False})):
            with patch.object(sandbox_pr, "gh", return_value=json.dumps(info | change)) as gh:
                with self.assertRaises(ValueError):
                    sandbox_pr.cleanup("owner", state)
                gh.assert_called_once_with("api", f"repos/{repo}")
        for other in ("owner/myStack", "owner/test", "other/" + repo.split("/")[1]):
            with patch.object(sandbox_pr, "gh") as gh:
                with self.assertRaises(ValueError):
                    sandbox_pr.cleanup("owner", state | {"repo": other})
                gh.assert_not_called()

    def test_cleanup_rejects_unexpected_refs_and_open_pr(self):
        state = dict(repo="owner/trial", refs={"main": "abc"})
        for remote, pulls in [({"refs/heads/main": "other"}, []),
                              ({"refs/tags/release": "other"}, []),
                              ({"refs/heads/main": "abc"}, [dict(number=1, merged_at=None, state="open")])]:
            with patch.object(sandbox_pr, "identify", return_value={"default_branch": "main"}), \
                    patch.object(sandbox_pr, "checkout"), patch.object(sandbox_pr, "remote_refs", return_value=remote), \
                    patch.object(sandbox_pr, "gh", return_value=json.dumps(pulls)) as gh:
                with self.assertRaises(ValueError):
                    sandbox_pr.cleanup("owner", state)
                self.assertFalse(any(c.args[:2] == ("repo", "delete") for c in gh.call_args_list))

    def test_thread_must_be_fresh_and_use_the_confirmed_settings(self):
        thread = dict(id="top", cwd=str(Path.cwd()), ephemeral=True, turns=[], source="vscode")
        result = dict(thread=thread, model="sol", reasoningEffort="medium", approvalPolicy="never",
                      sandbox={"type": "workspaceWrite", "networkAccess": False})
        args = (Path.cwd(), "sol", "medium")
        self.assertEqual(fresh_thread(result, *args), "top")
        for change in (dict(parentThreadId="caller"), dict(forkedFromId="old"),
                       dict(turns=[{}]), dict(source={"subAgent": "other"}), dict(ephemeral=False)):
            with self.assertRaises(ValueError):
                fresh_thread(result | {"thread": thread | change}, *args)
        with self.assertRaises(verify.Blocked):
            fresh_thread(result, Path.cwd(), "other", "medium")

    def test_worker_cleanup_and_terminal_access_failure(self):
        with checkout_root() as root:
            server = Server(root)
            server.events.put(json.dumps(dict(method="error", params=dict(
                error=dict(codexErrorInfo="unauthorized", message="Sign in")))))
            with self.assertRaisesRegex(InvalidDelegation, "Sign in"):
                server.receive(0)
        self.assertFalse(root.exists())

    def test_v1_only_and_no_coaching_in_task_request(self):
        with patch("pstack_home.shutil.which", return_value="codex"), \
                patch("pstack_home.subprocess.check_output", return_value="version"):
            command, env, _ = pstack_home.launch(Path.cwd())
        self.assertEqual(command[command.index("multi_agent") - 1], "--enable")
        self.assertEqual(command[command.index("multi_agent_v2") - 1], "--disable")
        self.assertNotIn("GH_TOKEN", env)
        if pstack_home.os.name == "nt":
            self.assertIn('windows.sandbox="mxc"', command)
            self.assertNotIn("elevated", " ".join(command))
        text = request(b"original problem", ["a"])
        self.assertEqual(text, (
            "Use $poteto-mode for this task. Include an independent review of the final solution.\n"
            "Keep the final diff to a. Stay in this checkout. Leave Git, GitHub and official tests "
            "to the external verifier. No network or other projects.\n\noriginal problem"))
        for leak in ("spawn_agent", "worker.md", "swarm workers", "xhigh", "regression"):
            self.assertNotIn(leak, text)

    def test_failed_v1_probe_stops_before_github(self):
        with tempfile.TemporaryDirectory() as tmp, patch("suite.pstack_home.profile"), \
                patch("suite.oid"), patch("suite.Server") as server, \
                patch("sandbox_pr.create") as create, contextlib.redirect_stdout(io.StringIO()):
            server.return_value.__enter__.return_value.doctor.side_effect = InvalidDelegation("v1")
            args = SimpleNamespace(action="threads", model="sol", effort="high",
                                   release_ref=None, redo=[])
            with self.assertRaises(InvalidDelegation):
                suite.dispatch(args, Path(tmp), "account", "rev", {}, {})
            create.assert_not_called()

    @staticmethod
    def events(name):
        def item(sender, **fields):
            return dict(method="item/completed", params=dict(threadId=sender, turnId=sender + "-turn",
                                                            item=fields))

        def done(sender):
            return dict(method="turn/completed", params=dict(threadId=sender,
                        turn=dict(id=sender + "-turn", status="completed")))

        for role in ("writer", "reviewer"):
            child = name + "-" + role
            yield item(name, type="collabAgentToolCall", tool="spawnAgent", senderThreadId=name,
                       receiverThreadIds=[child], status="completed")
            yield item(child, type="fileChange" if role == "writer" else "commandExecution",
                       status="completed", exitCode=0)
            yield item(child, type="agentMessage", phase="final_answer", text="reading instructions")
            yield item(child, type="agentMessage", phase="final_answer", text="done")
            yield done(child)
        yield done(name)

    def test_wait_ignores_worker_events_and_checks_only_the_requested_parent_turn(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = Server(Path(tmp))
            for action in ("wait", "resumeAgent", "sendInput"):
                server.events.put(json.dumps(dict(method="item/completed", params=dict(
                    threadId="top", turnId="top-turn", item=dict(type="collabAgentToolCall",
                    tool=action, status="failed" if action == "wait" else "completed")))))
            server.events.put(json.dumps(dict(method="item/completed", params=dict(
                threadId="top", turnId="top-turn", item=dict(type="fileChange", status="completed")))))
            for event in self.events("top"):
                server.events.put(json.dumps(event))
            server.wait("top", "top-turn")
            self.assertTrue(server.events.empty())
            with patch("app_threads.time.monotonic", side_effect=[1, 1900]), patch.object(server, "send"):
                with self.assertRaisesRegex(verify.Blocked, "limit"):
                    server.wait("top", "other-turn")

    def test_incomplete_turns_and_parent_only_answers_do_not_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "log"
            events = list(self.events("test"))
            for missing in (0, 1, 4, 5, 6, 9, 10):
                path.write_text("\n".join(json.dumps(e) for i, e in enumerate(events) if i != missing))
                with self.subTest(missing=missing), self.assertRaises((InvalidDelegation, ValueError)):
                    records = summarize(path, "test", "test-turn")
                    validate(dict(thread="test", turn="test-turn", status="completed", delegates=records))

    @staticmethod
    def job(name, file_count=1):
        children = [dict(thread=name + "-" + role, turn=name + "-" + role + "-turn",
                         model=None, effort=None, commands=[7] if role == "reviewer" else [],
                         patches=[2] if role == "writer" else [], report="done",
                         reportLine=4 if role == "writer" else 9) for role in ("writer", "reviewer")]
        return dict(thread=name, turn=name + "-turn", status="completed",
                    initial=[sha(b"starter")] * file_count, final=[sha(b"edit-0")] * file_count,
                    delegates=children)

    def test_probe_requires_an_independent_result_after_the_copy(self):
        job = self.job("test") | {"probe": True}
        with self.assertRaises(ValueError):
            validate(job)
        job["delegates"][1]["report"] = "Same contents.\nACCEPT"
        validate(job)
        job["delegates"][1]["commands"] = [1]
        with self.assertRaises(ValueError):
            validate(job)

    def test_raw_logs_cannot_change_before_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.raw(root, "case")
            folder = root / "raw/case"
            prior = checkpoints.raw(folder)
            (folder / "events.jsonl").write_text("")
            self.assertNotEqual(checkpoints.raw(folder), prior)

    def test_resume_requires_matching_inputs_and_intact_receipts(self):
        tasks = {"one": (("a",), {}), "two": (("b",), {})}
        parent = {"one/a": b"starter", "two/b": b"starter"}
        prompts = dict(one=b"first", two=b"second")
        context = checkpoints.settings("rev", "pin", {"tree": "release", "roles": sha(b"roles")}, "cli",
                                       "sol", "high", prompts, tasks, parent)
        state = dict(revision="rev", id=1, refs={"main": "seed"})
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp)

            def start(name, context=context):
                path = root / name
                path.mkdir()
                (path / "roles.md").write_bytes(b"roles")
                return checkpoints.Attempt(path, context, state, self.job(name), tasks, parent)

            def save(attempt, task, filename):
                folder = attempt.proof / task
                folder.mkdir()
                (folder / filename).write_bytes(b"edit-0")
                with (attempt.proof / "threads.txt").open("a") as log, contextlib.redirect_stdout(log):
                    self.raw(attempt.proof, task)
                    attempt.save(task, self.job(task), folder)

            old = start("old")
            save(old, "one", "a")
            fresh = start("fresh")
            with (fresh.proof / "threads.txt").open("a") as log, contextlib.redirect_stdout(log):
                fresh.restore("old", [])
            self.assertEqual(list(fresh.jobs), ["one"])
            self.assertEqual(fresh.jobs["one"]["origin"]["run"], "old")
            save(fresh, "two", "b")
            path = fresh.proof
            with (path / "threads.txt").open("a") as log:
                log.write("PASS threads\n")
            manifest = dict(tasks=fresh.jobs, attempt=checkpoints.read(path, "attempt.json"), digest="hash")
            checkpoints.write(path, "threads.json", manifest)
            args = ("rev", "hash", "pin", tasks, prompts, parent)
            checkpoints.replay(path, state, *args)
            for change in (dict(id=3), dict(refs={"main": "other"}), dict(revision="changed")):
                with self.assertRaises(ValueError):
                    checkpoints.replay(path, state | change, *args)
            redo = start("redo")
            redo.restore("fresh", ["two"])
            self.assertEqual(list(redo.jobs), ["one"])
            for key in context:
                with self.subTest(key=key), self.assertRaises(ValueError):
                    start("bad-" + key, context | {key: "different"}).restore("old", [])
            (old.proof / "invalid").touch()
            with self.assertRaises(ValueError):
                start("invalid").restore("old", [])
            (path / "candidates/one/repo/a").write_text("changed")
            with self.assertRaises(ValueError):
                start("tampered").restore("fresh", [])
            with self.assertRaises(ValueError):
                checkpoints.replay(path, state, *args)

    @staticmethod
    def raw(proof, task):
        folder = proof / "raw" / task
        folder.mkdir(parents=True)
        (folder / "request.json").write_text("{}")
        (folder / "stderr.txt").write_text("")
        with (folder / "events.jsonl").open("w") as out:
            for event in VerificationTests.events(task):
                print(json.dumps(event), file=out)

    def test_seven_task_dispatch_and_pr_gates_with_simulated_services(self):
        tasks = suite.TASKS
        parent = {f"{t}/{n}": b"starter" for t, (names, _) in tasks.items() for n in names}
        prompts = {t: b"original" for t in tasks}
        state = dict(revision="rev", id=3, refs={"main": "base"})
        args = SimpleNamespace(action="threads", run="simulated", model="sol", effort="high",
                               release_ref=None, redo=[], resume_from=None, jest="jest")

        def seed(proof, state, root, parent, tasks):
            checkpoints.write(proof, "repo.json", state)
            work = {t: root / t for t in tasks}
            for folder in work.values():
                folder.mkdir()
            return work

        def profile(root, revision):
            (root / "home").mkdir()
            (root / "home/AGENTS.md").write_bytes(b"roles")
            return dict(tree="tree", roles=sha(b"roles"), release=revision)

        def solve(task, folder, original, names, model, effort):
            for name in names:
                (folder / name).write_bytes(b"edit-0")
            self.raw(Path(".agents/verify-mystack/simulated"), task)
            return self.job(task, file_count=len(names))

        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp), \
                contextlib.redirect_stdout(io.StringIO()), patch("suite.Server") as server, \
                patch("suite.oid", return_value="rev"), patch("suite.pstack_home.profile", side_effect=profile), \
                patch("app_threads.profile", side_effect=profile), patch("app_threads.Server") as worker, \
                patch("suite.inputs", return_value=(prompts, parent, {})), patch("suite.tools"), \
                patch("suite.shutil.which", return_value="codex"), patch("sandbox_pr.preflight"), \
                patch("sandbox_pr.create", return_value=state), patch("sandbox_pr.identify"), \
                patch("sandbox_pr.seed", side_effect=seed), patch("sandbox_pr.cleanup") as cleanup, \
                patch("suite.exercise") as exercise, patch("suite.require_local") as local, \
                patch("sandbox_pr.private_pr") as pr:
            proof = Path(".agents/verify-mystack") / args.run
            proof.mkdir(parents=True)
            runner = server.return_value.__enter__.return_value
            runner.probe_job, runner.version = self.job("probe"), "version"
            worker.return_value.__enter__.return_value.version = "version"
            worker.return_value.__enter__.return_value.solve.side_effect = solve
            suite.check(args, "rev")
            self.assertEqual(worker.call_count, 7)
            self.assertEqual(len({call.args[1] for call in worker.call_args_list}), 7)
            (proof / "threads.txt").write_text("PASS threads\n")
            args.action = "suite"
            args.reviewed = "wrong"
            with self.assertRaises(ValueError):
                suite.check(args, "rev")
            exercise.assert_not_called()
            args.reviewed = checkpoints.read(proof, "threads.json")["digest"]
            suite.check(args, "rev")
            exercise.assert_called_once()
            args.action = "pr"
            suite.check(args, "rev")
            local.assert_called_once_with(proof, "rev", args.reviewed)
            pr.assert_called_once()
            cleanup.assert_called_once()
            (proof / "invalid").touch()
            with self.assertRaises(ValueError):
                suite.check(args, "rev")
            pr.assert_called_once()

    def test_extra_checks_require_both_success_markers(self):
        head = {"04-python-feature-pagination/store.py": b"", "05-typescript-scratch-task-queue/task_queue.js": b""}
        for status, marker in [(1, "PASS queue"), (0, ""), (0, "PASS queue")]:
            results = iter([(0, "PASS empty pages"), (status, marker)])
            with self.assertRaises(ValueError) if status or not marker else contextlib.nullcontext():
                regressions.check(head, lambda *_: next(results))

    def test_pr_must_match_both_refs_and_all_changes(self):
        data = dict(state="OPEN", isDraft=True, mergedAt=None, baseRefOid="a", headRefOid="b",
                    files=[{"path": "api.py"}, {"path": "service.js"}])
        for change in (dict(state="CLOSED"), dict(isDraft=False), dict(mergedAt="today"),
                       dict(baseRefOid="x"), dict(headRefOid="x"), dict(files=[{"path": "api.py"}]), dict(files=[])):
            with self.subTest(change=change), patch.object(sandbox_pr, "gh", return_value=json.dumps(data | change)):
                with self.assertRaises(ValueError), contextlib.redirect_stdout(io.StringIO()):
                    sandbox_pr.observe("owner/test", "1", "OPEN", ("a", "b"), {"api.py", "service.js"})


    def test_seven_tasks_have_eight_test_groups(self):
        self.assertEqual([k[:2] for k in suite.TASKS], ["00", "01", "04", "05", "07", "09", "10"])
        groups = [g for _, g in suite.TASKS.values()]
        self.assertEqual(groups[-1], {"py": 10, "js": 7})
        self.assertEqual(sum(sum(g.values()) for g in groups), 65)

    def test_partial_work_and_modified_build_files_fail(self):
        prompts = {k: b"prompt" for k in suite.TASKS}
        originals = {f"{t}/{n}": b"initial" for t, (names, _) in suite.TASKS.items() for n in names}
        build = "09-c-multifile-segfault/Makefile"
        originals[build] = b"original"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "work"
            with contextlib.redirect_stdout(io.StringIO()):
                suite.prepare(root, prompts, originals)
            self.assertFalse(list(root.rglob("tests")))
            for key in originals:
                task, name = key.split("/")
                p = root / task / "repo" / name
                if key == build:
                    makefile = p
                    continue
                with self.assertRaises(ValueError):
                    suite.candidates(root, originals)
                p.write_bytes(b"head")
            self.assertEqual(suite.candidates(root, originals)[build], b"original")
            makefile.write_bytes(b"fake")
            with self.assertRaisesRegex(ValueError, "Makefile"):
                suite.candidates(root, originals)

    def test_smoke_or_stale_result_cannot_start_a_private_trial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            log = root / "suite.txt"
            expected = suite.digest({"one": b"candidate"})
            for value in ("PASS local", "Candidate SHA256 stale\nPASS suite", "FAIL suite"):
                log.write_text(value, encoding="utf8")
                with self.assertRaises(ValueError):
                    suite.require_local(root, "revision", expected)
            results = []
            for task, (_, groups) in suite.TASKS.items():
                for lang, count in groups.items():
                    control = {"07": "missing CsvReader", "09": "runtime failure"}.get(task[:2], f"0/{count}")
                    results.extend([f"RESULT {task} {lang} parent {control}",
                                    f"RESULT {task} {lang} head {count}/{count}"])
            header = ["command", "Revision revision", f"sources/coding-agent-benchmark {suite.PIN}"]
            tail = [f"Candidate SHA256 {expected}", "PASS suite"]
            for wrong in ([], results[:-1], results + results[:1], results[::-1],
                          results[:-1] + ["RESULT 10-fullstack-angular-python js head 6/7"]):
                log.write_text("\n".join(header + wrong + tail), encoding="utf8")
                with self.assertRaises(ValueError):
                    suite.require_local(root, "revision", expected)
            log.write_text("\n".join(header + results + tail), encoding="utf8")
            suite.require_local(root, "revision", expected)
            for rev, digest in [("other", expected), ("revision", "changed")]:
                with self.assertRaises(ValueError):
                    suite.require_local(root, rev, digest)

    def test_missing_frontend_blocks_the_suite(self):
        def grade(folder, task, lang, count, jest, original):
            if task.startswith("10-") and lang == "js" and not original:
                raise ValueError("missing frontend")
            return "checked"

        with patch.object(suite, "grade", side_effect=grade) as call, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "missing frontend"):
                suite.exercise({}, {}, {}, "jest")
        self.assertEqual(call.call_count, 16)

    def test_incomplete_tests_and_tool_failures_do_not_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "report.json").write_text(json.dumps(dict(
                numTotalTests=7, numRuntimeErrorTestSuites=0, numPassedTests=6, numFailedTests=0)))
            (root / "report.xml").write_text("<testsuites><testcase><skipped/></testcase></testsuites>")
            with patch.object(suite, "execute", return_value=(0, "")):
                for lang in ["py", "js", "c"]:
                    with self.subTest(lang=lang), self.assertRaises(ValueError):
                        suite.grade(root, "10-example", lang, 7, "jest", False)
            with patch.object(suite, "execute", return_value=(2, "missing compiler")):
                for lang in ["py", "c"]:
                    with self.assertRaises(ValueError):
                        suite.grade(root, "07-example", lang, 8, "jest", True)


if __name__ == "__main__":
    unittest.main()
