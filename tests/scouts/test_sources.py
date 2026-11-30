"""Offline registry coverage and safe activation checks. No live account access."""
import datetime
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('scout_check', ROOT / 'scouts/check.py')
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


class SourceRegistryTests(unittest.TestCase):
    def setUp(self):
        self.entries = yaml.safe_load((ROOT / 'scouts/sources.yaml').read_text())
        self.scouts = yaml.safe_load((ROOT / 'scouts/scouts.yaml').read_text())

    def test_every_scout_has_exactly_one_matching_entry(self):
        self.assertEqual(len(self.entries), len(self.scouts))
        self.assertEqual(len({e['id'] for e in self.entries}), len(self.entries))
        self.assertCountEqual([e['scout'] for e in self.entries], [s['name'] for s in self.scouts])
        by_name = {s['name']: s for s in self.scouts}
        for entry in self.entries:
            self.assertEqual(entry['desk'], by_name[entry['scout']]['desk'])
            self.assertEqual(entry['cadence'], by_name[entry['scout']]['cadence'])

    def test_default_set_is_checker_compatible_and_public(self):
        loaded = CHECK.load_sources(ROOT / 'scouts/sources.yaml', [])
        self.assertTrue(loaded)
        self.assertEqual(len(loaded), sum(e['enabled'] for e in self.entries))
        for entry in self.entries:
            self.assertIsInstance(entry['enabled'], bool)
            if entry['enabled']:
                self.assertIn(entry['access'], ('public', 'api'))
                self.assertEqual(entry['verification']['result'], 'fetched')
                self.assertEqual(entry['verification']['status'], 200)

    def test_inventory_distinguishes_polling_from_manual_checklist(self):
        output = subprocess.check_output(
            [sys.executable, str(ROOT / "scouts/check.py"), "--inventory"], text=True,
        )
        rows = {row["source"]: row for row in map(json.loads, output.splitlines())}
        self.assertEqual(set(rows), {entry["id"] for entry in self.entries})
        for entry in self.entries:
            expected = "configured polling" if entry["enabled"] else "manual checklist"
            self.assertEqual(rows[entry["id"]]["coverage"], expected)
            self.assertEqual(rows[entry["id"]]["registry_checked"], str(entry["checked"]))
            self.assertEqual(rows[entry["id"]]["registry_result"], entry["verification"]["result"])

    def test_references_have_honest_fetch_evidence(self):
        for entry in self.entries:
            datetime.date.fromisoformat(str(entry['checked']))
            self.assertTrue(entry['setup'])
            self.assertTrue(entry['limitation'])
            for reference in [entry] + entry.get('supporting_sources', []):
                parsed = urlsplit(reference['url'])
                self.assertEqual(parsed.scheme, 'https')
                self.assertTrue(parsed.hostname)
                self.assertIsNone(parsed.username)
                evidence = reference['verification']
                self.assertIn(evidence['result'], ('fetched', 'blocked'))
                if evidence['result'] == 'fetched':
                    self.assertGreater(evidence['bytes'], 0)
                    self.assertRegex(evidence['sha256'], r'^[a-f0-9]{64}$')
                else:
                    self.assertTrue(evidence['error'])
                    if reference is entry:
                        self.assertFalse(entry['enabled'])


if __name__ == '__main__':
    unittest.main()
