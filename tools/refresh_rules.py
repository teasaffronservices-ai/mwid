"""Re-read the rules that touch one business, today, at their official pages.

It runs by itself: mwid.py calls it on arrival and whenever the last run is over
a day old. It never edits rules/india and never renews a rule. It answers, per rule:

  reread    the page was opened today and still carries the recorded words
  not_found the page opened, but code did not find the recorded words or figures.
            The law may have changed, or the layout may defeat the reader
  unread    the page could not be opened or read by code

A reread rule whose review date has passed is still held, because a page can
stay the same while a later notification changes the law. The AI then opens the
page and later notifications, and records what it read:

  python3 tools/refresh_rules.py read "RULE NAME" --quote "exact words" \\
      --amendments "what was checked for later changes" --amendments-source https://...
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_rules  # noqa: E402
from figure_match import match_report  # noqa: E402
from rule_figures import extraction_scope, fetch_text, quote_result  # noqa: E402
from rule_validation import india_today, source_error  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "memory/tax-and-compliance"
REPORT = PRIVATE / "rules-today.json"
READINGS = PRIVATE / "rule-readings.jsonl"
SCOPE = ROOT / "onboarding/rule_scope.json"
MAX_AGE_DAYS = 1
READING_DAYS = 30  # A reading by an AI or person holds this long, then it is due again.
WORKERS = 32
MIN_TEXT = 300  # Shorter than this is an empty shell or an error page, not a rule.

# Yes or no facts that decide which rules matter. An unknown fact keeps the rule in.
FACTS = {
    "goods": "Do you sell physical goods?",
    "services": "Do you sell services or work done for a client?",
    "food": "Is anything you sell eaten or drunk?",
    "online": "Do you sell or take orders online?",
    "marketplace": "Do you sell through a marketplace run by someone else?",
    "imports": "Do you sell anything made outside India?",
    "company": "Is the business a registered company, not a sole owner or partnership?",
    "gst_registered": "Do you already have a GST registration?",
    "personal_data": "Do you keep customer names, numbers, addresses or other personal data?",
}


def load_rules(root=ROOT):
    rows = []
    for path in sorted((root / "rules/india").rglob("*.yaml")):
        for rule in yaml.safe_load(path.read_text(encoding="utf-8")):
            rows.append(dict(rule, file=path.relative_to(root).as_posix()))
    return rows


def load_scope(root=ROOT):
    return json.loads((root / "onboarding/rule_scope.json").read_text(encoding="utf-8"))


def relevant(rules, scope, facts):
    """Leave a rule out only when a recorded fact rules it out."""
    states = [s.strip().casefold() for s in str(facts.get("state") or "").split(",") if s.strip()]
    known = {place.casefold() for entry in scope.values() for place in entry.get("states", [])}
    # A misspelt or unlisted place must not silently drop every state rule.
    place_known = bool(states) and all(s in known for s in states)
    chosen = []
    for rule in rules:
        entry = scope.get(rule["rule"], {"needs": []})
        if any(facts.get(need) is False for need in entry["needs"]):
            continue
        places = {place.casefold() for place in entry.get("states", [])}
        if places and place_known and not places & set(states):
            continue
        chosen.append(rule)
    return chosen


def read_page(rule, fetch=fetch_text):
    page, force_ocr = extraction_scope(rule)
    try:
        status, text, _ = fetch(rule["source"], page=page, force_ocr=force_ocr)
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0, ""
    return status, text


def loose(text):
    """Letters and digits only, so commas, line breaks and page breaks do not matter."""
    return re.sub(r"[\W_]+", " ", text.casefold()).strip()


def carries(rule, status, text):
    return quote_result(rule, status, text) == "found" or (
        "amount column" not in rule.get("locator", "").casefold() and f" {loose(rule['quote'])} " in f" {loose(text)} ")


def judge(rule, status, text):
    """Say what the page showed today. Silence is never treated as agreement."""
    if status != 200:
        return "unread", f"page did not open (HTTP {status})"
    if len(text.strip()) < MIN_TEXT:
        return "unread", "page opened with no readable rule text"
    if rule.get("quote"):
        if carries(rule, status, text):
            return "reread", "recorded words are still on the page"
        return "not_found", "code did not find the recorded words on the page"
    matched, missing = match_report(rule["value"], text)
    if matched and not missing:
        return "reread", "every recorded figure is still on the page"
    if not matched and not missing:
        return "unread", "no recorded words or figures to compare"
    return "not_found", "figures not found on the page: " + ", ".join(map(str, missing))


def load_readings(path):
    latest = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                latest[row["rule"]] = row
    return latest


def stamp(rule):
    """Identify the recorded rule, so a reading never outlives an edit to it."""
    return [str(rule["value"]), rule["source"], str(rule["checked"])]


def settle(entry, rule, reading, today):
    """Decide whether the rule may be relied on, and what to do when it may not."""
    due = date.fromisoformat(str(rule["next_check"]))
    usable = (reading and reading["stamp"] == stamp(rule)
              and 0 <= (today - date.fromisoformat(reading["date"])).days <= READING_DAYS)
    if usable:
        entry.update(state="changed_since" if reading["changed"] else "current", reading=reading["date"],
                     proof="code found the words" if reading["code_checked"] else "read by the AI, code could not open the page")
        if reading["changed"]:
            entry.update(hold=True, why=f"this rule existed earlier and has been updated. Earlier, as MWID read it on {rule['checked']}: {rule['value']} "
                                        f"Now: {reading['now']}. Tell the founder both, and use the new text with a professional's yes, never the old value")
        else:
            entry.update(hold=False, why=reading["amendments"])
        return entry
    if entry["page"] == "reread" and due >= today:
        return dict(entry, state="current", hold=False, proof="code found the words", why=entry["note"])
    if entry["page"] == "not_found":
        why = f"{entry['note']}. Open the page, read what it says now and record it"
    elif due < today:
        why = f"review was due {due.isoformat()}. Open the page and look for later notifications"
    else:
        why = f"{entry['note']}. Last verified {rule['checked']}. Open the page with your own browser"
    return dict(entry, state="to_read", hold=True, proof=None, why=why)


def own_entries(path, today, fetch):
    """Re-read the sources behind the private rules of this exact business."""
    if not path.exists():
        return [], ["not researched yet"]
    try:
        pack = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        return [], ["the own-rules file is not readable"]
    errors, holds = own_rules.review(pack, today)
    rows = [r for r in (pack or {}).get("rules", []) if isinstance(r, dict) and r.get("quote") and r.get("source")]
    with ThreadPoolExecutor(WORKERS) as pool:
        pages = list(pool.map(lambda r: read_page(r, fetch), rows))
    entries = []
    for row, (status, text) in zip(rows, pages):
        page, note = judge(dict(row, value=row.get("rule", "")), status, text)
        name = f"{row.get('dimension')}: {row.get('rule')}"
        entries.append({"rule": name, "source": row["source"], "page": page, "note": note})
        if page == "not_found":
            holds.append(f"{name}: {note}")
    return entries, errors + holds


def run(facts, *, root=ROOT, private=None, today=None, fetch=fetch_text, report=None):
    today = today or india_today()
    private = private or root / "memory/tax-and-compliance"
    report = report or private / "rules-today.json"
    chosen = relevant(load_rules(root), load_scope(root), facts)
    readings = load_readings(private / "rule-readings.jsonl")
    keys = list(dict.fromkeys((r["source"], extraction_scope(r)) for r in chosen))
    first = {}
    for rule in chosen:
        first.setdefault((rule["source"], extraction_scope(rule)), rule)
    with ThreadPoolExecutor(WORKERS) as pool:
        pages = dict(zip(keys, pool.map(lambda k: read_page(first[k], fetch), keys)))
    entries = []
    for rule in chosen:
        page, note = judge(rule, *pages[(rule["source"], extraction_scope(rule))])
        entry = {"rule": rule["rule"], "file": rule["file"], "source": rule["source"],
                 "applies_to": str(rule["applies_to"]), "checked": str(rule["checked"]),
                 "next_check": str(rule["next_check"]), "page": page, "note": note}
        entries.append(settle(entry, rule, readings.get(rule["rule"]), today))
    own, own_holds = own_entries(private / "own-rules.yaml", today, fetch)
    result = {"date": today.isoformat(), "at": datetime.now(timezone.utc).isoformat(), "facts": facts,
              "rules": entries, "own_rules": own, "own_holds": own_holds}
    report.parent.mkdir(parents=True, exist_ok=True)
    temporary = report.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    temporary.replace(report)
    return result


def load_report(path=None):
    path = path or REPORT
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def stale(report, facts, today=None):
    """True when the rules must be read again before anything else happens."""
    today = today or india_today()
    return (report is None or report.get("facts") != facts
            or (today - date.fromisoformat(report["date"])).days >= MAX_AGE_DAYS)


def check_quote(rule, quote, source, fetch=fetch_text):
    """Return True when code saw the words, False when it could not open the page."""
    quote = " ".join(quote.split())
    if len(quote) < 20:
        raise ValueError("copy at least 20 characters of the exact words")
    status, text = read_page(dict(rule, source=source, quote=quote), fetch)
    if status != 200 or len(text.strip()) < MIN_TEXT:
        return False
    if not carries({"quote": quote}, status, text):
        raise ValueError("those words are not on that page. Copy them exactly, or give the right page")
    return True


def record_reading(name, quote, amendments, amendments_source, *, source=None, now=None,
                   root=ROOT, private=None, today=None, fetch=fetch_text):
    today = today or india_today()
    private = private or root / "memory/tax-and-compliance"
    rule = next((r for r in load_rules(root) if r["rule"] == name), None)
    if rule is None:
        raise ValueError(f"no rule called {name!r}")
    source = source or rule["source"]
    for url in (source, amendments_source):
        problem = source_error({"source": url, "source_authority": rule.get("source_authority")})
        if problem:
            raise ValueError(f"{url}: {problem}")
    if len(amendments.split()) < 4:
        raise ValueError("say in one line what you checked for later changes and what you found")
    row = {"rule": name, "date": today.isoformat(), "stamp": stamp(rule), "source": source,
           "quote": " ".join(quote.split()), "amendments": amendments.strip(),
           "amendments_source": amendments_source, "changed": bool(now), "now": (now or "").strip(),
           "code_checked": check_quote(rule, quote, source, fetch)}
    path = private / "rule-readings.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def summary(report):
    rows = report["rules"]
    held = [r for r in rows if r["hold"]]
    lines = [f"Rules read on {report['date']}: {len(rows)} touch this business, "
             f"{len(rows) - len(held)} usable now, {len(held)} on hold."]
    lines += [f"HOLD {r['rule']}: {r['why']} | {r['source']}" for r in held]
    lines += [f"HOLD own rule, {h}" for h in report["own_holds"]]
    return "\n".join(lines)


def public_page(report):
    """The page an AI without a terminal reads. Nothing private is in it."""
    rows = report["rules"]
    held = [r for r in rows if r["hold"]]
    lines = [f"# MWID rules, re-read {report['at'][:16].replace('T', ' ')} UTC", "",
             "Written by code (tools/refresh_rules.py), not by a person or an AI. It opened every official page "
             "behind the shared India rules. It does not renew a rule and it is not legal advice.", "",
             f"{len(rows)} rules. {len(rows) - len(held)} still carry their recorded words or figures and are inside "
             f"their review date. {len(held)} are on hold.", "",
             "AI: keep only the rules that touch this founder's business. For each one on hold, open its source "
             "yourself, look for later notifications and quote what you read. Until then, do not file, pay or publish on it. "
             "Then answer the questions in tools/own_rules.py for this exact business.", "",
             "## On hold", "", "| Rule | Applies to | Why | Source |", "|---|---|---|---|"]
    clean = lambda value: str(value).replace("|", "/").replace("\n", " ")
    lines += [f"| {clean(r['rule'])} | {clean(r['applies_to'])} | {clean(r['why'])} | {r['source']} |" for r in held]
    lines += ["", "## Re-read and unchanged", "", "| Rule | Applies to | Review due | Source |", "|---|---|---|---|"]
    lines += [f"| {clean(r['rule'])} | {clean(r['applies_to'])} | {r['next_check']} | {r['source']} |"
              for r in rows if not r["hold"]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    public = commands.add_parser("public", help="re-read every shared rule and write the public page")
    public.add_argument("--output", type=Path, required=True)
    commands.add_parser("list", help="show the last result")
    read = commands.add_parser("read", help="record a reading of one official page")
    read.add_argument("rule")
    read.add_argument("--quote", required=True)
    read.add_argument("--amendments", required=True)
    read.add_argument("--amendments-source", required=True)
    read.add_argument("--source", help="only if the official page has moved")
    read.add_argument("--now", help="what the rule says now, only if it changed")
    args = parser.parse_args(argv)
    try:
        if args.command == "public":
            args.output.mkdir(parents=True, exist_ok=True)
            report = run({}, private=args.output / ".none", report=args.output / "rules_today.json")
            report.pop("own_rules"), report.pop("own_holds")
            (args.output / "rules_today.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            import legal
            import new_laws
            data = legal.load()
            found = new_laws.scan(new_laws.everywhere(), data["duties"])
            (args.output / "README.md").write_text(
                public_page(report) + new_laws.public_section(found, {d["id"]: d["title"] for d in data["duties"]})
                + legal.public_section(legal.recheck(data, india_today())), encoding="utf-8")
            print(public_page(report).splitlines()[4])
        elif args.command == "read":
            row = record_reading(args.rule, args.quote, args.amendments, args.amendments_source,
                                 source=args.source, now=args.now)
            report = load_report()
            if report:  # Settle this one rule now instead of reading every page again.
                rule = next(r for r in load_rules() if r["rule"] == args.rule)
                report["rules"] = [settle({k: e[k] for k in ("rule", "file", "source", "applies_to", "checked",
                                                             "next_check", "page", "note")}, rule, row, india_today())
                                   if e["rule"] == args.rule else e for e in report["rules"]]
                REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("Recorded." if row["code_checked"] else
                  "Recorded as read by you. Code could not open the page, so tell the founder that.")
        else:
            report = load_report()
            print(summary(report) if report else "Not run yet. Run: python3 mwid.py")
    except (OSError, ValueError, KeyError) as error:
        print(f"Not done: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
