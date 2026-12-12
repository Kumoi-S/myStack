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

    def test_unexpected_target_stops_before_github(self):
        for repo in ["owner/myStack", "owner/coding-agent-benchmark", "owner/other"]:
            config = "owner/test" if repo.endswith("other") else repo
            with patch.object(sandbox_pr, "git", return_value=config.encode()), patch.object(sandbox_pr, "gh") as gh:
                with self.assertRaises(ValueError):
                    sandbox_pr.target(repo)
                gh.assert_not_called()

    def test_sandbox_identity(self):
        info = dict(full_name="owner/test", owner={"login": "owner"}, private=True,
                    visibility="private", archived=False, permissions={"push": True},
                    default_branch="main")
        for change in (dict(private=False), dict(owner={"login": "other"}),
                       dict(archived=True), dict(permissions={"push": False}), {}):
            responses = ["owner", json.dumps(info | change), "abc", "README.md\ncode"]
            with self.subTest(change=change), patch.object(sandbox_pr, "git", return_value=b"owner/test"):
                with patch.object(sandbox_pr, "gh", side_effect=responses) as gh:
                    with self.assertRaises(ValueError):
                        sandbox_pr.target("owner/test")
                    self.assertEqual(gh.call_count, 2 if change else 4)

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

    def test_cleanup_checks_remote_tips_after_an_interrupted_push(self):
        with patch("sandbox_pr.git") as local, contextlib.redirect_stdout(io.StringIO()):
            local.side_effect = [b"abc\trefs/heads/tmp1\n", b"", b""]
            sandbox_pr.cleanup_refs(local, {"tmp1": "abc", "tmp2": "def"})
            self.assertEqual(local.call_args_list[1].args, (
                "push", "--atomic", "--force-with-lease=refs/heads/tmp1:abc", "origin", ":refs/heads/tmp1"))
        with patch("sandbox_pr.git", return_value=b"other\trefs/heads/tmp1\n") as local:
            with self.assertRaisesRegex(ValueError, "Unexpected remote tip"):
                sandbox_pr.cleanup_refs(local, {"tmp1": "abc"})
            local.assert_called_once()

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
