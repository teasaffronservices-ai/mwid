"""No single next_check date may hold more than a third of the rules."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.rule_validation import next_check_concentration_errors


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

    def test_rules_without_confirmed_by_are_not_capped(self):
        old = ("rules/x.yaml", "\n".join(f"- rule: r{i}\n  checked: '2026-11-26'\n  next_check: '2026-12-01'" for i in range(6)))
        self.assertEqual(next_check_concentration_errors([old]), [])

    def test_confirmed_line_without_confirmed_by_is_not_counted(self):
        text = "\n".join(f"- rule: r{i}\n  next_check: '2026-12-01'\n  confirmed: 'x'" for i in range(6))
        self.assertEqual(next_check_concentration_errors([("rules/x.yaml", text)]), [])

    def test_registry_is_spread(self):
        docs = [(str(f), f.read_text()) for f in sorted((ROOT / "rules").rglob("*.yaml"))]
        self.assertEqual(next_check_concentration_errors(docs), [])


if __name__ == "__main__":
    unittest.main()
