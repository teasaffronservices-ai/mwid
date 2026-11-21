"""Offline dependency contracts; network artifact checks are recorded separately."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

import yaml

ROOT = Path(__file__).resolve().parents[2]


class HeartbeatDependencyTests(unittest.TestCase):
    def test_every_action_is_an_evidenced_commit_and_install_enforces_hashes(self):
        evidence = json.loads((ROOT / 'docs/evidence/heartbeat-pins-2026-11-22.json').read_text())
        approved = {r['sha'] for r in evidence['actions'] if r['commit_verified']}
        workflow = yaml.safe_load((ROOT / '.github/workflows/heartbeat.yml').read_text())
        steps = workflow['jobs']['heartbeat']['steps']
        for step in steps:
            if 'uses' in step:
                self.assertRegex(step['uses'], r'^actions/[a-z/-]+@[0-9a-f]{40}$')
                self.assertIn(step['uses'].split('@')[1], approved)
        install = next(s['run'] for s in steps if s.get('name') == 'Install runtime dependencies')
        self.assertEqual(install, 'python -m pip install --require-hashes --only-binary=:all: -r requirements/heartbeat/requirements.txt')
        lock = (ROOT / 'requirements/heartbeat/requirements.txt').read_text()
        self.assertIn('PyYAML==' + evidence['package']['version'], lock)
        self.assertEqual(set(re.findall(r'--hash=sha256:([a-f0-9]{64})', lock)),
                         {f['sha256'] for f in evidence['package']['wheels']})
        self.assertTrue(any('manylinux' in f['filename'] and 'x86_64' in f['filename']
                            for f in evidence['package']['wheels']))

    def test_dependabot_covers_workflows_and_runtime_lock(self):
        config = yaml.safe_load((ROOT / '.github/dependabot.yml').read_text())
        self.assertEqual(config['version'], 2)
        self.assertEqual({(x['package-ecosystem'], x['directory']) for x in config['updates']},
                         {('github-actions', '/'), ('pip', '/requirements/heartbeat')})
        self.assertTrue(all(x['schedule']['interval'] == 'weekly' for x in config['updates']))

    def test_pip_accepts_matching_artifact_and_rejects_wrong_hash_offline(self):
        # A tiny wheel is data for pip download only. No package code is executed.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wheel = root / 'mwid_hash_fixture-1.0-py3-none-any.whl'
            with zipfile.ZipFile(wheel, 'w') as archive:
                archive.writestr('mwid_hash_fixture-1.0.dist-info/METADATA',
                                 'Metadata-Version: 2.1\nName: mwid-hash-fixture\nVersion: 1.0\n')
                archive.writestr('mwid_hash_fixture-1.0.dist-info/WHEEL',
                                 'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n')
                archive.writestr('mwid_hash_fixture-1.0.dist-info/RECORD', '')
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            for label, expected in [('valid', digest), ('invalid', '0' * 64)]:
                lock = root / (label + '.txt')
                lock.write_text('mwid-hash-fixture==1.0 --hash=sha256:' + expected + '\n')
                result = subprocess.run([
                    sys.executable, '-m', 'pip', '--isolated', 'download', '--no-index',
                    '--no-cache-dir', '--find-links', str(root), '--require-hashes',
                    '--only-binary=:all:', '-r', str(lock), '--dest', str(root / label)
                ], capture_output=True, text=True)
                if label == 'valid':
                    self.assertEqual(result.returncode, 0, result.stderr)
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('DO NOT MATCH THE HASHES', result.stderr)


if __name__ == '__main__':
    unittest.main()
