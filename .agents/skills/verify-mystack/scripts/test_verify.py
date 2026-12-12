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

import smoke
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
            with patch.object(smoke, "git", return_value=config.encode()), patch.object(smoke, "gh") as gh:
                with self.assertRaises(ValueError):
                    smoke.target(repo)
                gh.assert_not_called()

    def test_sandbox_identity(self):
        info = dict(full_name="owner/test", owner={"login": "owner"}, private=True,
                    visibility="private", archived=False, permissions={"push": True},
                    default_branch="main")
        for change in (dict(private=False), dict(owner={"login": "other"}),
                       dict(archived=True), dict(permissions={"push": False}), {}):
            responses = ["owner", json.dumps(info | change), "abc", "README.md\ncode"]
            with self.subTest(change=change), patch.object(smoke, "git", return_value=b"owner/test"):
                with patch.object(smoke, "gh", side_effect=responses) as gh:
                    with self.assertRaises(ValueError):
                        smoke.target("owner/test")
                    self.assertEqual(gh.call_count, 2 if change else 4)

    def test_pr_must_match_both_refs_and_one_file(self):
        data = dict(state="OPEN", isDraft=True, mergedAt=None, baseRefOid="a", headRefOid="b",
                    files=[{"path": "math_utils.py"}])
        for change in (dict(state="CLOSED"), dict(isDraft=False), dict(mergedAt="today"),
                       dict(baseRefOid="x"), dict(headRefOid="x"), dict(files=[])):
            with self.subTest(change=change), patch.object(smoke, "gh", return_value=json.dumps(data | change)):
                with self.assertRaises(ValueError), contextlib.redirect_stdout(io.StringIO()):
                    smoke.observe("owner/test", "1", "OPEN", ("a", "b"))


if __name__ == "__main__":
    unittest.main()
