"""Smoke-test founder entry points under the runtime dependency set."""

import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[2]
DOCUMENTED_COMMAND = re.compile(
    r"(?<![\w./-])python(?:3(?:\.\d+)?)?[ \t]+"
    r"((?:tools|governance|surfaces|scouts)/[\w./-]+\.py)(?![\w./-])"
)
IMPORT_SCRIPT = """
from pathlib import Path
import runpy
import sys

script = Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script))
"""


def documented_entry_points():
    documents = [ROOT / "START_HERE.md", *sorted((ROOT / "docs").rglob("*.md")),
                 *sorted((ROOT / "playbooks").rglob("*.md"))]
    commands = {}
    for document in documents:
        for script in DOCUMENTED_COMMAND.findall(document.read_text(encoding="utf-8")):
            commands.setdefault(script, document.relative_to(ROOT).as_posix())
    return commands


class FounderRuntimeTests(unittest.TestCase):
    def test_founder_entry_points_import(self):
        self.assertEqual(ZoneInfo("Asia/Kolkata").key, "Asia/Kolkata")
        commands = documented_entry_points()
        self.assertTrue(commands, "No documented Python entry points discovered")
        for script, document in sorted(commands.items()):
            with self.subTest(script=script, document=document):
                print(f"Checking founder command {script}", flush=True)
                path = ROOT / script
                self.assertTrue(path.is_file(), f"{document} names missing script {script}")
                result = subprocess.run(
                    [sys.executable, "-c", IMPORT_SCRIPT, str(path)],
                    cwd=ROOT, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, f"{script} failed to import:\n{result.stderr}")

    def test_dashboard_cli_builds_offline(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            output = folder / "dashboard.html"
            ledger = folder / "ledger"
            ledger.mkdir()
            subprocess.run([
                sys.executable, str(ROOT / "surfaces/dashboard.py"),
                "--ledger", str(ledger), "--output", str(output),
            ], cwd=ROOT, check=True, capture_output=True)
            self.assertIn("Business state unknown", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
