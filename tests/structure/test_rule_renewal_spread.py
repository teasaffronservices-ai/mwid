"""No single next_check date may hold more than a third of the rules."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.rule_validation import next_check_concentration_errors


def doc(dates):
    return ("rules/x.yaml", "\n".join(
        f"- rule: r{i}\n  next_check: '{d}'" for i, d in enumerate(dates)))


class RenewalSpreadTests(unittest.TestCase):
    def test_single_shared_date_fails(self):
        errors = next_check_concentration_errors([doc(["2026-12-01"] * 6)])
        self.assertEqual(len(errors), 1)
        self.assertIn("2026-12-01", errors[0])

    def test_spread_dates_pass(self):
        dates = ["2026-12-01", "2026-12-02", "2026-12-03"] * 2
        self.assertEqual(next_check_concentration_errors([doc(dates)]), [])

    def test_exactly_a_third_passes_and_just_over_fails(self):
        self.assertEqual(next_check_concentration_errors(
            [doc(["2026-12-01"] * 2 + ["2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05"])]), [])
        self.assertTrue(next_check_concentration_errors(
            [doc(["2026-12-01"] * 3 + ["2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05"])]))

    def test_registry_is_spread(self):
        docs = [(str(f), f.read_text()) for f in sorted((ROOT / "rules").rglob("*.yaml"))]
        self.assertEqual(next_check_concentration_errors(docs), [])


if __name__ == "__main__":
    unittest.main()
