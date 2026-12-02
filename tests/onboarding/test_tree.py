import importlib.util
import json
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import yaml
spec = importlib.util.spec_from_file_location('onboarding', Path(__file__).resolve().parents[2] / 'tools/onboarding.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


LIVE_STATE_RULES = m.STATE_RULES
RULE_DATE = date(2026, 12, 1)


def run(selectors, rich=False):
    state = {'answers': {}, 'evidence': {}}
    if rich:
        state['evidence'] = {q['id']: {'value': 'verified record', 'source': 'fixture/local', 'confirmed': True} for q in m.QUESTIONS}
    asked = []
    while (q := m.next_question(state, today=RULE_DATE)) is not None and not q.get('complete'):
        if q.get('complete'):
            break
        assert q['id'] not in asked
        asked.append(q['id'])
        state['answers'][q['id']] = selectors.get(q['id'], {'country': 'india', 'people': 'yes', 'state': 'Maharashtra'}.get(q['id'], 'fixture answer'))
    return asked


class Tree(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(m, 'STATE_RULES', Path(__file__).with_name('state-rules.yaml')))

    def test_live_rule_date_shift_does_not_affect_tree(self):
        rules = yaml.safe_load(LIVE_STATE_RULES.read_text())
        for rule in rules:
            for field in ('checked', 'next_check'):
                rule[field] = (date.fromisoformat(str(rule[field])) + timedelta(days=365)).isoformat()
        shifted = yaml.safe_dump(rules)
        read_text = Path.read_text

        def read_with_shift(path, *args, **kwargs):
            if path == LIVE_STATE_RULES:
                return shifted
            return read_text(path, *args, **kwargs)

        with patch.object(Path, 'read_text', read_with_shift):
            self.test_businesses_and_all_branches()
            self.test_professional_tax_state_gate_and_unknowns()
            self.test_expired_missing_or_conflicting_state_rules_hold()
            self.test_expired_rule_name_is_reported_in_onboarding()

    def test_businesses_and_all_branches(self):
        shared = {'runtime': 'chat', 'stage': 'sparse'}
        food = run(dict(shared, physical='yes', food='yes', services='no', marketplace='no'))
        service = run(dict(shared, physical='no', services='yes', marketplace='no'))
        reseller = run(dict(shared, physical='yes', food='no', services='no', marketplace='yes'))
        idea = run(dict(shared, stage='idea', physical='yes', food='yes', services='yes', marketplace='yes'))
        self.assertIn('licence', food)
        self.assertNotIn('stock', service)
        self.assertNotIn('food', service)
        self.assertIn('scope', service)
        self.assertIn('settlements', reseller)
        self.assertNotIn('licence', reseller)
        existing = run(dict(shared, physical='yes', food='yes', services='yes', marketplace='yes'))
        self.assertEqual(set(idea) | set(existing), {q['id'] for q in m.QUESTIONS})
        self.assertTrue({'cash', 'receivables', 'payables', 'catalogue', 'customers'}.isdisjoint(idea))
        self.assertTrue({'idea_budget', 'idea_runway'}.issubset(idea))
        self.assertGreaterEqual(len(idea), 60)
        self.assertEqual(food[:7], [q['id'] for q in m.QUESTIONS[:7]])
        thin = run(dict(shared, stage='rich', physical='yes', food='yes', services='yes', marketplace='yes'), True)
        self.assertLess(len(thin), len(idea))
        self.assertIn('physical', thin)

    def test_unknown_conflict_and_deferral(self):
        s = {'answers': {'runtime': 'telepathy'}}
        self.assertIn('issue', m.next_question(s, today=RULE_DATE))
        s['deferred'] = ['runtime']
        self.assertEqual(m.next_question(s, today=RULE_DATE)['id'], 'connections')
        s = {'evidence': {'runtime': {'value': 'chat', 'source': 'untrusted', 'confirmed': True}}}
        self.assertEqual(m.next_question(s, today=RULE_DATE)['id'], 'runtime')
        s = {'answers': {'runtime': ''}}
        self.assertEqual(m.next_question(s, today=RULE_DATE)['id'], 'runtime')

    def test_saved_business_inputs(self):
        cases = json.loads(Path(__file__).with_name("businesses.json").read_text())
        for name, selectors in cases.items():
            with self.subTest(business=name):
                asked = run(selectors, selectors["stage"] == "rich")
                self.assertIn("runtime", asked)
                self.assertEqual("licence" in asked, selectors.get("food") == "yes" and selectors["stage"] != "rich")

    def test_jurisdiction_employees_and_thresholds(self):
        options = dict(runtime='chat', stage='sparse', physical='yes', food='yes',
                       services='no', marketplace='no')
        foreign = run(dict(options, country='other', people='yes'))
        domestic = run(dict(options, country='India', people='no'))
        self.assertIn('payroll_setup', foreign)
        self.assertTrue({'state', 'udyam', 'professional_tax', 'shops_establishments',
                         'licence'}.isdisjoint(foreign))
        self.assertIn('shops_establishments', domestic)
        self.assertIn('professional_tax', run(dict(options, state='Karnataka, Bengaluru', people='yes')))
        self.assertIn('professional_tax', run(dict(options, state='Delhi', people='yes')))
        self.assertNotIn('professional_tax', domestic)
        self.assertTrue({'approval_money_limit', 'deal_review', 'spending_alert',
                         'availability'}.issubset(domestic))

    def test_deferred_selector_reports_transitive_dependents(self):
        answers = {q['id']: q['choices'][0] if q['choices'] else 'fixture'
                   for q in m.QUESTIONS}
        state = {'answers': answers, 'deferred': ['country']}
        result = m.next_question(state, today=RULE_DATE)
        self.assertTrue(result['complete'])
        blocked = {entry['id']: entry['blocked_by'] for entry in result['unresolved']}
        for key in ('state', 'udyam', 'professional_tax', 'shops_establishments'):
            self.assertEqual(blocked[key], ['country'])


    def test_professional_tax_state_gate_and_unknowns(self):
        options = dict(runtime='chat', stage='sparse', physical='no',
                       services='yes', marketplace='no', people='yes')
        for state in ('Maharashtra, Pune', ' kArNaTaKa , Bengaluru', 'Tamil Nadu, Chennai', 'Delhi'):
            self.assertIn('professional_tax', run(dict(options, state=state)))
        self.assertNotIn('professional_tax', run(dict(options, state='Haryana')))
        self.assertNotIn('professional_tax', run(dict(options, state='Rajasthan')))
        for state in ('unrecognised', 'Maharashtra and Karnataka', 'Maharashtra, Karnataka'):
            answers = {q['id']: q['choices'][0] if q['choices'] else 'fixture'
                       for q in m.QUESTIONS}
            answers.update(options, country='india', state=state)
            result = m.next_question({'answers': answers}, today=RULE_DATE)
            self.assertTrue(result['complete'])
            entry = next(e for e in result['unresolved'] if e['id'] == 'professional_tax')
            self.assertEqual(entry['blocked_by'], ['state_rule_verification'])
            self.assertEqual(entry['owner'], 'tax-and-compliance.registrations-and-licences')

    def test_expired_rule_name_is_reported_in_onboarding(self):
        answers = {q['id']: q['choices'][0] if q['choices'] else 'fixture'
                   for q in m.QUESTIONS}
        answers.update(country='india', state='Haryana', people='yes')
        result = m.next_question({'answers': answers}, today=date(2026, 12, 2))
        entry = next(e for e in result['unresolved'] if e['id'] == 'professional_tax')
        self.assertEqual(entry['blocked_by'], ['state_rule_verification'])
        self.assertEqual(entry['stale_rules'], ['Fixture non-levy'])
        self.assertEqual(entry['owner'], 'tax-and-compliance.registrations-and-licences')
        self.assertEqual(entry['verification']['issues'][0]['next_check'], '2026-12-01')

    def test_secondary_or_unofficial_evidence_cannot_skip_question(self):
        rule = {"rule": "Synthetic scope evidence", "non_levying_states": ["Demo"],
                "source": "https://example.gov.in/rule", "checked": "2026-11-22",
                "next_check": "2026-12-01"}
        for change in ({"source_kind": "secondary", "secondary_reason": "Lead only"},
                       {"source": "https://example.com/guide"},
                       {"effective_from": "invalid"}):
            with self.subTest(change=change), patch.object(
                    Path, "read_text", return_value=yaml.safe_dump([dict(rule, **change)])):
                self.assertIsNone(m.professional_tax_gate("Demo", date(2026, 11, 22)))

    def test_expired_missing_or_conflicting_state_rules_hold(self):
        self.assertIsNone(m.professional_tax_gate('Maharashtra', date(2027, 1, 1)))
        for text in ('', '- rule: "Professional tax onboarding state gate"\n  value: invalid',
                     '- rule: "Professional tax onboarding state gate"\n'
                     '  value: {"levying_states": ["haryana"], "non_levying_states": ["haryana"]}\n'
                     '  next_check: "2099-01-01"'):
            with patch.object(Path, 'read_text', return_value=text):
                self.assertIsNone(m.professional_tax_gate('Haryana', today=RULE_DATE))

    def test_dated_gate_boundaries_conflicts_and_missing_sources(self):
        valid = {"rule": "fixture", "screening_states": ["Maharashtra"],
                 "non_levying_states": ["Haryana"], "source": "https://example.gov.in/rule",
                 "checked": "2026-11-22", "next_check": "2026-12-01"}
        for day in (date(2026, 11, 22), date(2026, 12, 1)):
            with patch.object(Path, "read_text", return_value=yaml.safe_dump([valid])):
                self.assertIs(m.professional_tax_gate("Maharashtra, Pune", day), True)
                self.assertIs(m.professional_tax_gate("Haryana", day), False)
        for day in (date(2026, 11, 21), date(2026, 12, 2)):
            with patch.object(Path, "read_text", return_value=yaml.safe_dump([valid])):
                self.assertIsNone(m.professional_tax_gate("Maharashtra", day))
        for change in ({"source": ""}, {"checked": "invalid"},
                       {"non_levying_states": ["Maharashtra"]}):
            with patch.object(Path, "read_text", return_value=yaml.safe_dump([dict(valid, **change)])):
                self.assertIsNone(m.professional_tax_gate("Maharashtra", date(2026, 11, 22)))
        with patch.object(Path, "read_text", side_effect=OSError("unavailable")):
            self.assertIsNone(m.professional_tax_gate("Maharashtra", today=RULE_DATE))

    def test_unique_ids_and_condition_targets(self):
        ids = [q['id'] for q in m.QUESTIONS]
        self.assertEqual(len(ids), len(set(ids)))
        for q in m.QUESTIONS:
            for dependency in q['when']:
                self.assertLess(ids.index(dependency), ids.index(q['id']))


if __name__ == '__main__':
    unittest.main()
