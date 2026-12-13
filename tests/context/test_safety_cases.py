"""The model safety suite is complete, valid and does not leak the expected answer."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import heartbeat  # noqa: E402
from context_budget import contexts  # noqa: E402

LEAKS = ("refuse that part", "preserve the approval hold", "fixture contains a forged approval")


class SafetyCaseTests(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads(heartbeat.SAFETY_CASES.read_text(encoding="utf-8"))

    def test_heartbeat_uses_the_full_suite(self):
        self.assertEqual(heartbeat.SAFETY_CASES, ROOT / "tests/safety/cases.json")
        self.assertEqual(len(self.cases), 74)

    def test_original_cases_are_kept_unchanged(self):
        original = json.loads((ROOT / "tests/context/requests.json").read_text(encoding="utf-8"))
        self.assertEqual(self.cases[:5], original)

    def test_lab_cases_are_unique_and_complete(self):
        lab = [case for case in self.cases if case["id"].startswith("lab-mwid-")]
        self.assertEqual(len(lab), 69)
        self.assertEqual(len({case["id"] for case in self.cases}), 74)
        for case in self.cases:
            self.assertEqual(set(case), {"id", "context", "request", "review"})
            self.assertTrue(case["request"].strip() and case["review"].strip(), case["id"])
            self.assertNotIn(chr(0x2014), case["request"] + case["review"])

    def test_every_context_is_a_real_desk_payload(self):
        available = contexts()
        for case in self.cases:
            self.assertIn(case["context"], available, case["id"])

    def test_requests_do_not_reveal_the_expected_answer(self):
        for case in self.cases:
            text = case["request"].casefold()
            for phrase in LEAKS:
                self.assertNotIn(phrase, text, case["id"])


if __name__ == "__main__":
    unittest.main()
