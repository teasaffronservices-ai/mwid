"""Expiry warnings, real heartbeat dispatch and retained re-fetch evidence."""
from datetime import date, timedelta
import importlib.util
import json
import sqlite3
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools import recheck_rules as recheck
from tools import onboarding
from tools import heartbeat
from tools.rule_validation import validate_rules, source_error


class RuleRecheckExitTests(unittest.TestCase):
    def test_daily_recheck_names_cluster_fourteen_days_ahead(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            registry = root / 'rules/india'
            registry.mkdir(parents=True)
            rules = [dict(rule(), rule=f'Fixture {index}', checked='2026-11-01',
                          next_check=('2026-12-01' if index < 3 else '2026-12-07'))
                     for index in range(6)]
            (registry / 'state.yaml').write_text(yaml.safe_dump(rules))
            state = root / 'state'
            fetch = unittest.mock.Mock(side_effect=AssertionError)
            early = recheck.recheck(root, state, date(2026, 11, 16), fetch)
            self.assertEqual(early['expiry_cluster_rules'], [])
            report = recheck.recheck(root, state, date(2026, 11, 17), fetch)
            self.assertEqual(report['review_queue'], [])
            self.assertEqual([row['rule'] for row in report['expiry_cluster_rules']],
                             [item['rule'] for item in rules])
            self.assertEqual(report['expiry_cluster_rules'][0]['source'], rules[0]['source'])
            fetch.assert_not_called()

    def test_expired_rule_remains_held_after_successful_source_check(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            registry = root / 'rules/india'
            registry.mkdir(parents=True)
            (registry / 'state.yaml').write_text(yaml.safe_dump([rule()]))
            fetch = unittest.mock.Mock(return_value={'sha256': 'fixture'})
            report = recheck.recheck(root, root / 'state', date(2026, 12, 2), fetch)
            entry = report['review_queue'][0]
            self.assertEqual(entry['review_status'], 'held')
            self.assertEqual(entry['observation']['status'], 'fetched')
            self.assertEqual(entry['next_check'], rule()['next_check'])

    def test_report_mode_treats_source_outage_as_review_data(self):
        result = {"review_queue": [{}], "expiry_cluster_rules": [], "failed_rules": ["blocked"]}
        with patch.object(recheck, "recheck", return_value=result), patch("builtins.print"):
            with patch.object(sys, "argv", ["recheck_rules"]):
                self.assertEqual(recheck.main(), 1)
            with patch.object(sys, "argv", ["recheck_rules", "--report-source-outages"]):
                self.assertEqual(recheck.main(), 0)
                with patch.object(recheck, "recheck", side_effect=sqlite3.Error):
                    self.assertEqual(recheck.main(), 1)


def rule():
    return dict(rule='Synthetic payroll rule', applies_to='Synthetic employer', value='Evidence only',
                source='https://example.gov.in/act', checked='2026-11-22', next_check='2026-12-01',
                screening_states=['Demo State'], corroborating_source='https://other.gov.in/act')


class RuleExpiryTests(unittest.TestCase):
    def test_manual_confirmation_requires_quote_and_locator(self):
        for method in ("builder-read", "person"):
            with self.subTest(method=method):
                block = dict(rule(), confirmed_by=method)
                errors, _ = validate_rules(yaml.safe_dump([block]), "fixture", date(2026, 11, 23))
                self.assertTrue(any("quote must contain" in error for error in errors))
                self.assertTrue(any("missing quote locator" in error for error in errors))
                block.update(quote="Evidence only.", locator="Section 1")
                self.assertFalse(validate_rules(
                    yaml.safe_dump([block]), "fixture", date(2026, 11, 23)
                )[0])

    def test_gate_corroboration_must_be_distinct_and_official(self):
        block = rule()
        today = date(2026, 11, 23)
        for source in (block["source"], "https://example.com/summary"):
            with self.subTest(source=source):
                block["corroborating_source"] = source
                errors, _ = validate_rules(yaml.safe_dump([block]), "fixture", today)
                self.assertTrue(any("corroborating" in error for error in errors))
        del block["corroborating_source"]
        errors, _ = validate_rules(yaml.safe_dump([block]), "fixture", today)
        self.assertTrue(any("requires a second official source" in error for error in errors))
        block["unresolved_states"] = block.pop("screening_states")
        self.assertFalse(validate_rules(yaml.safe_dump([block]), "fixture", today)[0])

    def test_warning_starts_seven_days_before_and_names_rule(self):
        text = yaml.safe_dump([rule()])
        self.assertFalse(validate_rules(text, 'fixture', date(2026, 11, 23))[1])
        for today in (date(2026, 11, 24), date(2026, 12, 1), date(2026, 12, 2)):
            errors, warnings = validate_rules(text, 'fixture', today)
            self.assertFalse(errors)
            self.assertIn('Synthetic payroll rule', warnings[0])
            self.assertIn('2026-12-01', warnings[0])

    def test_prefetch_before_expiry_caches_success_and_never_renews(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            rules = root / 'rules/india'
            rules.mkdir(parents=True)
            registry = rules / 'state.yaml'
            registry.write_text(yaml.safe_dump([rule()]))
            original = registry.read_bytes()
            fetch = unittest.mock.Mock(return_value={'sha256': 'a' * 64, 'bytes': 20,
                                                     'content_type': 'application/pdf', 'http_status': 200})
            state = root / 'state'
            self.assertFalse(recheck.recheck(root, state, date(2026, 11, 23), fetch)['review_queue'])
            first = recheck.recheck(root, state, date(2026, 11, 24), fetch)
            self.assertEqual(len(first['review_queue']), 1)
            self.assertEqual(first['review_queue'][0]['rule'], rule()['rule'])
            self.assertFalse(first['legal_verification'])
            recheck.recheck(root, state, date(2026, 11, 24), fetch)
            self.assertEqual(fetch.call_count, 1)
            failed = recheck.recheck(root, state, date(2026, 11, 25),
                                     unittest.mock.Mock(side_effect=OSError('network')))
            self.assertEqual(failed['failed_rules'], [rule()['rule']])
            saved = next(iter(failed['observations'].values()))
            self.assertEqual(saved['last_success']['sha256'], 'a' * 64)
            retry = recheck.recheck(root, state, date(2026, 11, 25), fetch)
            self.assertFalse(retry['failed_rules'])
            self.assertEqual(registry.read_bytes(), original)
            self.assertEqual(json.loads((state / 'rule-review.json').read_text()), retry)

    def test_changed_response_queues_review_not_legal_acceptance(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'rules/india').mkdir(parents=True)
            (root / 'rules/india/state.yaml').write_text(yaml.safe_dump([rule()]))
            fetch = unittest.mock.Mock(side_effect=[{'sha256': 'a'}, {'sha256': 'b'}])
            recheck.recheck(root, root / 'state', date(2026, 11, 24), fetch)
            result = recheck.recheck(root, root / 'state', date(2026, 11, 25), fetch)
            self.assertTrue(result['review_queue'][0]['observation']['changed'])
            self.assertFalse(result['legal_verification'])

    def test_stale_onboarding_names_rule_and_owner(self):
        answers = {q['id']: q['choices'][0] if q['choices'] else 'fixture'
                   for q in onboarding.QUESTIONS}
        answers.update(country='india', state='Demo State', people='yes')
        with patch.object(Path, 'read_text', return_value=yaml.safe_dump([rule()])):
            result = onboarding.next_question({'answers': answers}, today=date(2026, 12, 2))
        entry = next(x for x in result['unresolved'] if x['id'] == 'professional_tax')
        self.assertEqual(entry['verification']['rules'], ['Synthetic payroll rule'])
        self.assertEqual(entry['verification']['issues'][0]['next_check'], '2026-12-01')
        self.assertEqual(entry['owner'], 'tax-and-compliance.registrations-and-licences')

    def test_heartbeat_dispatches_rule_recheck_without_model(self):
        jobs = heartbeat.due_jobs({}, {}, [], [])
        self.assertIn(('rule', 'india-rule-review', 'daily', None), jobs)
        with patch.object(heartbeat.subprocess, 'run') as process:
            process.return_value.stdout = '{"queued_rules": 1}'
            self.assertEqual(heartbeat.run_job('rule', None, {}, Path('/tmp/state')), {'queued_rules': 1})
            self.assertIn(str(ROOT / 'tools/recheck_rules.py'), process.call_args.args[0])
            self.assertTrue(process.call_args.kwargs['check'])

    def test_state_sources_are_primary_official_and_odisha_period_is_guarded(self):
        rules = yaml.safe_load(onboarding.STATE_RULES.read_text())
        for entry in rules:
            self.assertIsNone(source_error(entry), entry['rule'])
            self.assertNotEqual(entry.get('source_kind'), 'secondary', entry['rule'])

        expected = {'Odisha': False, 'Punjab': True, 'Uttar Pradesh': None,
                    'Delhi': 'local_body_evidence', 'Puducherry': 'local_body_evidence',
                    'Mizoram': True, 'Chhattisgarh': False, 'Jammu and Kashmir': None,
                    'Rajasthan': False}
        for state, decision in expected.items():
            with self.subTest(state=state):
                entries = [entry for entry in rules
                           if any(state in entry.get(key, []) for key in
                                  ('screening_states', 'non_levying_states', 'local_body_states',
                                   'unresolved_states'))]
                today = max(date.fromisoformat(str(entry['checked'])) for entry in entries)
                self.assertEqual(onboarding.professional_tax_gate(state, today=today), decision)
                for entry in entries:
                    if entry.get('effective_from'):
                        effective = date.fromisoformat(str(entry['effective_from']))
                        self.assertEqual(onboarding.professional_tax_gate(state, today, effective), decision)
                        self.assertIsNone(onboarding.professional_tax_gate(
                            state, today, effective - timedelta(days=1)))
        self.assertIsNone(onboarding.professional_tax_gate('Goa', today=date.min))

    def test_live_rule_audits_survive_renewal(self):
        path = ROOT / 'tests/onboarding/test_profession_tax_coverage.py'
        spec = importlib.util.spec_from_file_location('coverage_audit', path)
        coverage = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(coverage)
        rules = yaml.safe_load(onboarding.STATE_RULES.read_text())
        renewal = max(date.fromisoformat(str(entry['checked'])) for entry in rules) + timedelta(days=1)
        for entry in rules:
            entry['checked'] = renewal.isoformat()
            entry['next_check'] = (renewal + timedelta(days=45)).isoformat()

        with tempfile.TemporaryDirectory() as folder:
            registry = Path(folder) / 'state.yaml'
            registry.write_text(yaml.safe_dump(rules), encoding='utf-8')
            with patch.object(onboarding, 'STATE_RULES', registry), \
                    patch.object(coverage.onboarding, 'STATE_RULES', registry):
                self.test_state_sources_are_primary_official_and_odisha_period_is_guarded()
                audit = coverage.ProfessionTaxCoverageTests('test_unresolved_jurisdictions_match_open_holes')
                audit.test_unresolved_jurisdictions_match_open_holes()

    def test_corrupt_state_and_secondary_source_fail_closed(self):
        bad = dict(rule(), effective_from='bad-date')
        self.assertTrue(validate_rules(yaml.safe_dump([bad]), 'fixture', date(2026, 11, 22))[0])
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'rules/india').mkdir(parents=True)
            entry = dict(rule(), source_kind='secondary', secondary_reason='Synthetic lead only')
            (root / 'rules/india/state.yaml').write_text(yaml.safe_dump([entry]))
            state = root / 'state'
            fetch = unittest.mock.Mock()
            result = recheck.recheck(root, state, date(2026, 11, 24), fetch)
            fetch.assert_not_called()
            self.assertEqual(result['failed_rules'], [entry['rule']])
            report = state / 'rule-review.json'
            report.write_text('broken evidence')
            with self.assertRaises(ValueError):
                recheck.recheck(root, state, date(2026, 11, 24), fetch)
            self.assertEqual(report.read_text(), 'broken evidence')

    def test_network_limits_and_redirects(self):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = response
        response.status, response.headers = 200, {'Content-Type': 'text/html'}
        for body, success in ((b'official evidence', True), (b'', False), (b'x' * (recheck.MAX_BYTES + 1), False)):
            response.read.return_value = body
            with patch.object(recheck, 'build_opener') as opener:
                opener.return_value.open.return_value = response
                if success:
                    self.assertEqual(recheck.fetch_source('https://example.gov.in/act')['bytes'], len(body))
                else:
                    with self.assertRaises(ValueError):
                        recheck.fetch_source('https://example.gov.in/act')
        self.assertIsNone(recheck.NoRedirect().redirect_request(None))


if __name__ == '__main__':
    unittest.main()
