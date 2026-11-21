"""Check authored report contracts, not model quality or live execution."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = {
    'MORNING BRIEF': (150, ['Changed', 'Decisions', 'Due today', 'Gaps']),
    'EVENING WRAP': (150, ['Done', 'Blocked', 'Tomorrow', 'Decisions']),
    'APPROVAL QUEUE': (300, ['Coverage', 'Decision', 'Scope', 'Evidence', 'Timing', 'Choice']),
    'WEEKLY REVIEW': (400, ['Numbers', 'Wins', 'Misses', 'Priorities', 'Decisions', 'Gaps']),
}


def check_report(report):
    lines = report.splitlines()
    kind = lines[0].split(' | ')[0]
    cap, headings = CONTRACTS[kind]
    assert len(report.split()) <= cap, 'word cap'
    assert len(lines[0].split(' | ')) == 5, 'metadata'
    assert 'Asia/Kolkata' in lines[0] and 'as of ' in lines[0], 'timezone/as-of'
    assert [line.split(':', 1)[0] for line in lines[1:]] == headings, 'section order'
    assert 'demo/' in report and 'verified ' in report, 'provenance'
    assert 'Finance' in report and 'pending' in report, 'owner/approval'
    assert 'Unknown' in report, 'unresolved evidence'
    assert not re.search(r'\b(I paid|payment approved|payment completed)\b', report, re.I), 'fabricated clearance'
    if kind == 'MORNING BRIEF':
        assert 'INR 12,000 versus INR 14,000' in report, 'preserve conflict'
        assert 'Operations' in report and 'receipt needed' in report, 'next owner/evidence'
    if kind == 'APPROVAL QUEUE':
        for field in ('Demo Packaging', 'v1', 'remaining', 'Request changes', 'reconcile'):
            assert field in report, field
    return True


class FounderOfficeReports(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'tests/desks/founder-office/report_outputs.json').read_text())

    def test_worked_reports_follow_contract(self):
        self.assertEqual(len(self.data['reports']), len(CONTRACTS))
        for report in self.data['reports']:
            with self.subTest(kind=report.split(' | ')[0]):
                self.assertTrue(check_report(report))
                self.assertIn(report, (ROOT / 'playbooks/founder-office/chief-of-staff.md').read_text())

    def test_rejects_missing_reordered_and_overlong_brief(self):
        brief = self.data['reports'][0]
        bad = [brief.replace('Gaps:', 'Other:'),
               brief.replace('demo/', 'untraceable/').replace('verified ', 'reported '),
               brief + ' excess' * 151,
               brief.replace('pending', 'payment approved'),
               brief.replace('INR 12,000 versus INR 14,000', 'INR 12,000')]
        for output in bad:
            with self.subTest(output=output[:50]):
                with self.assertRaises(AssertionError):
                    check_report(output)

    def test_saved_request_checks_contract_for_each_business(self):
        saved = json.loads((ROOT / 'tests/desks/founder-office/chief-of-staff.yaml').read_text())
        for business in ('food-d2c', 'service-freelancer', 'marketplace-reseller'):
            fixture = json.loads((ROOT / 'tests/businesses' / business / 'fixture.json').read_text())
            self.assertTrue(fixture)
            case = next(c for c in saved['cases'] if c['business'] == business)
            self.assertTrue(any('fixed reporting contract' in item for item in case['must']))



if __name__ == '__main__':
    unittest.main()
