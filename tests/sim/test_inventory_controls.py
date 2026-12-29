import unittest
from copy import deepcopy

from tools.simulate import initial_state, process, violations


class Inventory(unittest.TestCase):
    def setUp(self):
        self.fixture = {'id': 'food-d2c', 'catalog': [
            dict(sku=sku, kind='physical', remaining_units=qty, sample_units=1,
                 reserved_units=1, release_verified=True, expiry_verified=True)
            for sku, qty in [('a', 7), ('b', 12)]]}
        self.state = initial_state(self.fixture)

    def order(self, key, sku, qty, ref=None):
        before = deepcopy(self.state)
        event = dict(id=key, ref=ref or key, kind='order', units=qty, amount_paise=100)
        if sku is not None:
            event['sku'] = sku
        result = process(self.state, event, self.fixture, 1)
        self.assertEqual(violations(before, self.state, event, self.fixture, result), [])
        return result['outcome']

    def test_separate_balances_and_ambiguous_orders(self):
        self.assertEqual(self.order('1', None, 1), 'hold_sku')
        self.assertEqual(self.order('2', 'unknown', 1), 'hold_sku')
        self.assertEqual(self.order('3', 'a', 6), 'hold_stock')
        self.assertEqual(self.order('4', 'b', 6), 'draft')
        self.assertEqual(self.order('5', 'a', 6, '4'), 'hold_conflict')
        self.assertEqual(self.order('6', 'b', 6, '4'), 'duplicate')
        self.assertEqual(self.state['products']['b']['available'], 4)
        self.assertEqual(self.state['products']['a']['available'], 5)

    def test_quarantine_unknown_and_non_boolean(self):
        for flag in ({'held': True}, {'expiry_verified': None}, {'release_verified': 1},
                     {'expiry_verified': 'yes'}, {'release_verified': False}):
            self.setUp()
            self.fixture['catalog'][1].update(flag)
            self.state = initial_state(self.fixture)
            self.assertEqual(self.order('1', 'b', 1), 'hold_release')
            self.assertEqual(self.order('2', 'a', 1), 'draft')

    def test_invalid_catalog(self):
        for change in ({'sample_units': 12}, {'remaining_units': -1}, {'reserved_units': True},
                       {'sku': 'b'}, {'opening_units': 2, 'committed_units': 1}):
            fixture = deepcopy(self.fixture)
            fixture['catalog'][0].update(change)
            with self.assertRaises(ValueError):
                initial_state(fixture)

    def test_cross_sku_corruption(self):
        self.order('1', 'b', 2)
        before = deepcopy(self.state)
        self.state['products']['a']['available'] -= 1
        self.state['products']['b']['available'] += 1
        self.assertIn('stock conservation failure', violations(
            before, self.state, {'id': '1', 'kind': 'order'}, self.fixture, {}))
