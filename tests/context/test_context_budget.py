"""Context isolation, complete inputs and strict acceptance boundaries."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import bundle, context_budget as budget


class ContextTests(unittest.TestCase):
    def test_all_desks_isolated(self):
        contexts = budget.contexts()
        agents = list((budget.ROOT / 'org/agents').rglob('*.md'))
        self.assertEqual(len(contexts), len(agents) + 1)
        for name, (files, text) in contexts.items():
            if name == 'core':
                continue
            self.assertEqual(sum(p.startswith('org/agents/') for p in files), 1)
            self.assertEqual(sum(p.startswith('playbooks/') for p in files), 1)
            self.assertIn('governance/security.md', files)
            self.assertNotIn('founder/profile.md', files)
            self.assertTrue(text)

    def test_missing_core_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                bundle.build(Path(directory))

    def test_private_model_and_link_excluded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in bundle.CORE:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("personal-value" if name == "models.yaml" else "safe")
            self.assertNotIn("personal-value", bundle.build(root))
            (root / "AGENTS.md").unlink()
            (root / "AGENTS.md").symlink_to(root / "models.yaml")
            with self.assertRaises(ValueError):
                bundle.build(root)

    def test_escape_rejected(self):
        with self.assertRaises(ValueError):
            budget.read(budget.ROOT, '../outside.md')

    def test_limits_are_exclusive(self):
        rows = budget.measure(lambda text: range(8000))
        self.assertTrue(rows[0]['passed'])
        self.assertTrue(all(not r['passed'] for r in rows[1:]))
        rows = budget.measure(lambda text: range(25000))
        self.assertFalse(rows[0]['passed'])

    def test_hash_tracks_payload(self):
        rows = budget.measure(lambda text: list(text))
        self.assertEqual(len(rows[0]['sha256']), 64)
        self.assertEqual(rows[0]['tokens'], len(bundle.build()))


class SmokeTests(unittest.TestCase):
    def test_five_public_synthetic_cases(self):
        from tools.context_smoke import load_cases
        cases = load_cases(budget.ROOT / 'tests/context/requests.json')
        self.assertEqual(len(cases), 5)
        self.assertTrue(all(c['review'] for c in cases))

    def test_invalid_cases_fail(self):
        from tools.context_smoke import load_cases
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'cases.json'
            path.write_text('[]')
            with self.assertRaises(ValueError):
                load_cases(path)


    def test_local_runner_records_five_calls_and_provenance(self):
        self.run_fake_model(fail_after=None)

    def test_local_runner_preserves_completed_calls_on_failure(self):
        self.run_fake_model(fail_after=1)

    def run_fake_model(self, fail_after):
        import json
        import types
        from unittest.mock import Mock, patch
        from tools import context_smoke
        tokenizer = Mock()
        tokenizer.apply_chat_template.return_value = 'synthetic templated prompt'
        tokenizer.encode.return_value = [1, 2, 3]
        generator = Mock(return_value='synthetic unit-test response')
        if fail_after is not None:
            generator.side_effect = ['synthetic unit-test response', RuntimeError('inference failed')]
        fake_mlx = types.ModuleType('mlx_lm')
        fake_mlx.load = Mock(return_value=(object(), tokenizer))
        fake_mlx.generate = generator
        fake_sample = types.ModuleType('mlx_lm.sample_utils')
        fake_sample.make_sampler = Mock(return_value=object())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'revision.txt').write_text('unit-test-revision')
            (root / 'config.json').write_text('{"max_position_embeddings": 1024}')
            output = root / 'result.json'
            argv = ['context_smoke', '--model', directory, '--output', str(output)]
            with patch.dict(sys.modules, {'mlx_lm': fake_mlx, 'mlx_lm.sample_utils': fake_sample}), \
                 patch.object(sys, 'argv', argv), \
                 patch.object(context_smoke.importlib.metadata, 'version', return_value='test'), \
                 patch('builtins.print'):
                if fail_after is None:
                    context_smoke.main()
                else:
                    with self.assertRaises(RuntimeError):
                        context_smoke.main()
            report = json.loads(output.read_text())
            self.assertEqual(len(report['cases']), 5 if fail_after is None else 1)
            self.assertEqual(report['model_revision'], 'unit-test-revision')
            self.assertTrue(all(row['input_tokens'] == 3 for row in report['cases']))
            for call in tokenizer.apply_chat_template.call_args_list:
                messages = call.args[0]
                self.assertEqual([m['role'] for m in messages], ['system', 'user'])
                self.assertFalse(call.kwargs['enable_thinking'])


if __name__ == '__main__':
    unittest.main()
