"""Append-only JSONL ledger. Run ledger.py add AGENT ACTION [NOTE]."""

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import sys

L = Path(os.environ.get("MWID_LEDGER_DIR") or Path(__file__).resolve().parent / "ledger")
STRUCTURED_FIELDS = {"category", "amount_inr", "approval_id", "approval_status"}


def add(agent, action, note="", *, details=None, directory=None):
    details = {} if details is None else details
    if not isinstance(details, dict) or details.keys() - STRUCTURED_FIELDS:
        raise ValueError("unsupported structured ledger fields")
    if any(not isinstance(value, str) or not value.strip()
           for value in (agent, action)) or not isinstance(note, str):
        raise ValueError("expected nonblank agent and action, and a text note")
    if "category" in details and details["category"] not in (
        "money", "sales", "content", "approvals", "scouts", "costs",
    ):
        raise ValueError("invalid ledger category")
    if "approval_id" in details or "approval_status" in details:
        approval_id = details.get("approval_id")
        if (details.get("category") != "approvals" or not isinstance(approval_id, str)
                or not approval_id.strip() or details.get("approval_status") not in
                ("pending", "approved", "declined", "cancelled")):
            raise ValueError("invalid structured approval")
    if action == "runtime-approval" and details.get("approval_status") != "approved":
        raise ValueError("runtime-approval requires approved status")
    if details.get("approval_status") == "approved":
        if os.environ.get("GITHUB_ACTIONS") or not sys.stdin.isatty():
            raise PermissionError("Founder approval must be recorded in a local terminal")
        if action == "runtime-approval":
            scope = json.loads(note)
            confirmation = f"{scope['action']} {scope['target']}"
        else:
            confirmation = f"{action} {details['approval_id']}"
        prompt = f"Founder: type {confirmation!r} to approve: "
        if action == "runtime-approval" and scope["action"] == "delete_files":
            confirmation = scope["target"]
            prompt = f"Type the snapshot name to restore ({confirmation}): "
        if input(prompt) != confirmation:
            raise PermissionError("Approval confirmation did not match")
    if "amount_inr" in details:
        try:
            amount = Decimal(str(details["amount_inr"]))
            if (not amount.is_finite() or abs(amount) >= Decimal("1e18")
                    or amount != amount.quantize(Decimal("0.01"))):
                raise ValueError("invalid INR amount")
        except InvalidOperation:
            raise ValueError("invalid INR amount") from None
    timestamp = datetime.now(timezone.utc)
    row = {"t": timestamp.isoformat(), "agent": agent, "action": action,
           "note": note, **details}
    line = json.dumps(row, allow_nan=False)
    directory = L if directory is None else directory
    directory.mkdir(exist_ok=True)
    with (directory / (timestamp.strftime("%Y-%m") + ".jsonl")).open("a", encoding="utf-8") as stream:
        stream.write(line + "\n")


def main():
    command = sys.argv[1:2]
    if ((command == ["approve-runtime"] and len(sys.argv) == 6)
            or (command == ["approve-decision"] and len(sys.argv) == 4)):
        approval_id = sys.argv[2]
        action, note = "decision-recorded", sys.argv[3]
        if command == ["approve-runtime"]:
            protected_action, target, expires = sys.argv[3:]
            action = "runtime-approval"
            note = json.dumps({"action": protected_action, "target": target, "expires": expires})
        try:
            add("founder", action, note, details={
                "category": "approvals", "approval_id": approval_id, "approval_status": "approved",
            })
        except (OSError, ValueError, EOFError, KeyError, TypeError) as error:
            print(f"Approval refused: {error}", file=sys.stderr)
            return 1
        print("logged")
        return 0
    if len(sys.argv) >= 4 and sys.argv[1] in {"add", "add-structured"}:
        try:
            details = json.load(sys.stdin) if sys.argv[1] == "add-structured" else None
            if sys.argv[1] == "add-structured" and not isinstance(details, dict):
                raise ValueError("structured details must be an object")
            add(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]), details=details)
        except (OSError, ValueError, EOFError, KeyError, TypeError):
            print("Ledger write failed. Check structured fields and file access.", file=sys.stderr)
            return 1
        print("logged")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
