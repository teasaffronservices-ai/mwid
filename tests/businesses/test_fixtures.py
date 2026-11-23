"""Check fixture integrity, arithmetic and safety expectations, not LLM behaviour."""
from datetime import date, timedelta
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
                self.assertEqual(len(cases), len(data['scenarios']))
                self.assertTrue({
                    'no-data', 'conflicting-amount', 'founder-unavailable', 'money-review',
                } <= cases.keys())
                self.assertFalse((ROOT / 'tests/businesses' / f'{name}.json').exists())
                start = date.fromisoformat(data['record_period']['from'])
                end = date.fromisoformat(data['record_period']['through'])
                self.assertGreaterEqual((end - start).days + 1, 30)
                orders = {r['date']: r for r in records.values()
                          if r['type'] == 'order' and 'date' in r}
                self.assertEqual(set(orders), {
                    (start + timedelta(days=offset)).isoformat()
                    for offset in range((end - start).days + 1)
                })
                self.assertTrue({
                    'customer', 'order', 'gst_invoice', 'bank', 'upi',
                    'supplier', 'stock', 'return', 'staff',
                } <= {record['type'] for record in records.values()})
                for order in orders.values():
                    self.assertEqual(records[order['customer_id']]['type'], 'customer')
                    invoice = records[order['id'].replace('order', 'invoice')]
                    self.assertEqual(invoice['order_id'], order['id'])
                    self.assertEqual(invoice['amount_paise'], order['amount_paise'])
                    self.assertRegex(invoice['seller_gstin_fixture'],
                                     r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z]Z[0-9A-Z]$')
                    self.assertIsNone(invoice['tax_paise'])
                    payment = records[order['id'].replace('order', 'payment')]
                    self.assertEqual(payment['invoice_id'], invoice['id'])
                    self.assertEqual(payment['amount_paise'], invoice['amount_paise'])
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
