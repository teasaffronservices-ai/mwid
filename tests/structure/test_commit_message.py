"""Build naming and executable hook regression checks, without making commits."""
import sys
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("commit_message", ROOT / "tools/commit_message.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
BOARD = "- [ ] [sample-item] Example build item\n"


class CommitMessageTests(unittest.TestCase):
    def test_valid_all_board_states(self):
        for state in (" ", "b", "x"):
            self.assertEqual(module.check_message(
                "build codex: [sample-item] enforce naming\n\nDetails", BOARD.replace("[ ]", f"[{state}]")), [])

    def test_reject_generic_or_missing_reference(self):
        for message in ("build codex: work in progress", "BUILD codex: WIP",
                        "build codex: [sample-item] work in progress",
                        "build codex: [missing] enforce naming", "build codex: [sample-item]"):
            self.assertTrue(module.check_message(message, BOARD), message)

    def test_duplicate_or_body_only_reference_fails(self):
        self.assertTrue(module.check_message("build codex: [sample-item] enforce naming", BOARD * 2))
        self.assertTrue(module.check_message("build codex: fix\n\n[sample-item]", BOARD))

    def test_non_build_and_empty(self):
        self.assertEqual(module.check_message("docs: clarify onboarding", BOARD), [])
        self.assertTrue(module.check_message("", BOARD))

    def test_forbidden_dashes(self):
        for dash in (chr(0x2013), chr(0x2014)):
            self.assertTrue(module.check_message("build codex: [sample-item] enforce" + dash + "naming", BOARD))

    def test_hook_accepts_valid_and_rejects_bad_message(self):
        entry = subprocess.check_output(["git", "ls-files", "--stage", ".githooks/commit-msg"],
                                        cwd=ROOT, text=True)
        self.assertTrue(entry.startswith("100755 "), entry)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message with spaces"
            for message, success in (("build codex: work in progress", False),
                                     ("build codex: [build-commit-naming] enforce board naming", True)):
                path.write_text(message)
                result = subprocess.run(["sh", ".githooks/commit-msg", str(path)],
                                        cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    def test_missing_message_file_fails(self):
        result = subprocess.run([sys.executable, "tools/validate.py", "--commit-message", "/no/such/message"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cannot read commit message", result.stdout)


if __name__ == "__main__":
    unittest.main()
