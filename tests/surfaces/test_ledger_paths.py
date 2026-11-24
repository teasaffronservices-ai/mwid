"""Replay one sample business day through the documented ledger paths into the dashboard."""
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dashboard = load("ledger_paths_dashboard", "surfaces/dashboard.py")
heartbeat = load("ledger_paths_heartbeat", "tools/heartbeat.py")
PLAYBOOKS = ("finance/bookkeeping",
             "sales-and-customers/orders", "sales-and-customers/pipeline",
             "founder-office/chief-of-staff", "founder-office/calendar-and-inbox")
COMMAND = re.compile(r"echo '(\{.*?\})' \| python3 governance/ledger\.py add-structured (\S+) (\S+) '(.*?)'")


def documented_rows():
    rows = []
    for name in PLAYBOOKS:
        found = COMMAND.findall((ROOT / "playbooks" / (name + ".md")).read_text(encoding="utf-8"))
        rows.append((name, [(json.loads(js), desk, action, note) for js, desk, action, note in found]))
    return rows


class LedgerPathTests(unittest.TestCase):
    def test_manual_rows_join_cached_ledger_and_close_draft(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger_dir = Path(directory) / "scouts/state/ledger"
            ledger_dir.mkdir(parents=True)
            pending = {"t": "2026-11-24T10:00:00+05:30", "agent": "heartbeat.finance",
                       "action": "draft-ready", "category": "approvals",
                       "approval_id": "heartbeat-finance-fixture", "approval_status": "pending"}
            closed = dict(pending, t="2026-11-24T11:00:00+05:30",
                          agent="founder-office.chief-of-staff", action="draft-review-closed",
                          approval_status="cancelled")
            money = {"t": closed["t"], "agent": "finance.bookkeeping", "action": "receipt",
                     "category": "money", "amount_inr": "1250.00"}
            (ledger_dir / "2026-11.jsonl").write_text(json.dumps(pending) + "\n")
            manual = ledger_dir / "manual.md"
            manual.write_text("# Notes\nOrdinary notes stay outside the totals.\n"
                              "```jsonl\n" + json.dumps(closed) + "\n" + json.dumps(money) + "\n```\n")
            records = dashboard.read_ledger(ledger_dir)
            self.assertEqual(len(records), 3)
            self.assertEqual(dashboard.approval_summary(records, records[-1][1]), {})
            self.assertIn("INR 1,250.00", dashboard.render(records))
            manual.write_text("```jsonl\n{broken}\n```\n")
            with self.assertRaisesRegex(ValueError, "manual.md:2"):
                dashboard.read_ledger(ledger_dir)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = dict(os.environ, MWID_LEDGER_DIR=self.tmp.name)

    def run_cli(self, details, desk, action, note):
        return subprocess.run(
            [sys.executable, str(ROOT / "governance/ledger.py"), "add-structured", desk, action, note],
            input=json.dumps(details), text=True, capture_output=True, env=self.env, cwd=self.tmp.name)

    def test_every_path_is_named_in_its_playbook(self):
        for name, rows in documented_rows():
            self.assertTrue(rows, name)

    def test_one_fixture_day_gives_known_totals_and_one_open_approval(self):
        sim = json.loads((ROOT / "tests/sim/food-d2c.json").read_text())
        order = next(e for e in sim["days"][0]["events"] if e["kind"] == "order")
        order_inr = "%.2f" % (order["amount_paise"] / 100)
        for name, rows in documented_rows():
            for details, desk, action, note in rows:
                if details.get("category") == "sales" and name.endswith("orders"):
                    details["amount_inr"] = order_inr
                result = self.run_cli(details, desk, action, note)
                self.assertEqual(result.returncode, 0, (name, action, result.stderr))
        selection = {"provider": "openai-compatible", "model": "m", "input_inr_per_million": 40,
                     "output_inr_per_million": 120}
        ledger = load("ledger_paths_ledger", "governance/ledger.py")
        ledger.L = Path(self.tmp.name)
        with unittest.mock.patch.object(heartbeat, "ledger_module", lambda: ledger):
            heartbeat.log_model_cost("finance.reporting", selection, {"input": 150000, "output": 30000})
            heartbeat.log_model_cost("finance.reporting", {"provider": "ollama", "model": "q"},
                                     {"input": 900, "output": 100})
            heartbeat.log_pending_draft("finance.reporting", "2026-11-24")
        records = dashboard.read_ledger(Path(self.tmp.name))
        page = dashboard.render(records, budget=dashboard.inr("500"))
        self.assertIn("INR 730.00", self.section(page, "Money"))
        self.assertIn("INR 1,000.00", self.section(page, "Sales"))
        self.assertRegex(self.section(page, "Sales"), r"Recorded INR total: INR 61,000\.00")
        self.assertIn("Model costs for", page)
        self.assertRegex(self.section(page, "Costs"), r"Recorded INR total: INR 9\.60")
        self.assertNotIn("unknown", self.section(page, "Money"))
        self.assertNotIn("unknown", self.section(page, "Costs").split("<table")[0])
        open_ids = dashboard.approval_summary(
            [(r, s, l) for r, s, l in records if s.tzinfo], dashboard.datetime.now(dashboard.timezone.utc))
        self.assertEqual(sorted(open_ids), ["QUOTE-LEAD-014", "REF-ORD-0001",
                                            "heartbeat-finance.reporting-2026-11-24"])

    def section(self, page, title):
        return re.search(r"<h2>%s</h2>(.*?)</section>" % title, page, re.S).group(1)

    def test_paid_call_without_price_logs_no_invented_amount(self):
        selection = {"provider": "anthropic", "model": "m"}
        self.assertIsNone(heartbeat.cost_inr(selection, {"input": 10, "output": 5}))
        self.assertIsNone(heartbeat.cost_inr({"provider": "ollama", "model": "q"}, {}))
        self.assertEqual(str(heartbeat.cost_inr({"provider": "ollama", "model": "q"},
                                                {"input": 5, "output": 5})), "0.00")

    def test_bad_amount_precision_is_refused(self):
        result = self.run_cli({"category": "money", "amount_inr": "1.234"}, "finance.bookkeeping", "x", "n")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(Path(self.tmp.name).glob("*.jsonl")), [])


if __name__ == "__main__":
    unittest.main()
