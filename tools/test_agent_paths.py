import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).with_name("check_agent_paths.py").resolve()
OLD = "." + "agent"


class AgentPathTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def stage(self, path, content):
        item = self.root / path
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_text(content, encoding="utf-8")
        subprocess.run(["git", "add", "-f", "--", path], cwd=self.root, check=True)
        return item

    def check_paths(self, code):
        result = subprocess.run([sys.executable, str(CHECK)], cwd=self.root,
                                encoding="utf-8", capture_output=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout.replace("\\", "/")

    def test_readers_writers_and_both_separator_styles(self):
        bad = {
            "stages/p/step/requirements.md": f"`{OLD}/runs/`",
            "releases/p/processing/x/notes.md": f"work\\{OLD}\\trace",
            "releases/m/output/tool.py": f'Path("{OLD}") / "log"',
            ".agents/skills/verify-x/SKILL.md": f"{OLD}/verify-x",
            "releases/m/orchestration.md": f"mkdir {OLD.upper()} && echo ready",
            "stages/m/step/verification.md": f"检查{OLD}/proof",
        }
        for path, text in bad.items():
            self.stage(path, text).write_text("unstaged fix", encoding="utf-8")
        output = self.check_paths(1)
        for path in bad:
            self.assertIn(path + ":1:", output)

    def test_forced_add_of_evidence_or_old_directory(self):
        for path in (f"releases/p/{OLD}/file", ".agents/verify-demo/run/log", ".agents/workers/task"):
            self.stage(path, "private")
        output = self.check_paths(1)
        self.assertIn("Use .agents for the directory", output)
        self.assertEqual(output.count("Keep local evidence"), 2)
        self.assertNotIn("private", output)

    def test_plural_paths_and_original_source_material(self):
        self.stage("stages/p/step/requirements.md", "Use .agents/workers/ and .agents/skills/")
        self.stage("releases/p/output/SKILL.md", f"Use .agents/verify-demo/run and my{OLD}/name")
        self.stage("sources/original.md", f"{OLD}/old")
        self.check_paths(0)


if __name__ == "__main__":
    unittest.main()
