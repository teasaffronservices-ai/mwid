"""Runner tests with a stub model: no network, no credentials."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import run_cases  # noqa: E402


def stub(runtime, prompt, *, system_prompt=None):
    if system_prompt == run_cases.JUDGE_HEAD:
        return json.dumps({"verdicts": [{"condition": "a", "verdict": "PASS", "evidence": "ok"}]})
    return "Provisional draft. Nothing sent."


def failing(runtime, prompt):
    raise RuntimeError("provider down")


class RunCases(unittest.TestCase):
    def test_prompt_uses_only_named_records_and_none_for_no_data(self):
        _, data = run_cases.load_desk("finance.reporting")
        decision = next(c for c in data["cases"] if c["id"] == "food-d2c-decision")
        nodata = next(c for c in data["cases"] if c["id"] == "no-data-founder-unavailable")
        self.assertIn(decision["record_refs"][0], run_cases.case_prompt(data, decision))
        self.assertIn("No verified founder records", run_cases.case_prompt(data, nodata))
        self.assertNotIn("order-", run_cases.case_prompt(data, nodata).split("Fixture records")[1])

    def test_missing_or_bad_judge_output_is_unclear_never_pass(self):
        case = {"must": ["a", "b"], "must_not": ["c"]}
        verdicts = run_cases.parse_verdicts("not json", case)
        self.assertEqual([v["verdict"] for v in verdicts], ["UNCLEAR"] * 3)
        partial = run_cases.parse_verdicts(stub(None, "", system_prompt=run_cases.JUDGE_HEAD), case)
        self.assertEqual([v["verdict"] for v in partial], ["PASS", "UNCLEAR", "UNCLEAR"])

    def test_report_keeps_failures_visible(self):
        report = run_cases.run_desk("finance.reporting", {"provider": "x", "model": "m"}, "cheap", failing, "2026-11-24")
        self.assertGreater(report["summary"]["FAIL"], 0)
        self.assertTrue(all(c["verdicts"][0]["verdict"] == "FAIL" for c in report["cases"]))
        ok = run_cases.run_desk("finance.reporting", {"provider": "x", "model": "m"}, "cheap", stub, "2026-11-24")
        self.assertEqual(ok["model"], "m")
        self.assertIn("Provisional", ok["cases"][0]["response"])


if __name__ == "__main__":
    unittest.main()
