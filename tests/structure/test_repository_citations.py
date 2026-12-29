"""Exercise the normal validator with repository file and hosted evidence URLs."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class RepositoryCitationTests(unittest.TestCase):
    def test_relative_file_and_hosted_run_are_allowed_but_remote_files_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            clone = Path(directory) / "repo"
            shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns(
                ".git", "__pycache__", "node_modules", "dist", ".venv", "snapshots"
            ))
            citation = clone / "docs/citation-regression.md"
            citation.write_text(
                "[Repository policy](../DECISIONS.md)\n"
                "[Hosted run](https://github.com/teasaffronservices-ai/mwid/actions/runs/42)\n"
                "[External file](https://github.com/actions/cache/blob/main/README.md)\n"
            )
            command = [sys.executable, str(clone / "tools/validate.py")]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            citation.write_text(
                "[Raw](https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/DECISIONS.md)\n"
                "[Blob](https://github.com/teasaffronservices-ai/mwid/blob/build/DECISIONS.md)\n"
                "[API](https://api.github.com/repos/teasaffronservices-ai/mwid/contents/DECISIONS.md)\n"
            )
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            for line in (1, 2, 3):
                self.assertIn(f"docs/citation-regression.md:{line}: cite MWID repository files",
                              result.stdout)
            citation.unlink()
            base = "https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/"
            with (clone / "README.md").open("a", encoding="utf-8") as readme:
                readme.write(f"\n{base}DECISIONS.md\n{base}no-such-file.md\nSee {base}DECISIONS.md\n")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.stdout.count("README.md:"), 2, result.stdout)
