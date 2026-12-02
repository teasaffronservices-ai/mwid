"""Guard source resolution and the separation of fixture facts from authored overlays.

These checks do not certify tax law or claim model execution.
"""
import datetime
import json
from pathlib import Path
import re
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]


class TaxComplianceContracts(unittest.TestCase):
    def test_named_rules_resolve_with_provenance(self):
        rules = {}
        for path in (ROOT / 'rules/india').glob('*.yaml'):
            for rule in yaml.safe_load(path.read_text()):
                self.assertNotIn(rule['rule'], rules)
                rules[rule['rule']] = rule
        books = list((ROOT / 'playbooks/tax-and-compliance').glob('*.md'))
        for book in books:
            text = book.read_text()
            self.assertNotIn('raw.githubusercontent.com', text)
            self.assertNotIn('was inaccessible', text)
            for name in re.findall(r'`([^`]+)`', text):
                if name not in rules:
                    continue
                rule = rules[name]
                with self.subTest(book=book.name, rule=name):
                    for field in ('applies_to', 'value', 'source', 'checked', 'next_check'):
                        self.assertTrue(rule[field])
                    self.assertRegex(rule['source'], r'^https://[^/]+\.(gov|nic)\.in/')
                    self.assertLessEqual(datetime.date.fromisoformat(str(rule['checked'])),
                                         datetime.date.fromisoformat(str(rule['next_check'])))
        # Exact review requests must resolve, not disappear through a typo.
        for name in ('Monthly GSTR-3B baseline', 'Composition turnover limits',
                     'Composition filing calendar', 'GSTR-3B daily late fee',
                     'GST delayed payment interest', 'TDS deposit baseline',
                     'TDS quarterly statements baseline', 'Resident contractor TDS',
                     'Resident professional TDS', 'Advance tax instalments',
                     'ITR category baseline', 'AY 2026-27 audit category extension'):
            self.assertIn(name, rules)
            self.assertTrue(any(f'`{name}`' in b.read_text() for b in books), name)

    def test_all_businesses_remain_blocked_on_actual_evidence(self):
        data = json.loads((ROOT / 'tests/desks/tax-and-compliance/repair_walkthroughs.json').read_text())
        self.assertEqual({c['business'] for c in data['cases']},
                         {'food-d2c', 'service-freelancer', 'marketplace-reseller'})
        locations = json.loads((ROOT / 'tests/onboarding/businesses.json').read_text())
        for case in data['cases']:
            fixture = json.loads((ROOT / case['fixture']).read_text())
            actual = case['actual_result']
            overlay = case['hypothetical_overlay']
            self.assertIn(case['state'], locations[case['business']]['state'])
            self.assertEqual(actual['approval'], 'pending')
            self.assertTrue(actual['holds'])
            self.assertTrue(overlay['synthetic'])
            self.assertIn('provisional', overlay['extension_check'])
            self.assertEqual(len(case['desk_walkthrough']), 4)
            records = {row['id']: row for row in fixture['records']}
            if case['business'] == 'service-freelancer':
                self.assertEqual(records['tax_records-legacy']['values']['withholding_certificate'], 'missing')
                self.assertIn('2027-01-22', overlay['quarterly_dates'])
                self.assertNotIn('2026-11-20', overlay['monthly_dates'])
            else:
                self.assertIn(records['registrations-legacy']['values']['gst'], ('unknown', 'reported-unverified'))
                self.assertIn('2026-11-20', overlay['monthly_dates'])
                self.assertIn('2027-01-31', overlay['quarterly_dates'])

    def test_calendar_examples_keep_boundaries_and_provenance(self):
        calendar = (ROOT / 'playbooks/tax-and-compliance/calendar.md').read_text()
        self.assertIn('Baseline date | Extension evidence/confirmed date', calendar)
        self.assertIn('no live extension check', calendar)
        self.assertIn('2027', calendar)
        self.assertIn('31 August 2027', calendar)
        for rule in yaml.safe_load((ROOT / 'rules/india/income-tax.yaml').read_text()):
            self.assertLessEqual(datetime.date.fromisoformat(str(rule['checked'])),
                                 datetime.date.fromisoformat(str(rule['next_check'])), rule['rule'])
        # Arithmetic examples must not overstate the proposal or become a paid receipt.
        income = (ROOT / 'playbooks/tax-and-compliance/income-tax-and-tds.md').read_text()
        self.assertIn('additional proposal INR 30000', income)
        self.assertIn('Pending; no payment', income)


if __name__ == '__main__':
    unittest.main()
