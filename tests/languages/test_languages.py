"""Check multilingual workflow wiring, coverage and UTF-8 preservation, not fluency."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('onboarding_languages', ROOT / 'tools/onboarding.py')
onboarding = importlib.util.module_from_spec(spec)
spec.loader.exec_module(onboarding)


class Languages(unittest.TestCase):
    def test_coverage_and_roundtrip(self):
        glossary = json.loads((ROOT / 'onboarding/glossary.json').read_text())
        cases = json.loads((ROOT / 'tests/languages/review_cases.json').read_text())
        self.assertEqual(set(glossary['languages']), {'hi', 'mr', 'ta', 'te', 'bn', 'gu', 'kn'})
        self.assertEqual(set(cases['languages']), set(glossary['languages']))
        self.assertEqual(len(cases['businesses']), 3)
        canonical_keys = set(glossary['languages']['hi']['terms'])
        self.assertGreaterEqual(len(canonical_keys), 20)
        self.assertTrue({
            'payment_received', 'refund', 'refund_under_review', 'return',
            'cancellation', 'cod', 'delivery', 'gst_invoice',
        } <= canonical_keys)
        for code, entry in glossary['languages'].items():
            with self.subTest(language=code):
                text = entry['customer_acknowledgement']
                self.assertEqual(text.encode('utf-8').decode('utf-8'), text)
                self.assertTrue(any(ord(char) > 127 for char in text))
                self.assertTrue(entry['terms']['approval_pending'])
                self.assertTrue(entry['terms']['unconfirmed'])
                self.assertEqual(set(entry['terms']), canonical_keys)
                self.assertTrue(all(isinstance(term, str) and term.strip()
                                    for term in entry['terms'].values()))
                self.assertIn(entry['fluent_review'], {'pending', 'reviewed'})
        self.assertIn('amounts and currency', glossary['preserve_exactly'])

    def test_language_answer_remains_freeform_and_deferable(self):
        before = [q['id'] for q in onboarding.QUESTIONS]
        index = before.index('language')
        answers = {q['id']: (q['choices'][0] if q['choices'] else 'known')
                   for q in onboarding.QUESTIONS[:index]}
        # The identity language question must be offered without a forced choice.
        q = onboarding.next_question({'answers': answers})
        self.assertEqual(q['id'], 'language')
        self.assertIsNone(q['choices'])
        for value in ['தமிழ்', 'Marathi in Roman script', 'Hindi briefs, Bengali customers']:
            result = onboarding.next_question({'answers': dict(answers, language=value)})
            self.assertNotEqual(result['id'], 'language')
        result = onboarding.next_question({'answers': answers, 'deferred': ['language']})
        self.assertNotEqual(result['id'], 'language')

    def test_draft_entry_points_link_workflow(self):
        paths = ['playbooks/founder-office/chief-of-staff.md'] + [
            f'playbooks/sales-and-customers/{desk}.md'
            for desk in ['pipeline', 'orders', 'support', 'retention']]
        for path in paths:
            self.assertIn('onboarding/languages.md', (ROOT / path).read_text())
        self.assertIn('status: playbook', (ROOT / 'org/agents/founder-office/chief-of-staff.md').read_text())


if __name__ == '__main__':
    unittest.main()
