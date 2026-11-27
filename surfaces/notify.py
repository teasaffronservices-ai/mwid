"""Send one approved notification through an explicitly configured route."""

import argparse
from base64 import b64encode
from email.message import EmailMessage
import hashlib
import json
import os
from pathlib import Path
import re
import smtplib
import ssl
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import yaml

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governance.action_guard import require_action
from governance import ledger


TIMEOUT = 15


class RouteError(ValueError):
    """A configuration error whose message contains field names only."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, *args):
        return None


def required(settings, name):
    value = settings.get(name)
    if not isinstance(value, str) or not value.strip():
        raise RouteError(f"missing {name}")
    return value


def secret(settings, name):
    value = os.environ.get(required(settings, name))
    if not value:
        raise RouteError(f"environment variable for {name} is unset")
    return value


def https_url(value, field="url"):
    try:
        parsed = urlsplit(value)
        if parsed.scheme == "https" and parsed.hostname and parsed.username is None:
            return value
    except ValueError:
        pass
    raise RouteError(f"{field} must be an HTTPS URL without embedded user info")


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
        raise RouteError("tls must be implicit or starttls")
    port = settings.get("port", 465 if implicit_tls else 587)
    if type(port) is not int or not 1 <= port <= 65535:
        raise RouteError("port must be a valid integer TCP port")
    if implicit_tls:
        connection = smtplib.SMTP_SSL(host, port, timeout=TIMEOUT, context=context)
    else:
        connection = smtplib.SMTP(host, port, timeout=TIMEOUT)
    with connection as server:
        if not implicit_tls:
            server.starttls(context=context)
        if "username" in settings:
            server.login(required(settings, "username"), secret(settings, "password_env"))
        refused = server.send_message(message)
        if refused:
            raise OSError("SMTP refused a recipient")


def whatsapp_template(route, title, message, approval_url):
    name = required(route, "template_name")
    language = required(route, "template_language")
    if not re.fullmatch(r"[a-z0-9_]+", name):
        raise RouteError("invalid WhatsApp template_name")
    if not re.fullmatch(r"[a-z]{2,3}(?:_[A-Z]{2})?", language):
        raise RouteError("invalid WhatsApp template_language")
    fields = route.get("template_body_fields", [])
    values = {"title": title, "message": message, "approval_url": approval_url}
    if not isinstance(fields, list) or any(
        not isinstance(field, str) or field not in values for field in fields
    ):
        raise RouteError("template_body_fields must list title, message or approval_url bindings")
    if approval_url and "approval_url" not in fields:
        raise RouteError("approval_url requires a template_body_fields binding")
    template = {"name": name, "language": {"code": language}}
    if fields:
        if any(not values[field] for field in fields):
            raise RouteError("template_body_fields references a missing input")
        template["components"] = [{
            "type": "body",
            "parameters": [{"type": "text", "text": values[field]} for field in fields],
        }]
    return template


def route_target(route):
    """Fingerprint the route and resolved webhook destination without storing the URL."""
    destination = os.environ.get(route["url_env"]) if route.get("url_env") else None
    canonical = json.dumps([route, destination], sort_keys=True).encode()
    return "route:" + hashlib.sha256(canonical).hexdigest()


def send_notification(route, title, message, approval_url=None, *, recorded_yes=False, approval_id=None):
    """Deliver a caller-authorised message once. The approval URL is navigation."""
    directory = Path(os.environ.get("MWID_LEDGER_DIR", ledger.L))
    target = route_target(route)
    require_action("send_notification", recorded_yes=recorded_yes,
                   approval_id=approval_id, target=target, directory=directory)
    if approval_id:
        ledger.add("notify", "delivery-authorized", json.dumps({
            "approval_id": approval_id, "target": target,
        }), directory=directory)
    channel = required(route, "channel")
    if approval_url:
        https_url(approval_url, "approval_url")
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
        post(https_url(secret(route, "url_env"), "url_env"), {
            "title": title, "message": message, "approval_url": approval_url,
        })
    elif channel == "slack":
        post(https_url(secret(route, "url_env"), "url_env"), {
            "text": text, "mrkdwn": False, "unfurl_links": False, "unfurl_media": False,
        })
    elif channel == "discord":
        post(https_url(secret(route, "url_env"), "url_env"), {"content": text, "allowed_mentions": {"parse": []}})
    elif channel == "whatsapp":
        version = required(route, "api_version")
        phone_id = required(route, "phone_number_id")
        if not re.fullmatch(r"v[0-9]+\.[0-9]+", version):
            raise RouteError("invalid WhatsApp api_version")
        if not re.fullmatch(r"[0-9]+", phone_id):
            raise RouteError("invalid WhatsApp phone_number_id")
        payload = {"messaging_product": "whatsapp", "to": required(route, "to")}
        if any(key in route for key in ("template_name", "template_language", "template_body_fields")):
            payload.update(type="template", template=whatsapp_template(route, title, message, approval_url))
        else:
            payload.update(type="text", text={"body": text, "preview_url": False})
        post(f"https://graph.facebook.com/{version}/{phone_id}/messages", payload,
             {"Authorization": f"Bearer {secret(route, 'token_env')}"})
    elif channel == "telegram":
        token = secret(route, "token_env")
        if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
            raise RouteError("invalid Telegram token_env format")
        response = post(f"https://api.telegram.org/bot{token}/sendMessage", {
            "chat_id": required(route, "chat_id"), "text": text,
            "link_preview_options": {"is_disabled": True},
        })
        if json.loads(response).get("ok") is not True:
            raise OSError("Telegram did not accept the message")
    elif channel == "sms":
        sid = required(route, "account_sid")
        if not re.fullmatch(r"AC[0-9A-Fa-f]+", sid):
            raise RouteError("invalid Twilio account_sid")
        token = secret(route, "token_env")
        auth = b64encode(f"{sid}:{token}".encode()).decode()
        post(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json", {
            "From": required(route, "from"), "To": required(route, "to"), "Body": text,
        }, {"Authorization": f"Basic {auth}"}, form=True)
    else:
        raise RouteError("unknown notification channel")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--route", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--approval-url", help="HTTPS link to a review page")
    parser.add_argument("--approval-id", help="scoped approval ID in the ledger")
    parser.add_argument("--send", action="store_true", help="send the approved message from stdin")
    args = parser.parse_args()
    if not args.send:
        parser.error("--send is required to deliver")
    try:
        config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
        if not isinstance(config, dict) or not isinstance(config.get(args.route), dict):
            raise RouteError("config must contain the requested route mapping")
        route = config[args.route]
        message = sys.stdin.read()
        if not args.title.strip() or not message.strip():
            raise RouteError("title and message are required")
        send_notification(route, args.title, message.strip(), args.approval_url, recorded_yes=args.send, approval_id=args.approval_id)
    except (RouteError, PermissionError) as error:
        print(f"Notification configuration: {error}.", file=sys.stderr)
        return 1
    except HTTPError as error:
        print(f"Notification provider returned HTTP {error.code}.", file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, smtplib.SMTPException):
        print("Notification failed. Check route configuration and provider status before retrying.", file=sys.stderr)
        return 1
    print("Notification accepted by the configured transport.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
