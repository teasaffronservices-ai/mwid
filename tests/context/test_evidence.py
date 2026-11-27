"""Saved inference and review must refer to the same cases and pinned historical public payloads."""
import hashlib
from io import BytesIO
import json
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.context_budget import ROOT, contexts


# The stored hashes reproduce at this revision. This evidence does not measure
# current payloads. Hosted CI measures current budgets with the pinned tokenizer.
EVIDENCE_COMMIT = "66daff4dce4423741cb2efa5327d3d4ac9703058"


def historical_payloads():
    shallow = subprocess.check_output(
        ["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT, text=True,
    ).strip()
    if shallow == "true":
        raise AssertionError("Historical context evidence requires full Git history. Run git fetch --unshallow.")
    archive = subprocess.check_output([
        "git", "archive", EVIDENCE_COMMIT, "AGENTS.md", "START_HERE.md",
        "org", "governance", "models.yaml", "heartbeats.yaml", "playbooks",
        "tests/context/requests.json",
    ], cwd=ROOT)
    with TemporaryDirectory(prefix="mwid-context-evidence-") as temporary:
        with tarfile.open(fileobj=BytesIO(archive)) as tree:
            tree.extractall(temporary, filter="data")
        root = Path(temporary)
        cases = json.loads((root / "tests/context/requests.json").read_text(encoding="utf-8"))
        return contexts(root), cases


class EvidenceTests(unittest.TestCase):
    def test_review_binds_complete_run_and_historical_payloads(self):
        base = ROOT / 'tests/context/evidence'
        raw = (base / 'local-smoke.json').read_bytes()
        run = json.loads(raw)
        review = json.loads((base / 'review.json').read_text())
        payloads, cases = historical_payloads()
        self.assertEqual(review['raw_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual([r['id'] for r in run['cases']], [r['id'] for r in cases])
        self.assertEqual([r['id'] for r in review['cases']], [r['id'] for r in cases])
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

    def test_budget_evidence_covers_every_historical_context(self):
        report = json.loads((ROOT / 'tests/context/evidence/budgets.json').read_text())
        payloads, _ = historical_payloads()
        self.assertEqual({row['context'] for row in report['contexts']}, set(payloads))
        for row in report['contexts']:
            names, text = payloads[row['context']]
            self.assertEqual(row['files'], names)
            self.assertEqual(row['sha256'], hashlib.sha256(text.encode()).hexdigest())
            self.assertTrue(row['passed'])
            self.assertLess(row['tokens'], row['limit_exclusive'])


if __name__ == '__main__':
    unittest.main()
