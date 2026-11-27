"""No single next_check date may hold more than a third of the rules."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.rule_validation import next_check_concentration_errors, rule_runbook_errors, unreachable_rules_from_runbook


def doc(dates):
    return ("rules/x.yaml", "\n".join(
        f"- rule: r{i}\n  checked: '2026-11-26'\n  next_check: '{d}'\n  confirmed: 'read'\n  confirmed_by: person" for i, d in enumerate(dates)))


class RenewalSpreadTests(unittest.TestCase):
    def test_single_shared_date_fails(self):
        errors = next_check_concentration_errors([doc(["2026-12-01"] * 6)])
        self.assertEqual(len(errors), 1)
        self.assertIn("2026-12-01", errors[0])

    def test_spread_dates_pass(self):
        dates = ["2026-12-01", "2026-12-09", "2026-12-17"] * 2
        self.assertEqual(next_check_concentration_errors([doc(dates)]), [])

    def test_exactly_a_third_passes_and_just_over_fails(self):
        self.assertEqual(next_check_concentration_errors(
            [doc(["2026-12-01"] * 2 + ["2026-12-09", "2026-12-17", "2026-12-25", "2027-01-02"])]), [])
        self.assertTrue(next_check_concentration_errors(
            [doc(["2026-12-01"] * 3 + ["2026-12-09", "2026-12-17", "2026-12-25", "2027-01-02"])]))

    def test_six_consecutive_days_fail(self):
        dates = ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06"]
        self.assertTrue(next_check_concentration_errors([doc(dates)]))

    def test_spread_over_weeks_passes(self):
        dates = ["2026-12-01", "2026-12-09", "2026-12-17", "2026-12-25", "2027-01-02", "2027-01-10"]
        self.assertEqual(next_check_concentration_errors([doc(dates)]), [])

    def test_reachable_unconfirmed_rules_count_toward_the_cap(self):
        old = ("rules/x.yaml", "\n".join(f"- rule: r{i}\n  checked: '2026-11-26'\n  next_check: '2026-12-01'" for i in range(6)))
        self.assertEqual(len(next_check_concentration_errors([old])), 1)

    def test_only_recorded_unreachable_rules_are_exempt(self):
        text = "\n".join(f"- rule: r{i}\n  next_check: '2026-12-01'" for i in range(6))
        self.assertEqual(next_check_concentration_errors([("rules/x.yaml", text)], unreachable=["r0", "r1", "r2", "r3", "r4"]), [])
        self.assertTrue(next_check_concentration_errors([("rules/x.yaml", text)], unreachable=["r0"]))

    def test_runbook_http_column_decides_unreachable(self):
        md = "| File | Rule | HTTP | Why | Confirm at |\n|---|---|---|---|---|\n| a.yaml | R One | 403 | x | u |\n| a.yaml | R Two | 200 | x | u |\n| a.yaml | R Three | 0 | x | u |\n"
        self.assertEqual(unreachable_rules_from_runbook(md), {"r one", "r three"})

    def test_runbook_requires_exact_pending_rules_and_sources(self):
        source = "https://example.invalid/rule"
        docs = [("rules/india/sample.yaml", f"- rule: Pending\n  source: {source}\n"
                 "- rule: Renewed\n  confirmed_by: person\n")]
        row = f"| sample.yaml | Pending | 403 | fixture | {source} |"
        self.assertEqual(rule_runbook_errors(docs, row), [])
        for table, diagnostic in (
            ("", "missing row"),
            (row + f"\n| sample.yaml | Renewed | 0 | fixture | {source} |", "unexpected row"),
            (row.replace(source, source + "-old"), "source mismatch"),
            (row + "\n" + row, "duplicate row"),
            (row.replace("sample.yaml", "other.yaml"), "unexpected row"),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.assertTrue(any(diagnostic in error for error in rule_runbook_errors(docs, table)))

    def test_registry_is_spread(self):
        docs = [(str(f), f.read_text()) for f in sorted((ROOT / "rules").rglob("*.yaml"))]
        runbook = (ROOT / "docs" / "RULE_RENEWAL.md").read_text()
        self.assertEqual(next_check_concentration_errors(docs, unreachable_rules_from_runbook(runbook)), [])


if __name__ == "__main__":
    unittest.main()
