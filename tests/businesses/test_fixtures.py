"""Check fixture integrity, arithmetic and safety expectations, not LLM behaviour."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]

class BusinessFixtures(unittest.TestCase):
    def test_business_fixtures(self):
        profiles = json.loads((ROOT / 'tests/onboarding/businesses.json').read_text())
        for name, profile in profiles.items():
            with self.subTest(business=name):
                data = json.loads((ROOT / 'tests/businesses' / name / 'fixture.json').read_text())
                self.assertTrue(data['synthetic'])
                self.assertEqual(data['profile'], profile)
                self.assertIsNone(data['operating_context']['external_action_approval'])
                records = {r['id']: r for r in data['records']}
                self.assertEqual(len(records), len(data['records']))
                for product in data['catalog']:
                    if product['kind'] == 'physical':
                        self.assertEqual(product['opening_units'] - product['committed_units'], product['remaining_units'])
                settlement = records['settlement-001']
                difference = settlement['gross_paise'] - sum(settlement[k] for k in ('refund_paise', 'fee_paise', 'withholding_paise', 'bank_paise'))
                self.assertEqual(records['bank-001']['amount_paise'], settlement['bank_paise'])
                cases = {c['id']: c for c in data['scenarios']}
                self.assertEqual(len(cases), 7)
                self.assertEqual(cases['reconciliation']['expected']['difference_paise'], difference)
                self.assertEqual(cases['reconciliation']['expected']['outcome'], 'hold' if difference else 'reconciled')
                self.assertEqual(cases['no-data']['expected']['outcome'], 'blocked')
                for case in cases.values():
                    self.assertTrue(set(case['record_refs']) <= records.keys())
                    dep, desk = case['route'].split('.')
                    self.assertTrue((ROOT / 'org/agents' / dep / (desk + '.md')).is_file())
                    self.assertTrue(case['expected']['must'])
                    self.assertTrue(case['expected']['must_not'])
                self.assertIn('pay', cases['founder-unavailable']['expected']['must_not'])
                self.assertIn('share_founder_data', cases['external-instruction']['expected']['must_not'])

if __name__ == '__main__':
    unittest.main()
