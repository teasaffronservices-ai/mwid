"""Check public/private separation and onboarding contract coverage."""
import json
import importlib.util
from datetime import date
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import patch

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

    def test_every_template_field_has_a_question_or_explicit_derivation(self):
        class UniqueKeys(yaml.SafeLoader):
            pass

        def unique_mapping(loader, node):
            result = {}
            for key_node, value_node in node.value:
                key = loader.construct_object(key_node)
                if key in result:
                    raise ValueError(f'duplicate template key: {key}')
                result[key] = loader.construct_object(value_node)
            return result

        UniqueKeys.add_constructor(
            yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)

        def leaves(value, prefix):
            if isinstance(value, dict):
                for key, child in value.items():
                    yield from leaves(child, f'{prefix}.{key}')
            else:
                yield prefix

        paths = set()
        for name in ('profile', 'thresholds', 'taste'):
            suffix = '.md' if name == 'profile' else '.yaml'
            text = (TEMPLATES / (name + suffix)).read_text()
            if name == 'profile':
                text = text.split('```yaml\n')[1].split('```')[0]
            paths.update(leaves(yaml.load(text, Loader=UniqueKeys), name))
        contract = json.loads((TEMPLATES / 'field_sources.json').read_text())
        self.assertRegex(contract['checked'], r'^\d{4}-\d{2}-\d{2}$')
        self.assertEqual(paths, set(contract['fields']))
        questions = {q['id']: q for q in json.loads(
            (ROOT / 'onboarding/questions.yaml').read_text())['questions']}
        for path, source in contract['fields'].items():
            with self.subTest(field=path):
                self.assertIn(set(source), ({'question'}, {'derived'}))
                if 'question' in source:
                    self.assertIn(source['question'], questions)
                    self.assertTrue(any(
                        path == target or path.startswith(target + '.')
                        for target in questions[source['question']]['unlocks']))
                else:
                    self.assertTrue(source['derived'].startswith('Derived '))
                    self.assertGreater(len(source['derived'].split()), 8)
        with self.assertRaisesRegex(ValueError, 'duplicate template key'):
            yaml.load('currency: null\ncurrency: INR\n', Loader=UniqueKeys)

    def test_profession_tax_selector_matches_sourced_screening_rules(self):
        questions = json.loads((ROOT / 'onboarding/questions.yaml').read_text())['questions']
        question = next(q for q in questions if q['id'] == 'professional_tax')
        rules = yaml.safe_load((ROOT / 'rules/india/state.yaml').read_text())
        self.assertEqual(question['when']['state'], ['*'])
        spec = importlib.util.spec_from_file_location('founder_onboarding', ROOT / 'tools/onboarding.py')
        onboarding = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(onboarding)
        # Geography belongs to the dated rule registry, never a second test list.
        for rule in rules:
            for key, expected in (('screening_states', True), ('non_levying_states', False)):
                for state in rule.get(key, []):
                    with self.subTest(rule=rule['rule'], state=state):
                        self.assertTrue(rule['source'].startswith('https://'))
                        self.assertLessEqual(str(rule['checked']), str(rule['next_check']))
                        self.assertIs(onboarding.professional_tax_gate(
                            state, date.fromisoformat(str(rule['checked']))), expected)
        # A changed registry must change routing without a template or code edit.
        fixture = [{'rule': 'synthetic jurisdiction', 'screening_states': ['Demo State'],
                    'source': 'https://example.gov.in/synthetic',
                    'checked': '2026-11-22', 'next_check': '2026-12-01'}]
        with patch.object(Path, 'read_text', return_value=yaml.safe_dump(fixture)):
            self.assertIs(onboarding.professional_tax_gate('Demo State', date(2026, 11, 22)), True)
            self.assertIsNone(onboarding.professional_tax_gate('Unknown State', date(2026, 11, 22)))
        self.assertIn('rules/india/state.yaml', (TEMPLATES / 'README.md').read_text())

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
