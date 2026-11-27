"""Check approval before MWID's built-in outward or destructive actions."""

from pathlib import Path

import yaml


POLICY = Path(__file__).with_name("permissions.yaml")
ALWAYS_DENIED = {"send_money", "sign_documents", "share_founder_data_outside"}
APPROVAL_REQUIRED = {"send_notification", "delete_files", "post_publicly_without_approval"}


def require_action(action, *, recorded_yes=False):
    """Fail closed on missing approval, unknown actions or unsupported policy."""
    if action not in APPROVAL_REQUIRED or recorded_yes is not True:
        raise PermissionError(f"{action} requires the founder's recorded yes or is unavailable")
    try:
        policy = yaml.safe_load(POLICY.read_text(encoding="utf-8"))["default"]
        never = policy["may_never"]
        if (not isinstance(never, list)
                or not (ALWAYS_DENIED | {"delete_files", "post_publicly_without_approval"}) <= set(never)
                or action == "send_notification" and action in never):
            raise ValueError("unexpected action policy")
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        raise PermissionError("Action policy unavailable or unsupported") from error
