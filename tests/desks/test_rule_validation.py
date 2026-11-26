"""Regression tests for provenance gaps hidden by neighbouring valid rules."""
import datetime
import sys
from pathlib import Path
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from rule_validation import validate_rules

TODAY = datetime.date(2026, 12, 31)  # no earlier than the newest checked date in rules/india, so live rules never read as future-dated
VALID = dict(rule='sample', applies_to='test', value='example',
             source='https://www.meity.gov.in/example',
             checked='2026-11-22', next_check='2026-12-01')


class RuleValidationTests(unittest.TestCase):
    def check(self, blocks):
        return validate_rules(yaml.safe_dump(blocks), 'fixture', TODAY)

    def test_missing_provenance_in_second_rule_fails(self):
        for field in VALID:
            block = dict(VALID, rule='second')
            del block[field]
            with self.subTest(field=field):
                errors, _ = self.check([VALID, block])
                self.assertTrue(any(f'missing {field}' in e for e in errors))

    def test_empty_provenance_and_invalid_dates_fail(self):
        for field in ('source', 'checked', 'next_check'):
            for value in ('', None, 'bad'):
                with self.subTest(field=field, value=value):
                    self.assertTrue(self.check([dict(VALID, **{field: value})])[0])
        self.assertTrue(self.check([dict(VALID, checked='2027-01-01')])[0])
        self.assertTrue(self.check([dict(VALID, next_check='2026-11-21')])[0])

    def test_official_host_boundary_and_https(self):
        for url in ('http://gov.in/example', 'https://gov.in.evil.test/a',
                    'https://example.com/a', 'https://evilgov.in/a'):
            self.assertTrue(self.check([dict(VALID, source=url)])[0])

    def test_yaml_dates_and_stale_warning(self):
        block = dict(VALID, checked=datetime.date(2026, 11, 1),
                     next_check=datetime.date(2026, 11, 21))
        errors, warnings = self.check([block])
        self.assertFalse(errors)
        self.assertEqual(len(warnings), 1)

    def test_malformed_and_non_rule_documents(self):
        for text in ('[', '{}', '[]', '- scalar'):
            self.assertTrue(validate_rules(text, 'fixture', TODAY)[0])
        self.assertTrue(self.check([VALID, VALID])[0])

    def test_repository_rules_and_reviewer_coverage(self):
        names = set()
        for path in (ROOT / 'rules/india').glob('*.yaml'):
            self.assertFalse(validate_rules(path.read_text(), str(path), TODAY)[0])
            for rule in yaml.safe_load(path.read_text()):
                self.assertNotIn(rule['rule'], names)
                names.add(rule['rule'])
        for name in ('Monthly GSTR-3B baseline', 'Composition turnover limits',
                     'E-way bill Rule 138 threshold', 'GSTR-3B daily late fee',
                     'GST delayed payment interest', 'TDS deposit baseline',
                     'TDS quarterly statements baseline', 'Resident contractor TDS',
                     'Resident professional TDS', 'ITR category baseline',
                     'Advance tax instalments', 'Karnataka profession tax routing',
                     'Chennai profession tax slabs', 'Tamil Nadu shops registration workflow',
                     'Karnataka shops registration baseline', 'Haryana no profession tax',
                     'DPDP consent and withdrawal', 'DPDP notice content',
                     'DPDP breach notification'):
            self.assertIn(name, names)


if __name__ == '__main__':
    unittest.main()
