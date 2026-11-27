from contextlib import redirect_stderr
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from surfaces import notify


class NotificationTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ))
        os.environ.pop("GITHUB_ACTIONS", None)
        self.enterContext(patch("governance.action_guard.sys.stdin.isatty", return_value=True))

    def test_scheduled_flag_without_ledger_approval_is_refused(self):
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}), patch.object(notify, "post") as deliver:
            with self.assertRaisesRegex(PermissionError, "scoped ledger approval"):
                notify.send_notification({"channel": "ntfy"}, "Title", "Body", recorded_yes=True)
        deliver.assert_not_called()

    def test_scheduled_ledger_approval_is_scoped_and_revocable(self):
        route = {"channel": "ntfy", "topic": "approved", "url": "https://example.com"}
        with TemporaryDirectory() as directory, patch.dict(os.environ, {
            "GITHUB_ACTIONS": "true", "MWID_LEDGER_DIR": directory,
        }), patch.object(notify, "post") as deliver:
            issued = datetime.now(timezone.utc)
            scope = json.dumps({
                "approval_id": "notice-trial", "issued": issued.isoformat(),
                "action": "send_notification", "target": notify.route_target(route),
                "expires": (issued + timedelta(minutes=10)).isoformat(),
            })
            details = {"category": "approvals", "approval_id": "notice-trial", "approval_status": "approved"}
            os.environ["MWID_HOSTED_ACTION_APPROVAL"] = scope
            with self.assertRaises(PermissionError):
                notify.send_notification(dict(route, topic="other"), "Title", "Body", approval_id="notice-trial")
            notify.send_notification(route, "Title", "Body", approval_id="notice-trial")
            deliver.assert_called_once()
            with self.assertRaisesRegex(PermissionError, "already used"):
                notify.send_notification(route, "Title", "Body", approval_id="notice-trial")
            rows = [json.loads(line) for line in next(Path(directory).glob("*.jsonl")).read_text().splitlines()]
            self.assertEqual(json.loads(rows[-1]["note"])["approval_id"], "notice-trial")
            details["approval_status"] = "cancelled"
            notify.ledger.add("founder", "notice-cancelled", scope, details=details, directory=Path(directory))
            with self.assertRaises(PermissionError):
                notify.send_notification(route, "Title", "Body", approval_id="notice-trial")
            self.assertEqual(deliver.call_count, 1)

    def test_direct_adapter_requires_approval_before_transport(self):
        with patch.object(notify, "post") as deliver:
            with self.assertRaises(PermissionError):
                notify.send_notification({"channel": "ntfy"}, "Title", "Body")
        deliver.assert_not_called()

    def test_http_routes_encode_payload_auth_and_reject_redirects(self):
        link = "https://example.com/review"
        base = {"token_env": "TOKEN", "url_env": "HOOK"}
        routes = {
            "ntfy": dict(base, url="https://example.com", topic="test"),
            "webhook": base, "slack": base, "discord": base,
            "whatsapp": dict(base, api_version="v24.0", phone_number_id="123", to="919000000000",
                             template_name="approval_notice", template_language="en_US",
                             template_body_fields=["title", "message", "approval_url"]),
            "telegram": dict(base, chat_id="42"),
            "sms": dict(base, account_sid="ACabc", to="+919000000000", **{"from": "TESTID"}),
        }
        env = {"TOKEN": "123:fixture", "HOOK": "https://example.com/hook"}
        for channel, route in routes.items():
            with self.subTest(channel=channel), patch.dict(os.environ, env, clear=True), \
                    patch.object(notify, "build_opener") as opener:
                client = opener.return_value
                client.open.return_value.__enter__.return_value.read.return_value = b'{"ok":true}'
                notify.send_notification(dict(route, channel=channel), "Title", "Body", link, recorded_yes=True)
                handler = opener.call_args.args[0]
                self.assertIsNone(handler.redirect_request(None))
                request = client.open.call_args.args[0]
                auth = request.get_header("Authorization")
                if channel == "sms":
                    payload = parse_qs(request.data.decode())
                    self.assertEqual(payload["From"], ["TESTID"])
                    self.assertIn(link, payload["Body"][0])
                    self.assertEqual(auth, "Basic QUNhYmM6MTIzOmZpeHR1cmU=")
                    continue
                payload = json.loads(request.data)
                self.assertIn(link, request.data.decode())
                if channel in ("ntfy", "whatsapp"):
                    self.assertEqual(auth, "Bearer 123:fixture")
                else:
                    self.assertIsNone(auth)
                if channel == "whatsapp":
                    self.assertEqual(payload["type"], "template")
                    self.assertEqual(payload["template"]["language"], {"code": "en_US"})
                    self.assertEqual(payload["template"]["components"][0]["parameters"][-1]["text"], link)
                if channel == "telegram":
                    self.assertTrue(payload["link_preview_options"]["is_disabled"])
                if channel == "slack":
                    self.assertFalse(payload["mrkdwn"])
                if channel == "discord":
                    self.assertEqual(payload["allowed_mentions"], {"parse": []})
                if channel == "webhook":
                    self.assertEqual(payload["approval_url"], link)
                if channel == "ntfy":
                    self.assertEqual(payload["click"], link)

    def test_smtp_requires_tls_and_encodes_message(self):
        route = {"channel": "smtp", "host": "example.com", "from": "sender@example.com",
                 "to": "owner@example.com", "username": "sender", "password_env": "PASSWORD"}
        for mode, transport in (("implicit", "SMTP_SSL"), ("starttls", "SMTP")):
            with self.subTest(mode=mode), patch.dict(os.environ, {"PASSWORD": "fixture"}), \
                    patch.object(notify.smtplib, transport) as smtp:
                server = smtp.return_value.__enter__.return_value
                server.send_message.return_value = {}
                notify.send_notification(dict(route, tls=mode), "Title", "Body", recorded_yes=True)
                server.login.assert_called_once_with("sender", "fixture")
                self.assertEqual(server.starttls.called, mode == "starttls")
                self.assertEqual(server.send_message.call_args.args[0].get_content().strip(), "Body")

    def test_configuration_error_names_field_without_exposing_value(self):
        with TemporaryDirectory() as directory:
            config = Path(directory) / "routes.yaml"
            config.write_text('route: {channel: webhook, url_env: HOOK}')
            arguments = ["notify.py", "--config", str(config), "--route", "route",
                         "--title", "Title", "--send"]
            output = StringIO()
            stdin = StringIO("Body")
            stdin.isatty = lambda: True
            with patch.object(sys, "argv", arguments), patch.object(sys, "stdin", stdin), \
                    patch.dict(os.environ, {"HOOK": "http://example.com/private-token"}), \
                    redirect_stderr(output), patch.object(notify, "build_opener") as opener:
                self.assertEqual(notify.main(), 1)
            self.assertIn("url_env", output.getvalue())
            self.assertNotIn("private-token", output.getvalue())
            opener.assert_not_called()
