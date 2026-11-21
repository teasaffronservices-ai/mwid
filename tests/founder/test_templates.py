"""Check public/private separation and onboarding contract coverage without packages."""
import json
from pathlib import Path
import re
import subprocess
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = ROOT / 'founder/templates'


class FounderTemplates(unittest.TestCase):
    def test_every_onboarding_field_has_a_blank_destination(self):
        block = (TEMPLATES / 'profile.md').read_text().split('```yaml\n')[1].split('```')[0]
        paths = set()
        section = None
        for line in block.splitlines():
            if re.fullmatch(r'[a-z_]+:', line):
                section = line[:-1]
            match = re.fullmatch(r'  ([a-z_]+): null', line)
            if match:
                paths.add(f'profile.{section}.{match[1]}')
        questions = json.loads((ROOT / 'onboarding/questions.yaml').read_text())['questions']
        expected = {field for q in questions for field in q['unlocks']}
        self.assertEqual(paths, {path for path in expected if path.startswith('profile.')})
        thresholds = yaml.safe_load((TEMPLATES / 'thresholds.yaml').read_text())
        for path in expected - paths:
            parts = path.split('.')
            self.assertEqual(parts[0], 'thresholds')
            destination = thresholds
            for field in parts[1:]:
                self.assertIn(field, destination, path)
                destination = destination[field]
        self.assertEqual(
            expected - paths,
            {'thresholds.money_limit_without_approval', 'thresholds.limits.deal_review',
             'thresholds.limits.spending_alert', 'thresholds.availability.windows'},
        )
        self.assertIsNone(thresholds['currency'])

    def test_profession_tax_selector_matches_sourced_screening_rules(self):
        questions = json.loads((ROOT / 'onboarding/questions.yaml').read_text())['questions']
        question = next(q for q in questions if q['id'] == 'professional_tax')
        rules = yaml.safe_load((ROOT / 'rules/india/state.yaml').read_text())
        states = {state for rule in rules for state in rule.get('screening_states', [])}
        self.assertEqual(set(question['when']['state']), states)

    def test_blank_templates_are_never_active_authority(self):
        for name in ('profile.md', 'taste.yaml', 'thresholds.yaml'):
            with self.subTest(name=name):
                text = (TEMPLATES / name).read_text()
                self.assertIn('status: draft', text)
                self.assertIn('confirmation: null', text)
                self.assertIn('provenance: []', text)
                self.assertIn('conflicts: []', text)
                self.assertIn('unresolved:', text)
        text = (TEMPLATES / 'thresholds.yaml').read_text()
        self.assertIn('money_limit_without_approval: 0', text)
        self.assertIn('default_mode: manual', text)
        self.assertIn('exact_yes_required: [send, pay, sign, publish, delete]', text)

    def test_private_targets_ignored_and_public_templates_visible(self):
        for name in ('profile.md', 'taste.yaml', 'thresholds.yaml', 'decisions.md'):
            with self.subTest(name=name):
                result = subprocess.run(['git', 'check-ignore', '--no-index', '-q', f'founder/{name}'], cwd=ROOT)
                self.assertEqual(result.returncode, 0)
                result = subprocess.run(['git', 'check-ignore', '--no-index', '-q', f'founder/templates/{name}'], cwd=ROOT)
                self.assertEqual(result.returncode, 1)
        tracked = subprocess.check_output(['git', 'ls-files', '--', 'founder/'], cwd=ROOT, text=True).splitlines()
        self.assertTrue(all(p == 'founder/README.md' or p.startswith('founder/templates/') for p in tracked))

    def test_taste_contract_matches_existing_business_fixtures(self):
        text = (TEMPLATES / 'taste.yaml').read_text()
        keys = set(re.findall(r'^([a-z_]+):', text, flags=re.M))
        fixtures = list((ROOT / 'tests/onboarding/taste').glob('*.taste.yaml'))
        self.assertEqual(len(fixtures), 3)
        for fixture in fixtures:
            with self.subTest(fixture=fixture.name):
                self.assertEqual(keys, set(json.loads(fixture.read_text())))


if __name__ == '__main__':
    unittest.main()
