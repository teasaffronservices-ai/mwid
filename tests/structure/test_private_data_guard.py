"""Exercise the staged private-data guard using only a synthetic Git index."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class PrivateDataGuardTests(unittest.TestCase):
    def test_structure_check_rejects_force_staged_founder_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / "tests").mkdir()
            shutil.copyfile(ROOT / "tests/check_structure.py", root / "tests/check_structure.py")
            (root / ".gitignore").write_text("founder/*\n")
            (root / "founder").mkdir()
            (root / "founder/fixture.txt").write_text("Synthetic test fixture")
            subprocess.run(["git", "add", "-f", "--", "founder/fixture.txt"], cwd=root, check=True)
            result = subprocess.run(
                [sys.executable, "tests/check_structure.py"], cwd=root, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Private data path tracked by Git: 'founder/fixture.txt'", result.stderr)

    def test_commit_wrapper_stops_before_creating_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / "tests").mkdir()
            (root / "tools").mkdir()
            shutil.copyfile(ROOT / "tests/check_structure.py", root / "tests/check_structure.py")
            shutil.copyfile(ROOT / "tools/commit_build.sh", root / "tools/commit_build.sh")
            # Isolate the index gate from the full repository validator.
            (root / "tools/validate.py").write_text("raise SystemExit(0)\n")
            (root / "message").write_text("build codex: synthetic fixture\n")
            (root / "founder").mkdir()
            (root / "founder/fixture.txt").write_text("Synthetic test fixture")
            subprocess.run(["git", "add", "--", "founder/fixture.txt"], cwd=root, check=True)
            result = subprocess.run(
                ["sh", "tools/commit_build.sh", "message"], cwd=root, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Private data path tracked by Git: 'founder/fixture.txt'", result.stderr)
            self.assertIn("git rm --cached", result.stderr)
            head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=root, capture_output=True)
            self.assertNotEqual(head.returncode, 0)

    def test_case_variants_are_blocked_by_check_and_commit_wrapper(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / "tests").mkdir()
            (root / "tools").mkdir()
            shutil.copyfile(ROOT / "tests/check_structure.py", root / "tests/check_structure.py")
            shutil.copyfile(ROOT / "tools/commit_build.sh", root / "tools/commit_build.sh")
            (root / "tools/validate.py").write_text("raise SystemExit(0)\n")
            (root / "message").write_text("build codex: synthetic fixture\n")
            paths = ["Founder/x.md", "MEMORY/x.md", "Founder/README.md", ".RESTORE-old/x.md"]
            for filename in paths:
                path = root / filename
                path.parent.mkdir(exist_ok=True)
                path.write_text("Synthetic test fixture")
            subprocess.run(["git", "add", "-f", "--", *paths], cwd=root, check=True)
            for command in ([sys.executable, "tests/check_structure.py"],
                            ["sh", "tools/commit_build.sh", "message"]):
                result = subprocess.run(command, cwd=root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                for filename in paths:
                    self.assertIn(f"Private data path tracked by Git: {filename!r}", result.stderr)
            head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=root, capture_output=True)
            self.assertNotEqual(head.returncode, 0)


class NoGitCheckoutTests(unittest.TestCase):
    def test_export_without_git_does_not_crash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "doc.md").write_text("# One\n")
            sys.path.insert(0, str(ROOT / "tests"))
            import check_structure
            self.assertEqual(check_structure.private_data_errors(root), [])
            self.assertEqual(check_structure.tracked_markdown_errors(root), [])
