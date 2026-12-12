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

    def test_worker_cleanup_and_desktop_runtime_failure(self):
        with checkout_root() as root:
            folder = root / "fixture"
            sandbox_pr.checkout(folder, "example/test")
            sandbox_pr.commit_files(folder, {"task/a": b"before"}, "initial")
            server = Server(root)
            server.events.put(json.dumps(dict(method="item/completed", params=dict(
                threadId="job", item=dict(type="commandExecution", status="failed",
                aggregatedOutput="app runtime provisioning service is unavailable")))))
            with self.assertRaisesRegex(verify.Blocked, "standalone"):
                server.receive(0)
        self.assertFalse(root.exists())

    def test_out_of_order_turns_are_matched_by_both_ids(self):
        work = {"one": Path.cwd(), "two": Path.cwd()}
        prompts = {k: k.encode() for k in work}
        tasks = {k: ((k,), {}) for k in work}
        for wrong in ("child", "different", "failed", None):
            server = Server(Path.cwd())
            for thread, turn in (("b", "2"), ("a", "1")):
                key = (thread, turn)
                if thread == "b" and wrong == "child":
                    key = ("child", turn)
                if thread == "b" and wrong == "different":
                    key = (thread, "wrong")
                server.finished[key] = {"status": "failed" if wrong == "failed" else "completed"}
            replies = [{}, {}, {"turn": {"id": "1"}}, {"turn": {"id": "2"}}]
            with patch.object(server, "call", side_effect=replies) as call, \
                    patch("app_threads.fresh_thread", side_effect=["a", "b"]), \
                    contextlib.redirect_stdout(io.StringIO()):
                if wrong:
                    with self.assertRaises(ValueError):
                        server.solve(work, prompts, tasks, "sol", "medium")
                else:
                    jobs = server.solve(work, prompts, tasks, "sol", "medium")
                    self.assertEqual(jobs["one"]["thread"], "a")
                    self.assertEqual([c.args[0] for c in call.call_args_list],
                                     ["thread/start"] * 2 + ["turn/start"] * 2)

    def test_missing_reused_or_stale_thread_evidence_blocks_pr(self):
        with tempfile.TemporaryDirectory() as tmp:
            proof = Path(tmp)
            state = dict(revision="commit", id=3, refs={"main": "seed"})
            (proof / "threads.txt").write_text("PASS threads\n")
            jobs = {k: dict(thread=k, turn=k + "-turn", status="completed") for k in suite.TASKS}
            data = dict(tasks=jobs, revision="commit", id=3, pin=suite.PIN, base="seed",
                        model="sol", effort="medium", digest="digest")
            for change in (dict(tasks={}), dict(tasks=dict.fromkeys(jobs, next(iter(jobs.values())))),
                           dict(base="other"), dict(id=4), dict(pin="new"), dict(digest="old"), {}):
                (proof / "threads.json").write_text(json.dumps(data | change))
                with self.assertRaises(ValueError) if change else contextlib.nullcontext():
                    suite.receipt(proof, state, "commit", "digest")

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
