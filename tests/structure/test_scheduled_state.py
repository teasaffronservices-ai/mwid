"""Offline runner replacement tests, not a hosted Actions execution."""
from contextlib import closing, redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from urllib.error import HTTPError
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("MWID_LEDGER_DIR", tempfile.mkdtemp(prefix="mwid-test-ledger-"))
sys.path.insert(0, str(ROOT / "tools"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


heartbeat = load('scheduled_heartbeat', 'tools/heartbeat.py')
review_report = load('heartbeat_review', 'tools/heartbeat_review.py')
scouts = load('scheduled_scouts', 'scouts/check.py')


class ScheduledStateTests(unittest.TestCase):
    def test_rule_retrieval_and_validator_share_the_warning_boundary(self):
        from datetime import date
        from rule_validation import validate_rules

        rule = {
            'rule': 'State example', 'applies_to': 'Fixture', 'value': 'Fixture',
            'source': 'https://state.gov.in/rule', 'checked': '2026-11-22',
            'next_check': '2026-12-01',
        }
        for day, expected in ((23, False), (24, True)):
            today = date(2026, 11, day)
            jobs = list(heartbeat.due_rule_sources([rule], today))
            errors, warnings = validate_rules(yaml.safe_dump([rule]), 'fixture', today)
            self.assertFalse(errors)
            self.assertEqual(bool(warnings), expected)
            self.assertEqual(bool(jobs), expected)
        with patch.object(heartbeat, 'build_opener') as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'public rule fixture'
            result = heartbeat.run_job(jobs[0][0], jobs[0][3], {}, None)
            self.assertEqual(result['rules'], ['State example'])
            self.assertEqual(result['status'], 'retrieved for review')
            self.assertIn('sample_sha256', result)

    def test_replaced_runner_retains_drafts_due_work_and_scout_baseline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, archive, second = [root / part for part in ('runner1/state', 'cache', 'runner2/state')]
            sources = root / 'sources.yaml'
            sources.write_text(yaml.safe_dump([{'id': 'public', 'url': 'https://example.org', 'kind': 'page'}]))
            jobs = [('desk', 'synthetic draft', 'daily', None)]

            def run_heartbeat(state):
                with patch.object(sys, 'argv', ['heartbeat', '--state-dir', str(state)]), \
                     patch.object(heartbeat, 'read_yaml', return_value={}), \
                     patch.object(heartbeat, 'due_jobs', return_value=jobs), \
                     patch.object(heartbeat, 'run_job', return_value={'draft': 'Synthetic INR review draft'}) as worker, \
                     redirect_stdout(io.StringIO()):
                    self.assertEqual(heartbeat.main(), 0)
                    return worker.call_count

            def run_scout(state, body):
                output = io.StringIO()
                with patch.object(sys, 'argv', ['check', '--sources', str(sources), '--state-dir', str(state)]), \
                     patch.object(scouts, 'read_observation', return_value=body), redirect_stdout(output):
                    self.assertEqual(scouts.main(), 0)
                return output.getvalue()

            self.assertEqual(run_heartbeat(first), 1)
            self.assertEqual(run_scout(first, b'first public page'), '')
            # Model the workflow's whole-directory save and subsequent restore.
            shutil.copytree(first, archive)
            shutil.copytree(archive, second)
            self.assertEqual(run_heartbeat(second), 0)
            with closing(sqlite3.connect(second / 'heartbeat.sqlite3')) as database:
                rows = database.execute('SELECT result FROM runs').fetchall()
            self.assertEqual(len(rows), 1)
            self.assertEqual(json.loads(rows[0][0])['draft'], 'Synthetic INR review draft')
            self.assertEqual(run_scout(second, b'changed public page'), '')
            changed = json.loads(run_scout(second, b'changed public page'))
            self.assertNotEqual(changed['previous_sha256'], changed['sha256'])
            self.assertEqual(run_scout(second, b'changed public page'), '')

    def test_model_requests_use_provider_contracts(self):
        chat = {"choices": [{"message": {"content": "draft"}}]}
        cases = [
            ("openai-compatible", {"url": "https://example.org/completions"}, chat,
             "https://example.org/completions", "Authorization", "Bearer fixture-key"),
            ("ollama", {"base_url": "http://localhost:11435"}, chat,
             "http://localhost:11435/v1/chat/completions", "Authorization", None),
            ("anthropic", {}, {"content": [{"type": "text", "text": "draft"}]},
             "https://api.anthropic.com/v1/messages", "X-api-key", "fixture-key"),
            ("google", {}, {"candidates": [{"content": {"parts": [{"text": "draft"}]}}]},
             "https://generativelanguage.googleapis.com/v1beta/models/example:generateContent",
             "X-goog-api-key", "fixture-key"),
        ]
        for provider, extra, response, url, header, value in cases:
            with self.subTest(provider=provider), patch.dict(os.environ, {"TEST_KEY": "fixture-key"}), \
                    patch.object(heartbeat, "build_opener") as opener:
                opener.return_value.open.return_value.__enter__.return_value = io.StringIO(
                    json.dumps(response)
                )
                config = dict(extra, provider=provider, model="example", key_env="TEST_KEY")
                self.assertEqual(heartbeat.model_request(config, "fixture prompt"), "draft")
                request = opener.return_value.open.call_args.args[0]
                self.assertEqual(request.full_url, url)
                self.assertEqual(request.get_header(header), value)
                body = json.loads(request.data)
                self.assertIn("fixture prompt", json.dumps(body))
                if provider == "anthropic":
                    self.assertEqual(body["max_tokens"], 512)
                    self.assertEqual(request.get_header("Anthropic-version"), "2023-06-01")
                if provider == "google":
                    self.assertIn("systemInstruction", body)
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "missing credential in TEST_KEY"):
                heartbeat.model_request(
                    {"provider": "anthropic", "model": "example", "key_env": "TEST_KEY"}, "prompt"
                )

    def test_runtime_logs_http_status_without_provider_details(self):
        with tempfile.TemporaryDirectory() as directory:
            args = ["heartbeat", "--state-dir", directory]
            jobs = [("desk", "draft", "daily", None)]
            errors = io.StringIO()
            with patch.object(sys, "argv", args), patch.object(heartbeat, "read_yaml", return_value={}), \
                    patch.object(heartbeat, "due_jobs", return_value=jobs), \
                    patch.object(heartbeat, "run_job", side_effect=HTTPError(
                        "https://example.org", 401, "provider secret body", {}, None
                    )), redirect_stderr(errors):
                self.assertEqual(heartbeat.main(), 1)
            self.assertIn("HTTP 401", errors.getvalue())
            self.assertNotIn("provider secret", errors.getvalue())

    def test_untested_desk_model_refused_before_request_unless_overridden(self):
        item = ({"id": "finance.reporting", "model_tier": "cheap",
                 "playbook": "playbooks/finance/reporting.md"}, "review")
        tier = {"runtime": {"provider": "ollama", "model": "fixture"}}
        models = {"cheap": tier}
        with patch.object(heartbeat, "model_request", return_value="draft") as request:
            with self.assertRaisesRegex(ValueError, "untested desk model"):
                heartbeat.run_job("desk", item, models, None)
            request.assert_not_called()
            tier["allow_untested_model"] = True
            self.assertEqual(heartbeat.run_job("desk", item, models, None)["status"], "review required")
            request.assert_called_once()

    def test_scoped_facts_stay_local_and_generic_drafts_are_labelled(self):
        metadata = {"id": "finance.banking-and-credit", "model_tier": "cheap",
                    "playbook": "playbooks/finance/banking-and-credit.md"}
        models = {"cheap": {"allow_untested_model": True, "runtime": {"provider": "ollama", "model": "fixture"}}}
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True), \
                patch.object(heartbeat, "model_request", return_value="draft") as request:
            state = Path(directory)
            item = (metadata, "review")
            self.assertEqual(heartbeat.run_job("desk", item, models, state)["scope"], "generic")
            facts = state / "scoped.txt"
            facts.write_text("Synthetic founder context")
            models["heartbeat"] = {"facts_files": {metadata["id"]: str(facts)}}
            self.assertEqual(heartbeat.run_job("desk", item, models, state)["scope"], "scoped founder facts")
            self.assertIn("Synthetic founder context", request.call_args.args[1])
            with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
                with self.assertRaisesRegex(ValueError, "outside GitHub Actions"):
                    heartbeat.run_job("desk", item, models, state)

    def test_cloud_facts_need_desk_and_endpoint_approval(self):
        desk = "finance.banking-and-credit"
        item = ({"id": desk, "model_tier": "cheap",
                 "playbook": "playbooks/finance/banking-and-credit.md"}, "review")
        endpoint = "https://example.invalid/v1/chat/completions"
        selection = {"provider": "openai-compatible", "model": "fixture", "url": endpoint}
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True), \
                patch.object(heartbeat, "model_request", return_value="draft") as call:
            state = Path(directory)
            facts = state / "facts.txt"
            facts.write_text("Synthetic approved context")
            config = {"facts_files": {desk: str(facts)}}
            models = {"heartbeat": config, "cheap": {"allow_untested_model": True, "runtime": selection}}
            with self.assertRaisesRegex(ValueError, "founder approval"):
                heartbeat.run_job("desk", item, models, state)
            call.assert_not_called()
            config["facts_cloud_approved"] = {desk: endpoint}
            self.assertEqual(heartbeat.run_job("desk", item, models, state)["scope"], "scoped founder facts")
            self.assertIn("Synthetic approved context", call.call_args.args[1])
            with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
                with self.assertRaisesRegex(ValueError, "outside GitHub Actions"):
                    heartbeat.run_job("desk", item, models, state)
            selection["url"] = "https://other.invalid/v1/chat/completions"
            with self.assertRaisesRegex(ValueError, "founder approval"):
                heartbeat.run_job("desk", item, models, state)
            call.assert_called_once()

    def test_model_timeout_reports_the_effective_value(self):
        config = {"provider": "ollama", "model": "fixture"}
        with patch.object(heartbeat, "build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError("hidden transport detail")
            for overrides, expected in (({}, 300), ({"timeout_seconds": 42}, 42)):
                with self.assertRaisesRegex(heartbeat.ModelTimeoutError, f"model timed out after {expected} s"):
                    heartbeat.model_request(dict(config, **overrides), "synthetic prompt")
                self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], expected)

    def test_review_report_has_results_without_logging_payloads(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "review.json"
            jobs = [("desk", "draft", "daily", None), ("scout", "source", "daily", None),
                    ("scout", "unavailable", "daily", None)]
            results = [
                {"draft": "Synthetic private draft", "status": "review required"},
                {"changes": [{"added": ["Synthetic new circular"]}]},
                heartbeat.PublicSourceUnavailable(),
            ]
            output = io.StringIO()
            args = ["heartbeat", "--state-dir", directory, "--report", str(report)]
            with patch.object(sys, "argv", args), patch.object(heartbeat, "read_yaml", return_value={}), \
                    patch.object(heartbeat, "due_jobs", return_value=jobs), \
                    patch.object(heartbeat, "run_job", side_effect=results), \
                    redirect_stdout(output), redirect_stderr(io.StringIO()):
                self.assertEqual(heartbeat.main(), 0)
            data = json.loads(report.read_text())
            self.assertEqual([entry["result"] for entry in data["results"]], results[:2])
            self.assertEqual([entry["id"] for entry in data["failed_jobs"]], ["unavailable"])
            self.assertNotIn("Synthetic private draft", output.getvalue())
            self.assertNotIn("Synthetic new circular", output.getvalue())
            if os.name == "posix":
                self.assertEqual(report.stat().st_mode & 0o777, 0o600)

    def test_blocked_rule_source_is_in_report_and_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "review.json"
            args = ["heartbeat", "--state-dir", directory, "--report", str(report)]
            jobs = [("rule", "india-rule-review", "daily", None)]
            with patch.object(sys, "argv", args), patch.object(heartbeat, "read_yaml", return_value={}), \
                    patch.object(heartbeat, "due_jobs", return_value=jobs), \
                    patch.object(heartbeat.subprocess, "run") as process, redirect_stdout(io.StringIO()):
                process.return_value.stdout = json.dumps({
                    "queued_rules": 1, "failed_rules": ["Synthetic blocked rule"],
                    "legal_verification": False,
                })
                self.assertEqual(heartbeat.main(), 0)
                self.assertIn("--report-source-outages", process.call_args.args[0])
            data = json.loads(report.read_text())
            self.assertEqual(data["failed_jobs"], [])
            self.assertEqual(data["results"][0]["result"]["failed_rules"], ["Synthetic blocked rule"])
            message, has_review = review_report.review_message(data)
            self.assertTrue(has_review)
            self.assertIn("Rules: 1 queued, 1 source checks failed.", message)
            self.assertNotIn("Synthetic blocked rule", message)

    def test_review_notice_uses_counts_and_run_url_only(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "mwid-heartbeat-report.json"
            report.write_text(json.dumps({"results": [{"draft": "private"}], "failed_jobs": []}))
            env = {
                "RUNNER_TEMP": directory, "MWID_HEARTBEAT_NOTIFY_ROUTE": '{"channel":"fake"}',
                "GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "example/mwid",
                "GITHUB_RUN_ID": "123",
            }
            with patch.dict(review_report.os.environ, env, clear=True), \
                    patch.object(sys, "argv", ["heartbeat_review", "--notify"]), \
                    patch.object(review_report, "send_notification") as adapter:
                self.assertEqual(review_report.main(), 0)
                adapter.assert_not_called()
                with patch.dict(review_report.os.environ, {"MWID_HEARTBEAT_NOTIFY_APPROVED": "true",
                                                            "MWID_HEARTBEAT_NOTIFY_APPROVAL_ID": "fixture"}):
                    self.assertEqual(review_report.main(), 0)
                adapter.assert_called_once_with(
                    {"channel": "fake"}, "MWID heartbeat",
                    "MWID heartbeat: 1 review results, 0 new failures. "
                    "https://github.com/example/mwid/actions/runs/123", approval_id="fixture",
                )

    def test_workflow_restores_before_work_and_saves_partial_progress(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/heartbeat.yml').read_text())
        self.assertEqual(workflow['permissions'], {'contents': 'read'})
        self.assertFalse(workflow['concurrency']['cancel-in-progress'])
        job = workflow['jobs']['heartbeat']
        self.assertIn('MWID_HEARTBEAT_CACHE_APPROVED', job['if'])
        steps = job['steps']
        restore = next(i for i, s in enumerate(steps) if s.get('id') == 'state')
        work = next(i for i, s in enumerate(steps) if s.get('id') == 'heartbeat')
        save = next(i for i, s in enumerate(steps) if 'actions/cache/save@' in s.get('uses', ''))
        self.assertLess(restore, work)
        self.assertLess(work, save)
        self.assertTrue(steps[work]['env']['MWID_LEDGER_DIR'].endswith('/scouts/state/ledger'))
        review, upload, notify = steps[work + 1:save]
        self.assertIn("MWID_HEARTBEAT_NOTIFY_APPROVAL_ID", notify["env"])
        self.assertIn("MWID_HEARTBEAT_REPORT_APPROVED", review["if"])
        self.assertIn("steps.heartbeat.outcome == 'failure'", review["if"])
        self.assertIn("steps.review.outputs.has_review", upload["if"])
        self.assertIn("actions/upload-artifact@", upload["uses"])
        self.assertIn("mwid-heartbeat-report.json", steps[work]["run"])
        self.assertEqual(steps[restore]['with']['path'], 'scouts/state')
        self.assertEqual(steps[save]['with']['path'], 'scouts/state')
        key = steps[restore]['with']['key']
        self.assertIn('github.run_id', key)
        self.assertIn('github.run_attempt', key)
        self.assertTrue(key.startswith(steps[restore]['with']['restore-keys'].strip()))
        self.assertEqual(steps[save]['with']['key'], '${{ steps.state.outputs.cache-primary-key }}')
        self.assertIn("steps.heartbeat.outcome == 'failure'", steps[save]['if'])
        self.assertNotIn('continue-on-error', steps[work])
        gate = steps[restore + 1]
        self.assertIn('cache-matched-key', gate['if'])
        self.assertIn('workflow_dispatch', gate['run'])
        self.assertIn('exit 1', gate['run'])
        self.assertIn('MWID_HEARTBEAT_ALLOW_COLD_START', gate['env']['ALLOW_COLD_START'])


if __name__ == '__main__':
    unittest.main()
