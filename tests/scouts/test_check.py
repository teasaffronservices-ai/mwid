from contextlib import closing, redirect_stdout
from io import StringIO
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("scout_check", ROOT / "scouts/check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class ScoutCheckTests(unittest.TestCase):
    def test_migrate_legacy_baseline_and_report_only_visible_change(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            registry = root / "sources.yaml"
            url = "https://www.rbi.org.in/"
            registry.write_text(json.dumps([{"id": "rbi", "kind": "page", "url": url}]))
            database = root / "baselines.sqlite3"
            with closing(sqlite3.connect(database)) as connection, connection:
                connection.execute(
                    "CREATE TABLE baselines (id TEXT, url TEXT, kind TEXT, digest TEXT NOT NULL,"
                    "PRIMARY KEY (id, url, kind))"
                )
                connection.execute("INSERT INTO baselines VALUES (?, ?, ?, ?)",
                                   ("rbi", url, "page", "old raw hash"))

            def run_page(body):
                output = StringIO()
                arguments = ["check.py", "--sources", str(registry), "--state-dir", directory]
                with patch.object(sys, "argv", arguments), redirect_stdout(output), \
                        patch.object(check, "read_observation", return_value=body):
                    self.assertEqual(check.main(), 0)
                return output.getvalue()

            self.assertEqual(run_page(b"<p>Notifications</p><script>serverTime=1</script>"), "")
            self.assertEqual(run_page(
                b"<p> Notifications </p><!-- updated --><script>serverTime=2</script>"
                b"<style>p{color:red}</style>"
            ), "")
            updated = b'<p>Notifications</p><a href="/new.pdf">New circular</a>'
            self.assertEqual(run_page(updated), "")
            self.assertEqual(run_page(b"<p>Notifications</p>"), "")
            self.assertEqual(run_page(updated), "")
            event = json.loads(run_page(updated))
            self.assertEqual(event["added"], ["Link: /new.pdf", "New circular"])
            self.assertEqual(event["removed"], [])
            self.assertNotEqual(event["previous_sha256"], event["sha256"])

    def test_reviewer_noise_replays_are_silent(self):
        import yaml

        sources = {row["id"]: row for row in yaml.safe_load(
            (ROOT / "scouts/sources.yaml").read_text()
        )}
        replays = {
            "scout-16": [
                b'<a href="/sign-in?visit_id=old&amp;lang=en">Sign in</a><p>729</p>',
                b'<a href="/sign-in?visit_id=new&amp;lang=en">Sign in</a><p>980</p>',
            ],
            "scout-20": [
                b'<p>More Links</p><p>123 KB</p><a href="/notice?Id=1">Circular</a>',
                b'<p>More Links :</p><p>123 kb</p><a href="/notice?Id=1">Circular</a>',
            ],
            "scout-22": [
                b'{"total_count":4,"items":[{"full_name":"a/x","updated_at":"old"},{"full_name":"b/y"}]}',
                b'{"total_count":5,"items":[{"full_name":"b/y"},{"full_name":"a/x","updated_at":"new"}]}',
            ],
        }
        for identifier, (first, second) in replays.items():
            with self.subTest(source=identifier), TemporaryDirectory() as directory:
                root = Path(directory)
                registry = root / "sources.yaml"
                registry.write_text(json.dumps([sources[identifier]]))
                args = ["check.py", "--sources", str(registry), "--state-dir", directory]
                output = StringIO()
                with patch.object(sys, "argv", args), redirect_stdout(output), \
                        patch.object(check, "read_observation", side_effect=[first, second, second]):
                    for sample in range(3):
                        self.assertEqual(check.main(), 0, sample)
                self.assertEqual(output.getvalue(), "")

    def test_feed_and_json_ignore_formatting(self):
        feed = {"kind": "feed"}
        left = b'<rss><channel><lastBuildDate>1</lastBuildDate><item><title> A </title></item></channel></rss>'
        right = b'<rss><channel><lastBuildDate>2</lastBuildDate><item><title>A</title></item></channel></rss>'
        self.assertEqual(check.normalise_observation(feed, left),
                         check.normalise_observation(feed, right))
        api = {"kind": "api"}
        self.assertEqual(check.normalise_observation(api, b'{"b":2,"a":1}'),
                         check.normalise_observation(api, b'{ "a": 1, "b": 2 }'))

    def test_fetch_identifies_the_scout_and_diff_reports_full_counts(self):
        with patch.object(check, "urlopen") as opener:
            response = opener.return_value.__enter__.return_value
            response.headers.get_content_charset.return_value = "utf-8"
            response.read.return_value = b"public fixture"
            check.read_observation({"kind": "page", "url": "https://www.rbi.org.in/"})
        request = opener.call_args.args[0]
        self.assertEqual(request.get_header("User-agent"), check.USER_AGENT)
        count = check.DIFF_RECORD_LIMIT + 1
        entry = "x" * (check.DIFF_RECORD_LENGTH + 1)
        diff = check.bounded_diff("", "\n".join([entry] * count))
        self.assertEqual(diff["added_count"], count)
        self.assertEqual(diff["added"], [entry[:-1]] * check.DIFF_RECORD_LIMIT)
