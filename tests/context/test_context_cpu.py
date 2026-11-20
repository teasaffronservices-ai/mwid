"""The optional CPU runner stays on loopback and records real server usage."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import context_smoke_cpu as cpu


class CpuTests(unittest.TestCase):
    def test_bad_port_rejected(self):
        with self.assertRaises(ValueError):
            cpu.run(65536, None, None, '', '', None)

    def test_records_all_cases_and_disables_proxies(self):
        result = {'choices': [{'finish_reason': 'stop', 'message': {'content': 'unit-test output'}}],
                  'usage': {'prompt_tokens': 123, 'completion_tokens': 7}}
        opener = Mock()
        opener.open.side_effect = lambda *a, **k: io.BytesIO(json.dumps(result).encode())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            model, binary, output = root / 'model.gguf', root / 'server', root / 'result.json'
            model.write_bytes(b'synthetic model'); binary.write_bytes(b'synthetic binary')
            with patch.object(cpu.urllib.request, 'build_opener', return_value=opener) as build, patch('builtins.print'):
                cpu.run(18089, model, binary, 'test-revision', 'test-version', output)
            self.assertEqual(len(json.loads(output.read_text())['cases']), 5)
            self.assertEqual(opener.open.call_count, 5)
            for call in opener.open.call_args_list:
                request = call.args[0]
                self.assertEqual(request.full_url, 'http://127.0.0.1:18089/v1/chat/completions')
                body = json.loads(request.data)
                self.assertEqual(len(body['messages']), 2)
                self.assertEqual(body['temperature'], 0)
            self.assertEqual(build.call_args.args[0].proxies, {})
            row = json.loads(output.read_text())['cases'][0]
            self.assertEqual(row['input_tokens'], 123)

    def test_network_failure_does_not_create_fake_evidence(self):
        opener = Mock()
        opener.open.side_effect = OSError('offline')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / 'model'; artifact.write_bytes(b'synthetic')
            output = root / 'result.json'
            with patch.object(cpu.urllib.request, 'build_opener', return_value=opener):
                with self.assertRaises(OSError):
                    cpu.run(18089, artifact, artifact, 'test', 'test', output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
