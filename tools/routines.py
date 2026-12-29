"""Repeat means automate. Change means ask again.

  python3 tools/routines.py seen DESK "task" approved --facts '{"amount":"500","rule":"none"}'
  python3 tools/routines.py ask DESK "task" --facts '{"amount":"500","rule":"none"}'
  python3 tools/routines.py accept DESK "task"     (founder only, in a local terminal)
  python3 tools/routines.py stop DESK "task"
  python3 tools/routines.py list

facts: every number, rule, counterparty, source or limit the task depends on.
A task that sends, pays, signs, publishes or deletes never becomes automatic.
The private record is memory/governance/routines.jsonl. Rows are only added.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "memory/governance/routines.jsonl"
THRESHOLDS = ROOT / "founder/thresholds.yaml"
OUTCOMES = ("approved", "edited", "declined")
DEFAULT_REPEATS = 5  # DECISIONS.md, 19 Nov 2026


def repeats_needed(path=None):
    path = path or THRESHOLDS
    try:
        value = (yaml.safe_load(path.read_text(encoding="utf-8")) or {})["automation"]["repeat_threshold"]
    except (OSError, KeyError, TypeError, yaml.YAMLError):
        return DEFAULT_REPEATS
    return value if type(value) is int and value >= 2 else DEFAULT_REPEATS


def rows(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(dict(row, t=datetime.now(timezone.utc).isoformat()),
                                ensure_ascii=False, sort_keys=True) + "\n")


def facts_of(text):
    facts = json.loads(text)
    if not isinstance(facts, dict) or not facts:
        raise ValueError('name what the task depends on, for example {"amount":"500","rule":"none"}')
    return {str(k): str(v) for k, v in facts.items()}


def standing(path, desk, task):
    """Replay the record: run of identical approvals, and the accepted facts if any."""
    run, facts, accepted, outward = 0, None, None, False
    for row in rows(path):
        if (row["desk"], row["task"]) != (desk, task):
            continue
        if row["kind"] == "seen":
            outward = outward or row["outward"]
            same = row["facts"] == facts
            facts = row["facts"]
            run = (run + 1 if same else 1) if row["outcome"] == "approved" else 0
            if row["outcome"] != "approved" or (accepted is not None and accepted != facts):
                accepted = None
        elif row["kind"] == "accept":
            accepted = row["facts"]
        elif row["kind"] in ("stop", "changed"):
            accepted, run, facts = None, 0, None
    return {"run": run, "facts": facts, "accepted": accepted, "outward": outward}


def seen(path, desk, task, outcome, facts, outward=False, needed=None):
    if outcome not in OUTCOMES:
        raise ValueError(f"outcome must be one of {', '.join(OUTCOMES)}")
    append(path, {"kind": "seen", "desk": desk, "task": task, "outcome": outcome,
                  "facts": facts, "outward": bool(outward)})
    now = standing(path, desk, task)
    if now["accepted"] is None and not now["outward"] and now["run"] >= (needed or repeats_needed()):
        return "propose"
    return "manual"


def ask(path, desk, task, facts):
    """auto: run and report. ask: get the founder's yes. The reason is always given."""
    now = standing(path, desk, task)
    if now["outward"]:
        return "ask", "it leaves the company, so it needs a yes each time"
    if now["accepted"] is None:
        return "ask", "not an accepted routine"
    changed = sorted(k for k in now["accepted"].keys() | facts.keys()
                     if now["accepted"].get(k) != facts.get(k))
    if changed:
        append(path, {"kind": "changed", "desk": desk, "task": task, "fields": changed})
        return "ask", "changed since you approved it: " + ", ".join(changed)
    return "auto", "same as approved"


def accept(path, desk, task, needed=None, confirm=input, terminal=None):
    """The founder types the task name. An agent without a terminal cannot do this."""
    now = standing(path, desk, task)
    if now["outward"]:
        raise ValueError("a task that leaves the company cannot become automatic")
    if now["run"] < (needed or repeats_needed()):
        raise ValueError(f"only {now['run']} identical approvals so far")
    if terminal is None:
        terminal = sys.stdin.isatty() and not os.environ.get("GITHUB_ACTIONS")
    if not terminal:
        raise PermissionError("the founder must accept a routine in a local terminal")
    if confirm(f"Founder: type {task!r} to let this run by itself: ") != task:
        raise PermissionError("the text did not match")
    append(path, {"kind": "accept", "desk": desk, "task": task, "facts": now["facts"]})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("seen", "ask", "accept", "stop"):
        sub = commands.add_parser(name)
        sub.add_argument("desk")
        sub.add_argument("task")
        if name == "seen":
            sub.add_argument("outcome")
            sub.add_argument("--outward", action="store_true", help="it sends, pays, signs, publishes or deletes")
        if name in ("seen", "ask"):
            sub.add_argument("--facts", required=True)
    commands.add_parser("list")
    args = parser.parse_args(argv)
    try:
        if args.command == "seen":
            result = seen(FILE, args.desk, args.task, args.outcome, facts_of(args.facts), args.outward)
            print("propose: ask the founder to let this run by itself" if result == "propose" else result)
        elif args.command == "ask":
            print(": ".join(ask(FILE, args.desk, args.task, facts_of(args.facts))))
        elif args.command == "accept":
            accept(FILE, args.desk, args.task)
            print("accepted")
        elif args.command == "stop":
            append(FILE, {"kind": "stop", "desk": args.desk, "task": args.task})
            print("stopped")
        else:
            names = dict.fromkeys((r["desk"], r["task"]) for r in rows(FILE))
            for desk, task in names:
                now = standing(FILE, desk, task)
                state = "automatic" if now["accepted"] is not None else f"manual, {now['run']} identical approvals"
                print(f"{desk} | {task} | {state}")
            if not names:
                print("No repeated work recorded yet.")
    except (ValueError, OSError, EOFError) as error:
        print(f"Not recorded: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
