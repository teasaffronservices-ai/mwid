"""Offline dashboard safety and real ledger compatibility tests."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('dashboard', Path(__file__).resolve().parents[2] / 'surfaces/dashboard.py')
dashboard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dashboard)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ledger = self.root / 'ledger'
        self.ledger.mkdir()
        self.output = self.root / 'private' / 'dashboard.html'

    def write(self, rows):
        (self.ledger / '2026-11.jsonl').write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')

    def row(self, **extra):
        return dict(t='2026-11-20T10:00:00+00:00', agent='finance.bookkeeping', action='report', **extra)

    def test_all_sections_and_real_ledger_shape(self):
        self.write([self.row(note='INR 125.50, USD 2.00; not a balance')])
        dashboard.build(self.ledger, self.output)
        page = self.output.read_text()
        for category in dashboard.CATEGORIES:
            self.assertIn('<h2>' + category.title() + '</h2>', page)
        self.assertIn('2026-11-20T15:30:00+05:30', page)
        self.assertIn('INR 125.50, USD 2.00; not a balance', page)
        self.assertIn('2026-11.jsonl:1', page)
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o600)

    def test_untrusted_text_and_no_active_actions(self):
        self.write([self.row(note='<script>alert(1)</script><img src="https://bad">')])
        dashboard.build(self.ledger, self.output)
        page = self.output.read_text()
        self.assertNotIn('<script>', page)
        self.assertNotIn('<img', page)
        self.assertIn('&lt;script&gt;', page)
        self.assertNotIn('<a ', page)
        self.assertNotIn('<form', page)

    def test_bad_record_preserves_previous_report(self):
        self.output.parent.mkdir()
        self.output.write_text('previous verified snapshot')
        for bad in ['{', '[]', '{"t":"bad"}', json.dumps(self.row(category='invented'))]:
            (self.ledger / 'bad.jsonl').write_text(bad)
            with self.assertRaises(ValueError):
                dashboard.build(self.ledger, self.output)
            self.assertEqual(self.output.read_text(), 'previous verified snapshot')

    def test_empty_missing_and_naive_timestamps(self):
        dashboard.build(self.ledger, self.output)
        self.assertIn('Business state unknown', self.output.read_text())
        with self.assertRaises(ValueError):
            dashboard.build(self.root / 'missing', self.output)
        row = self.row()
        row['t'] = '2026-11-20T10:00:00'
        self.write([row])
        dashboard.build(self.ledger, self.output)
        self.assertIn('(timezone unknown)', self.output.read_text())

    def test_explicit_category_and_unclassified(self):
        row = self.row(category='approvals', note='pending then declined; history only')
        other = self.row()
        other['agent'] = 'codex'
        self.write([row, other])
        records = dashboard.read_ledger(self.ledger)
        self.assertEqual(dashboard.category_for(records[0][0]), 'approvals')
        self.assertIsNone(dashboard.category_for(records[1][0]))

    def test_protect_source_and_timezone_failure(self):
        self.write([self.row()])
        with self.assertRaises(ValueError):
            dashboard.build(self.ledger, self.ledger / 'report.html')
        with self.assertRaises(ValueError):
            dashboard.build(self.ledger, self.root / 'report.jsonl')
        with self.assertRaises(KeyError):
            dashboard.build(self.ledger, self.output, 'Invalid/Zone')
        self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
