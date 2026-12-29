"""Find and keep the rules that apply to THIS business, whatever it does.

The public repository holds only rules that many businesses share. Everything
specific to one trade is researched for the founder and kept in the private file
memory/tax-and-compliance/own-rules.yaml.

  python3 tools/own_rules.py plan "I roast and sell peanut butter online"
  python3 tools/own_rules.py check
"""
import argparse
from datetime import date
from pathlib import Path
import sys
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "memory/tax-and-compliance/own-rules.yaml"

# Questions only. No trade, product or regulator is named here on purpose.
DIMENSIONS = {
    "general_licence": "Which licence or registration does any business of this broad kind need before its first sale?",
    "sector_body": "Is there a separate board, council, ministry or professional body for this exact item or service, with its own registration on top of the general licence?",
    "who_registers": "For each role (maker, packer, brand owner, seller, importer, professional), who must hold the registration? Can one party rely on another's?",
    "premises": "Does the place where work is done, stored or sold need its own approval?",
    "standard": "Which legal standard or composition rule defines what may be sold under this name?",
    "testing": "Which test, inspection or certificate is needed, from which approved body, and how often?",
    "label_and_disclosure": "What must be printed, displayed or told to the customer before they pay?",
    "claims": "Which claims, words or images are restricted for this item or service in advertising?",
    "channel": "What does each planned sales channel (own site, marketplace, shop, export, trade buyer) require in addition?",
    "tax_class": "Which tax classification and rate applies, and who confirmed it?",
    "people": "Does anyone doing the work need a qualification, a licence or a background check?",
    "waste_and_environment": "Do packaging, waste, emissions or noise create a registration or a duty?",
    "customer_data": "What personal data is collected and which duties follow?",
    "recent_changes": "What changed in any of these rules in the last 12 months, and what is already notified for a future date?",
    "liability": "What insurance, warranty, recall or refund duty applies if something goes wrong?",
}
STATUSES = ("applies", "not_applicable", "unknown")


def plan(activity, place="India"):
    """Return one research task per dimension. The caller supplies the search tool."""
    activity = " ".join(activity.split())
    if len(activity) < 8:
        raise ValueError("Describe what the business makes, sells or does in one full line.")
    return [{"id": key, "question": question,
             "search": f"{activity} {key.replace('_', ' ')} official requirement {place}"}
            for key, question in DIMENSIONS.items()]


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _day(value):
    return value if type(value) is date else date.fromisoformat(str(value))


def review(pack, today):
    """Return (errors, holds). A hold blocks selling, filing and publishing on that point."""
    errors, holds = [], []
    if not isinstance(pack, dict) or not _text(pack.get("activity")):
        return ["activity is missing: say what the business does"], ["no own-rules research recorded"]
    rows = pack.get("rules")
    if not isinstance(rows, list):
        return ["rules must be a list"], ["no own-rules research recorded"]
    covered = set()
    for number, row in enumerate(rows, 1):
        label = f"rule {number}"
        if not isinstance(row, dict) or row.get("dimension") not in DIMENSIONS:
            errors.append(f"{label}: unknown dimension")
            continue
        label = f"{row['dimension']}: {row.get('rule') or label}"
        covered.add(row["dimension"])
        status = row.get("status")
        if status not in STATUSES:
            errors.append(f"{label}: status must be one of {', '.join(STATUSES)}")
            continue
        if status == "unknown":
            holds.append(f"{label}: not settled yet")
            continue
        try:
            checked, due = _day(row["checked"]), _day(row["next_check"])
        except (KeyError, ValueError):
            errors.append(f"{label}: checked and next_check dates are required")
            continue
        url = urlsplit(row.get("source") or "")
        if url.scheme != "https" or not url.hostname:
            errors.append(f"{label}: an official https source is required")
        if not _text(row.get("rule")) or not _text(row.get("quote")):
            errors.append(f"{label}: record the rule and the exact words that support it")
        if checked > today or due <= checked:
            errors.append(f"{label}: dates are not in order")
        if due < today:
            holds.append(f"{label}: re-check was due {due.isoformat()}")
        if status == "applies" and not _text(row.get("evidence")):
            holds.append(f"{label}: applies, but the founder's own proof is missing")
    for key in DIMENSIONS:
        if key not in covered:
            holds.append(f"{key}: not researched yet")
    return errors, holds


def record(path, activity, row, today, *, check_quote=None):
    """Add one answer. Code refuses it unless it has a real source, words and dates."""
    pack = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    pack = pack or {"activity": activity, "rules": []}
    row = {key: value for key, value in row.items() if value not in (None, "")}
    if row.get("status") != "unknown":
        row.setdefault("checked", today.isoformat())
        problems, _ = review({"activity": activity, "rules": [row]}, today)
        if problems:
            raise ValueError("; ".join(problems))
        if check_quote:
            row["code_checked"] = check_quote(row)
    # A new answer replaces the open "unknown" and an older answer to the same rule.
    pack["rules"] = [old for old in pack["rules"]
                     if old.get("dimension") != row["dimension"]
                     or (old.get("status") != "unknown" and old.get("rule") != row.get("rule"))]
    pack["rules"].append(row)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(pack, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    planner = commands.add_parser("plan", help="print the research list for one business")
    planner.add_argument("activity")
    planner.add_argument("--place", default="India")
    checker = commands.add_parser("check", help="list what still blocks this business")
    checker.add_argument("--file", type=Path, default=PACK)
    args = parser.parse_args(argv)
    if args.command == "plan":
        try:
            tasks = plan(args.activity, args.place)
        except ValueError as error:
            parser.error(str(error))
        for task in tasks:
            print(f"- [{task['id']}] {task['question']}\n    search: {task['search']}")
        print("Save the answers in memory/tax-and-compliance/own-rules.yaml (format: schemas/own-rules.md).")
        return 0
    if not args.file.exists():
        print("HOLD no own-rules file yet. Run: python3 tools/own_rules.py plan \"<what the business does>\"")
        return 1
    try:
        pack = yaml.safe_load(args.file.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        print("FAIL the own-rules file is not readable YAML")
        return 1
    errors, holds = review(pack, date.today())
    print("\n".join([f"FAIL {e}" for e in errors] + [f"HOLD {h}" for h in holds]) or "CLEAR every dimension is settled")
    return int(bool(errors or holds))


if __name__ == "__main__":
    sys.exit(main())
