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
