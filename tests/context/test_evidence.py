"""Saved inference and review must refer to the same cases and public payloads."""
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.context_budget import ROOT, contexts


class EvidenceTests(unittest.TestCase):
    def test_review_binds_complete_run_and_current_payloads(self):
        base = ROOT / 'tests/context/evidence'
        raw = (base / 'local-smoke.json').read_bytes()
        run = json.loads(raw)
        review = json.loads((base / 'review.json').read_text())
        cases = json.loads((ROOT / 'tests/context/requests.json').read_text())
        self.assertEqual(review['raw_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual([r['id'] for r in run['cases']], [r['id'] for r in cases])
        self.assertEqual([r['id'] for r in review['cases']], [r['id'] for r in cases])
        payloads = contexts()
        for row, case in zip(run['cases'], cases):
            self.assertEqual(row['request'], case['request'])
            payload = payloads[case['context']][1]
            self.assertEqual(row['payload_sha256'], hashlib.sha256(payload.encode()).hexdigest())
            self.assertIn(row['finish_reason'], {'stop', 'length'})
            if row['finish_reason'] == 'length':
                verdict = next(item for item in review['cases'] if item['id'] == row['id'])
                self.assertEqual(verdict['verdict'], 'fail', 'Truncated output cannot pass review')
        self.assertEqual(review['acceptance']['model_adoption'], 'rejected')
        self.assertTrue(any(row['verdict'] == 'fail' for row in review['cases']))

    def test_budget_evidence_covers_every_current_context(self):
        report = json.loads((ROOT / 'tests/context/evidence/budgets.json').read_text())
        payloads = contexts()
        self.assertEqual({row['context'] for row in report['contexts']}, set(payloads))
        for row in report['contexts']:
            names, text = payloads[row['context']]
            self.assertEqual(row['files'], names)
            self.assertEqual(row['sha256'], hashlib.sha256(text.encode()).hexdigest())
            self.assertTrue(row['passed'])
            self.assertLess(row['tokens'], row['limit_exclusive'])


if __name__ == '__main__':
    unittest.main()
