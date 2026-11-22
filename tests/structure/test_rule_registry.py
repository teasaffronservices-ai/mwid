"""Canonical rule routing and duplicate-name gate regression tests."""
from datetime import date
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from rule_validation import duplicate_rule_errors, validate_rules

CANONICAL = 'rules/india/consumer-labelling.yaml'
DESKS = ('strategy/pricing', 'brand-and-creative/copy', 'brand-and-creative/design',
         'content-and-social/planning', 'content-and-social/publishing',
         'marketing-and-growth/search-and-listings')


class RuleRegistryTests(unittest.TestCase):
    def test_source_authority_and_explicit_secondary_exception(self):
        base = {
            'rule': 'Test rule', 'applies_to': 'Test scope', 'value': 'Test value',
            'checked': '2026-11-22', 'next_check': '2026-11-22',
        }
        cases = [
            ('https://indiacode.nic.in/act', {}, True),
            ('https://www.rbi.org.in/notice', {}, True),
            ('https://rbi.org.in.example.com/notice', {}, False),
            ('https://example.com/notice', {}, False),
            ('https://[broken', {}, False),
            ('https://www.sebi.gov.in/legal/notice', {}, False),
            ('https://www.sebi.gov.in/legal/notice', {'source_authority': 'sebi'}, True),
            ('https://www.sebi.gov.in/sebi_data/attachdocs/filing.pdf',
             {'source_authority': 'sebi'}, False),
            ('https://example.com/filing', {'source_kind': 'secondary'}, False),
            ('https://example.com/filing',
             {'source_kind': 'secondary', 'secondary_reason': 'Screening lead only'}, True),
        ]
        for source, classification, allowed in cases:
            with self.subTest(source=source, classification=classification):
                rule = dict(base, source=source, **classification)
                errors, _ = validate_rules(yaml.safe_dump([rule]), 'test', today=date(2026, 11, 22))
                self.assertEqual(not errors, allowed, errors)

    def test_cross_file_duplicate_reports_both_locations(self):
        errors = duplicate_rule_errors([
            ('india/a.yaml', '- rule: Same rule\n'),
            ('india/nested/b.yaml', '- rule: Same rule\n')])
        self.assertEqual(len(errors), 1)
        self.assertIn('india/a.yaml: rule 1', errors[0])
        self.assertIn('india/nested/b.yaml: rule 1', errors[0])

    def test_cosmetic_changes_cannot_bypass_duplicate_check(self):
        for name in (' SAME  rule ', 'same\trule', 'Ｓａｍｅ rule'):
            with self.subTest(name=name):
                self.assertTrue(duplicate_rule_errors([
                    ('a', yaml.safe_dump([{'rule': 'Same rule'}])),
                    ('b', yaml.safe_dump([{'rule': name}]))]))

    def test_distinct_names_pass_and_invalid_yaml_is_left_to_schema_gate(self):
        self.assertFalse(duplicate_rule_errors([
            ('a', '- rule: distinct\n'), ('b', '- rule: another\n'),
            ('broken', '['), ('mapping', '{}'), ('scalar', '- scalar\n')]))
        self.assertTrue(duplicate_rule_errors([('a', '- rule: A\n- rule: a\n')]))

    def test_playbooks_and_saved_cases_read_same_existing_register(self):
        self.assertTrue((ROOT / CANONICAL).is_file())
        self.assertFalse((ROOT / 'rules/india/consumer-protection.yaml').exists())
        for desk in DESKS:
            with self.subTest(desk=desk):
                playbook = (ROOT / f'playbooks/{desk}.md').read_text()
                self.assertIn('../../' + CANONICAL, playbook)
                self.assertNotIn('consumer-protection.yaml', playbook)
                cases = yaml.safe_load((ROOT / f'tests/desks/{desk}.yaml').read_text())
                # Every consumer-labelling fixture must use the same active register.
                selected = [c for c in cases['cases'] if c.get('id', '').startswith('consumer-labelling-')]
                self.assertEqual(len(selected), 3)
                for case in selected:
                    self.assertIn(CANONICAL, case['required_playbook_evidence'])
        self.assertIn(CANONICAL, (ROOT / 'docs/CONSUMER_LABELLING.md').read_text())

    def test_real_validator_rejects_duplicate_in_isolated_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            clone = Path(directory) / 'repo'
            shutil.copytree(ROOT, clone, ignore=shutil.ignore_patterns(
                '.git', '__pycache__', 'node_modules', 'dist', 'snapshots', '.venv'))
            clean = subprocess.run([sys.executable, str(clone / 'tools/validate.py')],
                                   capture_output=True, text=True)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            target = clone / 'rules/india/duplicate-regression.yaml'
            target.write_text((clone / CANONICAL).read_text())
            result = subprocess.run([sys.executable, str(clone / 'tools/validate.py')],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('duplicate rule', result.stdout)
            self.assertIn(CANONICAL, result.stdout)
            self.assertIn('duplicate-regression.yaml', result.stdout)


if __name__ == '__main__':
    unittest.main()
