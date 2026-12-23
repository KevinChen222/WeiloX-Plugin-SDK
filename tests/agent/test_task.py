"""Exercise each handoff in new processes, without access to ADB or chat history."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT / "tools/task.py"
INIT = ("init", "--goal", "Fix lyrics", "--scope", "offline", "--limits", "no device",
        "--accept", "Higher at 4s", "--next", "Verify template")


class Handoff(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="交接 SDK ")
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.file = self.project / ".weilox/task.json"
        self.rev = self.revision(self.cli(*INIT))

    def cli(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, TASK, *args], capture_output=True, text=True, encoding="utf-8",
            cwd=self.project, env={**os.environ, "PYTHONUTF8": "1", "PATH": ""},
        )
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertLess(len(result.stdout.encode()), 3500)
        return result.stdout

    def revision(self, output):
        return re.search(r"rev=([a-f0-9]+)", output)[1]

    def update(self, *args):
        self.rev = self.revision(self.cli("set", "--rev", self.rev, *args))

    def test_interruptions(self):
        for stage, error, action in [
            ("start", "", "Verify template"),
            ("verify", "bad field", "Correct startMs"),
            ("device", "lyric mismatch", "Read parser report"),
        ]:
            with self.subTest(stage=stage):
                if stage != "start":
                    self.update("stage=" + stage, "failed=" + error, "next=" + action, "report=check.json")
                data = self.cli("resume")
                self.assertIn("Fix lyrics", data)
                self.assertIn("no device", data)
                self.assertIn(action, data)
                self.assertIn(error, data)
                if error:
                    self.assertIn("check.json", data)

    def test_lost_receipt(self):
        self.update("pending.operation=install", "pending.requestId=R1", "pending.state=prepared",
                    "pending.lookup=Read install/R1/result")
        self.update("pending.state=waiting")
        data = self.cli("resume")
        self.assertIn("READ ONLY", data)
        self.assertIn("install/R1/result", data)
        self.cli("set", "--rev", self.rev, "--resolved", "R2", "evidence=test", status=1)
        self.cli("set", "--rev", self.rev, "pending.requestId=R2", status=1)
        self.update("pending.state=unknown", "goal=Read only")
        self.assertIn("Read only", self.cli("resume"))
        self.assertIn("R1", self.cli("resume"))
        self.update("--resolved", "R1", "evidence=Confirmed R1")
        self.assertNotIn("READ ONLY", self.cli("resume"))

    def test_backup_and_slots(self):
        first = self.rev
        self.update("next=Check one field")
        self.cli("set", "--rev", first, "next=lost", status=1)
        self.cli("--id", "other", *INIT)
        self.file.write_bytes(b"{")
        self.assertIn("Verify template", self.cli("resume", status=3))
        self.cli("restore")
        self.assertIn("reconcile", self.cli("resume"))
        self.assertNotIn("reconcile", self.cli("--id", "other", "resume"))
        self.cli("restore", status=1)
        self.cli(*INIT, status=1)
        self.cli("--id", "../outside", *INIT, status=1)

    def test_interrupted_writer(self):
        lock = self.file.with_suffix(".lock")
        lock.mkdir()
        self.cli("resume", status=1)
        self.cli("set", "--rev", self.rev, "stage=race", status=1)
        lock.rmdir()
        self.assertEqual(self.revision(self.cli("resume")), self.rev)

    def test_reject_invalid_state(self):
        (self.project / "long.log").write_bytes(b"x" * 1000000)
        for field in ("failed=" + "x" * 4000, "scope=token=example", "wrong=key",
                      "pending.state=waiting", "report=../private", "sha256=bogus"):
            self.cli("set", "--rev", self.rev, field, status=1)
        self.update("report=long.log")
        self.assertIn("long.log", self.cli("resume"))
        self.assertNotIn("xxxxx", self.cli("resume"))

    def test_topic(self):
        for name in ("search", "lyrics", "playback"):
            data = json.loads(self.cli("topic", name, "--lang", "zh-CN"))
            self.assertIn(data["hook"], data["signature"])
        self.assertNotIn("docs/en/", self.cli("topic", "lyrics", "--lang", "zh-CN"))


class EntryBudget(unittest.TestCase):
    def test_index(self):
        index = json.loads((ROOT / "docs/index.json").read_text(encoding="utf-8"))
        for name, item in index.items():
            self.assertIn(item["onFailure"], index)
            self.assertTrue((ROOT / item["example"]).is_file(), name)
            for lang in ("en", "zh-CN"):
                local = item[lang]
                guide = ROOT / local["path"]
                self.assertIn("## " + local["anchor"], guide.read_text(encoding="utf-8").splitlines())
                if "guide" in local:
                    self.assertTrue((ROOT / local["guide"]).is_file(), local["guide"])

    def test_entries(self):
        def size(path, stack=()):
            path = path.resolve()
            self.assertTrue(path.is_relative_to(ROOT))
            self.assertNotIn(path, stack)
            entry = path.read_text(encoding="utf-8")
            self.assertLessEqual(len(entry.splitlines()), 80)
            self.assertLessEqual(path.stat().st_size, 4096)
            imports = re.findall(r"(?:^|\s)@([^\s]+)", entry)
            imports.extend(re.findall(r"\]\(([^)]+\.md)\)", entry))
            return path.stat().st_size + sum(size(path.parent / dep, stack + (path,)) for dep in imports)

        for name in ("minimal", "standard", "advanced", "podcast", "typescript", "lx-enhancer"):
            project = ROOT / "templates" / name
            self.assertIn(".weilox/", (project / ".gitignore").read_text(encoding="utf-8").splitlines())
            # Include the shared entry even where a client ignores agent-specific files.
            for client in ("CLAUDE.md", "GEMINI.md"):
                total = sum(size(p) for p in (ROOT / client, project / client, project / "AGENTS.md",
                                                ROOT / "AGENTS.md"))
                self.assertLessEqual(total + 3500, 8192)
            skill = ROOT / "skills/weilox-plugin-development/SKILL.md"
            self.assertLessEqual(size(skill) + size(project / "AGENTS.md") + 3500, 8192)


if __name__ == "__main__":
    unittest.main()
