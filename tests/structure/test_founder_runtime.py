"""Smoke-test founder entry points under the runtime dependency set."""

import importlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[2]
ENTRY_POINTS = (
    "governance.ledger",
    "governance.rollback",
    "scouts.check",
    "scouts.summarise",
    "surfaces.dashboard",
    "surfaces.notify",
    "tools.bundle",
    "tools.context_budget",
    "tools.heartbeat",
    "tools.onboarding",
    "tools.recheck_rules",
    "tools.run_cases",
)


class FounderRuntimeTests(unittest.TestCase):
    def test_founder_entry_points_import(self):
        self.assertEqual(ZoneInfo("Asia/Kolkata").key, "Asia/Kolkata")
        for name in ENTRY_POINTS:
            with self.subTest(module=name):
                importlib.import_module(name)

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
