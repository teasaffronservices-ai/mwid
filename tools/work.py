"""Every founder request ends in one visible state. Nothing is dropped.

States: in_progress, done, needs_you, not_yet.
  python3 tools/work.py open DESK "what the founder asked"
  python3 tools/work.py set W0001 done --note "what proves it"
  python3 tools/work.py set W0001 needs_you --note "the exact decision"
  python3 tools/work.py set W0001 not_yet --note "the plan" --by 2027-01-15
  python3 tools/work.py brief
The private record is memory/founder-office/work.jsonl. Rows are only added.
"""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "memory/founder-office/work.jsonl"
STATES = ("in_progress", "done", "needs_you", "not_yet")
MEANING = {"done": "what proves it is done", "needs_you": "the exact decision the founder must take",
           "not_yet": "the plan that makes it possible"}


def desks():
    return {f"{p.parent.name}.{p.stem}" for p in (ROOT / "org/agents").glob("*/*.md")}


def load(path):
    """Return the latest view of each request, in the order they were opened."""
    items = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                items.setdefault(row["id"], {}).update(row)
    return items


def append(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    row = dict(row, t=datetime.now(timezone.utc).isoformat())
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def open_steps(item):
    """Steps of this request that nobody has answered yet."""
    return [step for step in item.get("steps", []) if step["result"] is None]


def next_id(path):
    return f"W{len(load(path)) + 1:04d}"


def open_request(path, desk, text, steps=None, task=None):
    if desk not in desks():
        raise ValueError(f"no desk called {desk}. If no desk fits, open it for strategy.direction and "
                         "follow the new capability steps in docs/PLAN.md section 7")
    if not text.strip():
        raise ValueError("write down what the founder asked")
    return append(path, {"id": next_id(path), "desk": desk,
                         "request": text.strip(), "state": "in_progress", "note": "", "by": None,
                         **({"steps": steps} if steps else {}), **({"task": task} if task else {})})


def set_state(path, key, state, note="", by=None, today=None, gated=False):
    item = load(path).get(key)
    if item is None:
        raise ValueError(f"no request {key}")
    if state == "done" and item.get("steps") and not gated:
        raise ValueError(f"{key} has a checklist. Close it with: python3 mwid.py finish {key}")
    if state not in STATES:
        raise ValueError(f"state must be one of {', '.join(STATES)}")
    if state in MEANING and not note.strip():
        raise ValueError(f"{state} needs a note: {MEANING[state]}")
    if state == "not_yet":
        if not by:
            raise ValueError("not_yet needs a date: --by YYYY-MM-DD")
        if date.fromisoformat(by) < (today or date.today()):
            raise ValueError("the date is already past")
    return append(path, {"id": key, "state": state, "note": note.strip(), "by": by})


def brief(path, today=None):
    today = today or date.today()
    groups = {"needs_you": [], "late": [], "in_progress": [], "not_yet": []}
    for item in load(path).values():
        if item["state"] == "done":
            continue
        late = item.get("by") and date.fromisoformat(item["by"]) < today
        groups["late" if late else item["state"]].append(item)
    titles = {"needs_you": "Needs you", "late": "Promised date passed",
              "in_progress": "In progress", "not_yet": "Not possible yet"}
    lines = []
    for key, items in groups.items():
        for item in items:
            when = f" (by {item['by']})" if item.get("by") else ""
            detail = f": {item['note']}" if item["note"] else ""
            lines.append(f"{titles[key]} | {item['id']} | {item['desk']} | {item['request']}{detail}{when}")
    return "\n".join(lines) or "Nothing open."


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("open")
    new.add_argument("desk")
    new.add_argument("text")
    change = commands.add_parser("set")
    change.add_argument("id")
    change.add_argument("state")
    change.add_argument("--note", default="")
    change.add_argument("--by")
    commands.add_parser("brief")
    args = parser.parse_args(argv)
    try:
        if args.command == "brief":
            print(brief(FILE))
        else:
            row = (open_request(FILE, args.desk, args.text) if args.command == "open"
                   else set_state(FILE, args.id, args.state, args.note, args.by))
            print(row["id"], row["state"])
    except (ValueError, KeyError, OSError) as error:
        print(f"Not recorded: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
