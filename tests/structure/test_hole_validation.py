"""Exercise queue failures using isolated synthetic repositories."""
import json
import datetime
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from hole_validation import check_holes


class HoleValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'playbooks').mkdir()
        (self.root / 'rules').mkdir()
        (self.root / 'playbooks/example.md').write_text('Verification hole: example\n')
        (self.root / 'evidence.md').write_text('Synthetic retrieval failure and alternative result.')
        self.row = dict(id='example', status='open', files=['playbooks/example.md'],
                        gap='Unread authority', owner='tax.gst', checked='2026-11-21',
                        source='https://www.gst.gov.in/primary',
                        alternative='https://cbic.gov.in/alternative',
                        result='Alternative did not supply operative text',
                        evidence=['evidence.md'], close_when='Read operative text',
                        hold='Do not assert a rate')

    def write(self, rows=None):
        (self.root / 'HOLES.md').write_text('```json\n' + json.dumps(
            [self.row] if rows is None else rows) + '\n```\n')

    def test_open_count_is_not_a_failure(self):
        self.write()
        self.assertEqual(check_holes(self.root), (1, []))

    def test_ist_checked_date_at_utc_day_boundary(self):
        # The same instant is the next calendar day on the build board.
        instant = datetime.datetime(2026, 11, 21, 20, tzinfo=datetime.timezone.utc)

        class FixedDatetime(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)

        self.row['checked'] = '2026-11-22'
        self.write()
        with patch('hole_validation.datetime.datetime', FixedDatetime):
            self.assertEqual(check_holes(self.root), (1, []))
            self.row['checked'] = '2026-11-23'
            self.write()
            self.assertTrue(any('invalid checked' in error
                                for error in check_holes(self.root)[1]))

    def test_second_record_cannot_hide_missing_alternative(self):
        bad = dict(self.row, id='second')
        del bad['alternative']
        self.write([self.row, bad])
        count, errors = check_holes(self.root)
        self.assertEqual(count, 2)
        self.assertTrue(any('missing alternative' in x for x in errors))

    def test_resolved_requires_resolution_and_does_not_count(self):
        self.row['status'] = 'resolved'
        self.write()
        self.assertTrue(any('resolution evidence' in x for x in check_holes(self.root)[1]))
        self.row['resolution'] = 'Official text read; evidence.md records scope.'
        self.write()
        self.assertEqual(check_holes(self.root), (0, []))

    def test_missing_registry_and_bad_json_fail_closed(self):
        self.assertTrue(check_holes(self.root)[1])
        (self.root / 'HOLES.md').write_text('```json\n{broken\n```')
        self.assertTrue(check_holes(self.root)[1])

    def test_unknown_marker_and_original_failure_are_rejected(self):
        self.write()
        (self.root / 'playbooks/other.md').write_text('Source could not be fetched.\nVerification hole: absent')
        errors = check_holes(self.root)[1]
        self.assertTrue(any('unregistered verification hole absent' in x for x in errors))
        self.assertTrue(any('source failure missing' in x for x in errors))

    def test_duplicate_unofficial_dates_and_missing_evidence(self):
        self.row.update(source='https://gst.gov.in.attacker.example/', checked='2026-99-99',
                        evidence=['missing.md'])
        self.write([self.row, self.row])
        errors = check_holes(self.root)[1]
        for fragment in ('official HTTPS', 'invalid checked', 'missing or unsafe', 'duplicate id'):
            self.assertTrue(any(fragment in x for x in errors), fragment)

    def test_path_traversal_and_wrong_types(self):
        self.row.update(files=['../outside.md'], evidence='evidence.md')
        self.write()
        errors = check_holes(self.root)[1]
        self.assertTrue(any('unsafe path' in x for x in errors))
        self.assertTrue(any('nonempty path list' in x for x in errors))

    def test_malformed_url_and_nontext_fields_do_not_crash(self):
        self.row.update(source='https://[broken', owner=42)
        self.write()
        errors = check_holes(self.root)[1]
        self.assertTrue(any('malformed source URL' in x for x in errors))
        self.assertTrue(any('owner must be text' in x for x in errors))

    def test_repository_register_is_complete(self):
        root = Path(__file__).resolve().parents[2]
        count, errors = check_holes(root)
        self.assertEqual(errors, [])
        self.assertIsInstance(count, int)


if __name__ == '__main__':
    unittest.main()
