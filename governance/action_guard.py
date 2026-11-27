"""Check approval before MWID's built-in outward or destructive actions."""

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import sys


POLICY = Path(__file__).with_name("permissions.yaml")
ALWAYS_DENIED = {"send_money", "sign_documents", "share_founder_data_outside"}
APPROVAL_REQUIRED = {"send_notification", "delete_files", "post_publicly_without_approval"}


def require_action(action, *, target=None, approval_id=None, directory=None, recorded_yes=False):
    """Fail closed on missing approval, unknown actions or unsupported policy."""
    if action not in APPROVAL_REQUIRED:
        raise PermissionError(f"{action} is unavailable")
    if not approval_id and not (recorded_yes is True and sys.stdin.isatty() and not os.environ.get("GITHUB_ACTIONS")):
        raise PermissionError(f"{action} requires a scoped ledger approval ID")
    try:
        import yaml
    except ModuleNotFoundError as error:
        raise PermissionError("Install PyYAML to check action permissions") from error
    try:
        policy = yaml.safe_load(POLICY.read_text(encoding="utf-8"))["default"]
        never = policy["may_never"]
        if (not isinstance(never, list)
                or not (ALWAYS_DENIED | {"delete_files", "post_publicly_without_approval"}) <= set(never)
                or action == "send_notification" and action in never):
            raise ValueError("unexpected action policy")
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        raise PermissionError("Action policy unavailable or unsupported") from error

    if approval_id:
        approved_scope(directory, approval_id, action, target)
        consume_approval(directory, approval_id)


def consume_approval(directory, approval_id):
    receipts = Path(directory) / ".used-approvals"
    try:
        receipts.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha256(approval_id.encode()).hexdigest()
        with (receipts / key).open("x", encoding="utf-8") as stream:
            stream.write(json.dumps({"approval_id": approval_id}) + "\n")
    except OSError as error:
        raise PermissionError("Approval already used or its receipt could not be stored") from error


def approved_scope(directory, approval_id, action, target):
    now = datetime.now(timezone.utc)
    latest = None
    try:
        if os.environ.get("GITHUB_ACTIONS"):
            grant = json.loads(os.environ.get("MWID_HOSTED_ACTION_APPROVAL", "{}"))
            if grant.get("approval_id") != approval_id:
                raise ValueError("hosted approval mismatch")
            stamp = datetime.fromisoformat(grant["issued"])
            latest = (stamp, {"approval_status": "approved", "action": "runtime-approval",
                              "note": json.dumps(grant)})
        for path in sorted(Path(directory).glob("*.jsonl")):
            with path.open(encoding="utf-8") as stream:
                for line in stream:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    if row.get("category") != "approvals" or row.get("approval_id") != approval_id:
                        continue
                    if os.environ.get("GITHUB_ACTIONS") and row.get("approval_status") == "approved":
                        continue
                    stamp = datetime.fromisoformat(row["t"])
                    if latest is None or stamp >= latest[0]:
                        latest = (stamp, row)
        if latest is None:
            raise ValueError("missing approval")
        stamp, row = latest
        scope = json.loads(row["note"])
        expires = datetime.fromisoformat(scope["expires"])
        if (stamp.tzinfo is None or stamp > now or row.get("approval_status") != "approved"
                or row.get("action") != "runtime-approval"
                or scope["action"] != action or scope["target"] != target
                or expires.tzinfo is None or expires <= now or expires > stamp + timedelta(hours=24)):
            raise ValueError("approval mismatch")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise PermissionError("Ledger approval missing, invalid, expired, or out of scope") from error
