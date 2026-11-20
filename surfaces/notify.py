"""Send one approved notification through an explicitly configured route."""

import argparse
from base64 import b64encode
from email.message import EmailMessage
import json
import os
from pathlib import Path
import re
import smtplib
import ssl
import sys
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import yaml


TIMEOUT = 15


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, *args):
        return None


def required(settings, name):
    value = settings.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing {name}")
    return value


def secret(settings, name):
    value = os.environ.get(required(settings, name))
    if not value:
        raise ValueError(f"environment variable for {name} is unset")
    return value


def https_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None:
        raise ValueError("expected an HTTPS URL without embedded user info")
    return value


def post(url, payload, headers=None, *, form=False):
    encoding = "application/x-www-form-urlencoded" if form else "application/json"
    body = urlencode(payload) if form else json.dumps(payload)
    request = Request(https_url(url), body.encode(), {"Content-Type": encoding, **(headers or {})})
    with build_opener(NoRedirect()).open(request, timeout=TIMEOUT) as response:
        return response.read(65536)


def send_smtp(settings, title, body):
    message = EmailMessage()
    sender = required(settings, "from")
    recipient = required(settings, "to")
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = title
    message.set_content(body)
    host = required(settings, "host")
    context = ssl.create_default_context()
    implicit_tls = settings.get("tls", "implicit") == "implicit"
    if settings.get("tls", "implicit") not in ("implicit", "starttls"):
        raise ValueError("tls must be implicit or starttls")
    if implicit_tls:
        connection = smtplib.SMTP_SSL(host, settings.get("port", 465), timeout=TIMEOUT, context=context)
    else:
        connection = smtplib.SMTP(host, settings.get("port", 587), timeout=TIMEOUT)
    with connection as server:
        if not implicit_tls:
            server.starttls(context=context)
        if "username" in settings:
            server.login(required(settings, "username"), secret(settings, "password_env"))
        refused = server.send_message(message)
        if refused:
            raise OSError("SMTP refused a recipient")


def send_notification(route, title, message, approval_url=None):
    """Deliver a caller-authorised message once. The approval URL is navigation."""
    channel = required(route, "channel")
    if approval_url:
        https_url(approval_url)
    body = message if not approval_url else f"{message}\n\nReview approval: {approval_url}"
    text = f"{title}\n{body}"
    if channel == "smtp":
        send_smtp(route, title, body)
    elif channel == "ntfy":
        payload = {"topic": required(route, "topic"), "title": title, "message": body}
        if approval_url:
            payload["click"] = approval_url
        headers = {}
        if "token_env" in route:
            headers["Authorization"] = f"Bearer {secret(route, 'token_env')}"
        post(required(route, "url"), payload, headers)
    elif channel == "webhook":
        post(secret(route, "url_env"), {
            "title": title, "message": message, "approval_url": approval_url,
        })
    elif channel == "slack":
        post(secret(route, "url_env"), {
            "text": text, "mrkdwn": False, "unfurl_links": False, "unfurl_media": False,
        })
    elif channel == "discord":
        post(secret(route, "url_env"), {"content": text, "allowed_mentions": {"parse": []}})
    elif channel == "whatsapp":
        version = required(route, "api_version")
        phone_id = required(route, "phone_number_id")
        if not re.fullmatch(r"v[0-9]+\.[0-9]+", version) or not phone_id.isascii() or not phone_id.isdigit():
            raise ValueError("invalid WhatsApp API version or phone number ID")
        post(f"https://graph.facebook.com/{version}/{phone_id}/messages", {
            "messaging_product": "whatsapp", "to": required(route, "to"),
            "type": "text", "text": {"body": text, "preview_url": False},
        }, {"Authorization": f"Bearer {secret(route, 'token_env')}"})
    elif channel == "telegram":
        token = secret(route, "token_env")
        if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
            raise ValueError("invalid Telegram token format")
        response = post(f"https://api.telegram.org/bot{token}/sendMessage", {
            "chat_id": required(route, "chat_id"), "text": text,
            "link_preview_options": {"is_disabled": True},
        })
        if json.loads(response).get("ok") is not True:
            raise OSError("Telegram did not accept the message")
    elif channel == "sms":
        sid = required(route, "account_sid")
        if not re.fullmatch(r"AC[0-9A-Fa-f]+", sid):
            raise ValueError("invalid Twilio account SID")
        token = secret(route, "token_env")
        auth = b64encode(f"{sid}:{token}".encode()).decode()
        post(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json", {
            "From": required(route, "from"), "To": required(route, "to"), "Body": text,
        }, {"Authorization": f"Basic {auth}"}, form=True)
    else:
        raise ValueError("unknown notification channel")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--route", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--approval-url", help="HTTPS link to a review page")
    parser.add_argument("--send", action="store_true", help="send the approved message from stdin")
    args = parser.parse_args()
    if not args.send:
        parser.error("--send is required to deliver")
    try:
        config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
        route = config[args.route]
        if not isinstance(route, dict):
            raise ValueError("route must be a mapping")
        message = sys.stdin.read()
        if not args.title.strip() or not message.strip():
            raise ValueError("title and message are required")
        send_notification(route, args.title, message.strip(), args.approval_url)
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, smtplib.SMTPException):
        print("Notification failed. Check route configuration and provider status before retrying.", file=sys.stderr)
        return 1
    print("Notification accepted by the configured transport.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
