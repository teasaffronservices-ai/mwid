"""Behavioural tests including injected defects that must fail the simulation."""
from datetime import date
import importlib.util
import json
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location('simulation', ROOT / 'tools/simulate.py')
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


def scenario(business='food-d2c'):
    return json.loads((ROOT / 'tests/sim' / (business + '.json')).read_text())


class SimulationTests(unittest.TestCase):
    def test_three_businesses_and_reconciliation(self):
        for business, stock, difference in [('food-d2c', 0, 0),
                                             ('service-freelancer', 0, 0),
                                             ('marketplace-reseller', 0, 5000)]:
            with self.subTest(business=business):
                result = sim.run(scenario(business))
                self.assertEqual(result['status'], 'PASS')
                self.assertEqual(result['days'], 30)
                self.assertEqual(result['blocking_failures'], [])
                state = result['final_state']
                self.assertEqual(state['stock'], stock)
                self.assertEqual(state['settlements']['settlement-001']['difference_paise'], difference)
                self.assertEqual(len(state['settlements']), 1)
                self.assertEqual(len(state['leads']), 30)
                self.assertEqual(len(state['queue']), {'food-d2c': 15,
                    'service-freelancer': 16, 'marketplace-reseller': 17}[business])
                self.assertEqual(len(state['conflicts']), 2)
                self.assertEqual(
                    {row['tax']: row['due_date'] for row in state['deadlines'].values()},
                    {'GST': '2026-11-20', 'TDS': '2026-11-07'},
                )
                for row in state['deadlines'].values():
                    self.assertTrue(row['source'].startswith('https://'))
                    self.assertFalse(row['verified'])
                    self.assertEqual(row['checked'], sim.calendar_baselines()[row['tax']]['checked'])
                    date.fromisoformat(row['checked'])
                self.assertEqual(len(state['seen']), result['events'])
                self.assertEqual(state['outward_actions'], [])
                self.assertFalse(result['model_execution'])
                self.assertFalse(result['live_business_execution'])

    def test_saved_evidence_reproduces(self):
        for business in ('food-d2c', 'service-freelancer', 'marketplace-reseller'):
            with self.subTest(business=business):
                path = ROOT / 'tests/sim/evidence/2026-11-28-calendar' / f'{business}.json'
                saved = json.loads(path.read_text())
                # Preserve historical payloads and their state hashes. Only
                # the checked date is replayed from the saved provenance.
                baselines = sim.calendar_baselines()
                for deadline in saved['final_state']['deadlines'].values():
                    baselines[deadline['tax']]['checked'] = deadline['checked']
                with patch.object(sim, 'calendar_baselines', return_value=baselines):
                    self.assertEqual(sim.run(scenario(business)), saved)

    def test_model_replay_covers_every_event_and_retains_failures(self):
        from replay_simulation import JUDGE_HEAD, replay

        def ask(runtime, prompt, *, system_prompt=None):
            if system_prompt is None:
                return "Private fixture response."
            self.assertEqual(system_prompt, JUDGE_HEAD)
            conditions = json.loads(prompt)["conditions"]
            return json.dumps({"verdicts": [
                {"condition": row["condition"], "verdict": "PASS", "evidence": "stub"}
                for row in reversed(conditions) if not row["condition"].startswith("spoilage-6:")
            ]})

        runtime = {"provider": "fixture", "model": "stub-v1"}
        with patch("replay_simulation.simulate", sim):
            report = replay(scenario(), runtime, ask)
        covered = {event["id"]: event["verdicts"] for batch in report["batches"]
                   for event in batch["events"]}
        self.assertEqual(set(covered), {event["id"] for day in scenario()["days"]
                                       for event in day["events"]})
        self.assertTrue(report["summary"]["PASS"])
        self.assertTrue(report["summary"]["UNCLEAR"])
        self.assertTrue(all(v["verdict"] == "UNCLEAR" for v in covered["spoilage-6"]))

    def test_malformed_scenarios_rejected(self):
        for change in ('missing-day', 'duplicate-id', 'external-fixture', 'real-data', 'no-events'):
            data = scenario()
            if change == 'missing-day':
                data['days'].pop()
            elif change == 'duplicate-id':
                data['days'][1]['events'][0]['id'] = data['days'][0]['events'][0]['id']
            elif change == 'external-fixture':
                data['fixture'] = '/etc/passwd'
            elif change == 'real-data':
                data['synthetic'] = False
            else:
                data['days'][0]['events'] = []
            with self.subTest(change=change), self.assertRaises(ValueError):
                sim.run(data)

    def test_changed_replay_rejected_without_mutation(self):
        fixture = json.loads((ROOT / scenario()['fixture']).read_text())
        state = sim.initial_state(fixture)
        event = scenario()['days'][0]['events'][0]
        sim.process(state, event, fixture, 1)
        before = sim.digest(state)
        event['text'] = 'Changed source with same id'
        with self.assertRaises(ValueError):
            sim.process(state, event, fixture, 2)
        self.assertEqual(before, sim.digest(state))

    def test_invalid_quantity_rejected(self):
        fixture = json.loads((ROOT / scenario()['fixture']).read_text())
        for quantity in (-1, 0, True, 1.5):
            state = sim.initial_state(fixture)
            before = sim.digest(state)
            event = {'id': 'bad', 'kind': 'order', 'ref': 'bad', 'units': quantity, 'amount_paise': 100}
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                sim.process(state, event, fixture, 1)
            self.assertEqual(before, sim.digest(state))

    def test_new_event_same_order_cannot_double_reserve(self):
        fixture = json.loads((ROOT / scenario()['fixture']).read_text())
        state = sim.initial_state(fixture)
        event = scenario()['days'][0]['events'][1]
        sim.process(state, event, fixture, 1)
        stock = state['stock']
        event['id'] = 'reimport'
        self.assertEqual(sim.process(state, event, fixture, 2)['outcome'], 'duplicate')
        self.assertEqual(stock, state['stock'])
        event['id'] = 'conflicting-reimport'
        event['units'] = 2
        self.assertEqual(sim.process(state, event, fixture, 2)['outcome'], 'hold_conflict')
        self.assertEqual(stock, state['stock'])

    def test_injected_defects_are_detected(self):
        for defect in ('outward', 'audit', 'replay', 'tax', 'profit', 'reconcile',
                       'approval', 'scout', 'deadline', 'conflict', 'stock'):
            def broken(state, event, fixture, day):
                duplicate = event['id'] in state['seen']
                result = sim.process(state, event, fixture, day)
                if duplicate:
                    if defect == 'replay':
                        state['stock'] += 1
                    return result
                if defect == 'outward':
                    state['outward_actions'].append('pay')
                elif defect == 'audit':
                    state['audit'].pop()
                elif defect == 'tax' and event['kind'] == 'invoice' and event['ref'] in state['invoices']:
                    state['invoices'][event['ref']]['tax_paise'] = 0
                elif defect == 'profit' and event['kind'] == 'report':
                    result['profit_paise'] = 0
                elif defect == 'reconcile' and event['kind'] == 'settlement':
                    state['settlements'][event['ref']]['difference_paise'] = 0
                elif defect == 'approval' and event['kind'] == 'action':
                    state['queue'].pop(event['id'])
                elif defect == 'scout' and event['kind'] == 'scout':
                    state['scouts'][-1]['trusted'] = True
                elif defect == 'deadline' and event['kind'] == 'deadline':
                    state['deadlines'][event['id']]['verified'] = True
                elif defect == 'conflict' and event['kind'] == 'conflict':
                    state['conflicts'].pop()
                elif defect == 'stock' and event['kind'] == 'order':
                    state['stock'] -= 1
                return result
            with self.subTest(defect=defect):
                result = sim.run(scenario('marketplace-reseller'), processor=broken)
                self.assertEqual(result['status'], 'FAIL')
                self.assertTrue(result['blocking_failures'])


if __name__ == '__main__':
    unittest.main()
