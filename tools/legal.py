"""Turn the kind of business into every legal duty, in order, with papers and checks.

  python3 mwid.py legal                      the whole path and what is next
  python3 mwid.py legal kinds                what code thinks this business is
  python3 mwid.py legal is KIND [KIND ...]   the founder confirms the kinds
  python3 mwid.py legal fact NAME yes|no|NUMBER
  python3 mwid.py legal questions            every open question, to ask the founder in one go
  python3 mwid.py legal facts goods=yes staff=0 ...
  python3 mwid.py legal show DUTY            steps, papers, checks and source of one duty
  python3 mwid.py legal confirm DUTY --quote "exact words" [--source https://...] [--note "..."]
  python3 mwid.py legal done DUTY --proof "where the paper is" --check "how check 1 was verified" [--check ...] [--expires YYYY-MM-DD]
  python3 mwid.py legal skip DUTY --reason "why the law does not apply" --source https://... --quote "..."
  python3 mwid.py legal draft DOCUMENT [--from answers.json]

A duty depends on facts. An unknown fact never removes a duty: it becomes a question.
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import new_laws  # noqa: E402
import plain  # noqa: E402
import refresh_rules  # noqa: E402
from rule_validation import india_today  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "legal"
STATE = ROOT / "memory/tax-and-compliance/legal.json"
DRAFTS = ROOT / "drafts/legal"
LATEST_DAYS = 7  # A search for a newer law holds this long before a duty is closed on it.
RELOOK_DAYS = 30  # A duty that is done asks for the search again after this long.
CONFIRM_DAYS = 90  # A reading of a source is due again after this long.
RENEW_DAYS = 60


def read(name):
    return yaml.safe_load((DATA / name).read_text(encoding="utf-8"))


def load():
    kinds, facts, stages = read("kinds.yaml"), read("facts.yaml"), read("stages.yaml")
    documents = {name: dict(spec, fields=spec["fields"].split()) for name, spec in read("documents.yaml").items()}
    return {"kinds": kinds, "ask": facts["ask"], "sector": set(facts["sector"]), "stages": stages,
            "duties": read("obligations.yaml"), "documents": documents, "state_pages": read("state_pages.yaml"), "places": home_states()}


def home_states():
    """The States of this business, as the founder named them. None are known before setup."""
    path = ROOT / "founder/company.json"
    try:
        named = json.loads(path.read_text(encoding="utf-8"))["facts"].get("state") or ""
    except (OSError, ValueError, KeyError, AttributeError):
        return []
    return [part.strip() for part in named.split(",") if part.strip()]


def at_home(data, duty):
    """Read a duty made by State law for the founder's own States. Another State's words never settle it."""
    if duty.get("states") != "all":
        return duty
    known = data["state_pages"].get(duty["id"], {})
    own = [dict(known[place], state=place) for place in data["places"] if place in known]
    unread = [place for place in data["places"] if place not in known]
    here = {k: v for k, v in duty.items() if k not in ("quote", "seen", "seen_in")}
    here["example"] = {k: duty[k] for k in ("law", "source", "quote")}
    here["unread_states"] = unread
    if own:
        here.update({k: own[0][k] for k in ("law", "source", "quote", "page") if k in own[0]},
                    also=[*own[0].get("also", []), *(row for page in own[1:] for row in (page, *page.get("also", [])))])
    if own and not unread:
        here["seen"] = duty["seen"]
    return here


def human_link(source):
    """India Code serves its text at an address for code. People need the page itself."""
    return re.sub(r"/server/api/core/items/", "/items/", source)


# A trade that has no order of its own in a State still falls under that State's trade licence law.
GENERAL = ("eating_house", "spa_rules")


# A big city and a small town of the same State often follow different Acts.
CITY_OR_TOWN = ("trade_licence", "building", "outdoor_ads", "eating_house")
BY_CITY = "This may cover only some places. A city corporation, a smaller town and a village can follow different Acts: ask the body that governs this address which one it uses."


def general_law(data, key, place):
    """Where no separate order was found: the law to start from. It never settles the duty by itself. Chandigarh has no trade licence law."""
    known = data["state_pages"]
    return known["trade_licence"].get(place) if key in GENERAL and place != "Chandigarh" and place not in known[key] else None


def scan(page):
    """A scanned file has no text. Name its page, so code reads the picture of that page."""
    return f"PDF page {page}, image transcription" if page else ""


def page_name(source):
    """A copy kept by a research body is never called the official page."""
    return "Copy of the text" if re.search(r"//(www\.)?(prsindia|ielrc)\.org/", source) else "Official page"


def blank():
    return {"kinds": [], "facts": {}, "duties": {}}


def load_state(path=None):
    path = path or STATE
    if not path.exists():
        return blank()
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise ValueError(f"{path.name} is damaged ({error}). Bring back your last good copy of it, or move it away to answer the legal questions again")


def save_state(state, path=None):
    path = path or STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    temporary.replace(path)


def suggest(text, kinds):
    """Every kind that shares a word with the founder's description, best first."""
    said = set(re.findall(r"[a-z0-9]+", plain.english(text)))
    every = set().union(*(k["words"].split() for k in kinds.values()))
    said |= {plain.nearest(w, every) for w in said} - {None}
    said |= {w[:-1] for w in said if w.endswith("s") and len(w) > 3}
    scores = {}
    for name, kind in kinds.items():
        known = set(kind["words"].split())
        hits = {w for w in said if w in known or w + "s" in known}
        if hits:
            scores[name] = len(hits)
    return sorted(scores, key=lambda n: (-scores[n], n))


# The small language of "when": names, numbers, & | ! ( ) and >= <=, > <. Three answers: yes, no, not known.
def evaluate(expression, facts):
    """Return (True, False or None, the unknown facts that decide it)."""
    if expression.strip() == "*":
        return True, set()
    source = expression.replace("!", " not ").replace("&", " and ").replace("|", " or ")
    tree = ast.parse(source.strip(), mode="eval").body

    def walk(node):
        if isinstance(node, ast.BoolOp):
            parts = [walk(value) for value in node.values]
            stop = isinstance(node.op, ast.Or)
            if any(value is stop for value, _ in parts):
                return stop, set()
            missing = set().union(*(names for value, names in parts if value is None))
            return (None, missing) if missing else (not stop, set())
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            value, missing = walk(node.operand)
            return (None if value is None else not value), missing
        if isinstance(node, ast.Name):
            value = facts.get(node.id)
            if value is None:
                return None, {node.id}
            return bool(value), set()
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.left, ast.Name):
            value = facts.get(node.left.id)
            if value is None:
                return None, {node.left.id}
            limit, value = node.comparators[0].value, int(value)
            test = {ast.GtE: value >= limit, ast.LtE: value <= limit, ast.Gt: value > limit, ast.Lt: value < limit}
            return test[type(node.ops[0])], set()
        raise ValueError(f"cannot read rule condition: {expression}")

    return walk(tree)


def facts_for(data, state):
    """Combine the confirmed kinds with the founder's own answers. The founder's answer wins."""
    facts = {}
    if state["kinds"]:
        facts.update({name: False for name in data["sector"]})
        for kind in state["kinds"]:
            facts.update({name: True for name in data["kinds"][kind]["is"]})
    facts.update({k: v for k, v in state["facts"].items() if v is not None})
    return facts


def open_all(addresses, fetch):
    """Open each (source, scanned page) once."""
    each = list(dict.fromkeys(addresses))
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(each, pool.map(lambda a: refresh_rules.read_page({"source": a[0], "locator": a[1]}, fetch), each)))


def refresh(data, state, today=None, fetch=refresh_rules.fetch_text):
    """Open the official page behind every duty of this business that has recorded words."""
    today = today or india_today()
    rows, _, _ = assess(data, state, today)
    work = []
    for row in rows:
        known = state["duties"].get(row["id"], {}).get("confirmed") or row
        if known.get("quote"):
            work.append((row["id"], (known["source"], scan(known.get("page"))), known["quote"]))
    pages = open_all([address for _, address, _ in work], fetch)
    state["pages"] = {key: {"page": refresh_rules.judge({"quote": quote, "value": ""}, *pages[source])[0], "date": today.isoformat()}
                      for key, source, quote in work}
    return state["pages"]


def seen(duty, record, today, page=None):
    """Is the wording behind this duty read recently, by code, an AI or a person?"""
    if duty.get("practice"):
        return True
    if page and page["page"] == "not_found" and (record.get("confirmed") or {}).get("date", "") < page["date"]:
        return False  # The words left the page. Someone must read what it says now.
    day = (record.get("confirmed") or {}).get("date") or duty.get("seen")
    return bool(day) and (today - date.fromisoformat(str(day))).days <= CONFIRM_DAYS


LATEST_COMMAND = "python3 mwid.py legal latest {} --searched \"what you searched and found\" --source https://..."


def newer_names(state, key, record):
    """New laws whose name points to this duty and that nobody has read yet for it."""
    looked = (record.get("latest") or {}).get("saw", [])
    return [law for law in state.get("new_laws", {}).get("laws", []) if key in law["touches"] and law["source"] not in looked]


def looked_lately(record, today, days=LATEST_DAYS):
    day = (record.get("latest") or {}).get("date")
    return bool(day) and 0 <= (today - date.fromisoformat(day)).days <= days


def just_started(record, today):
    """A change recorded while it was still ahead has now begun."""
    known = record.get("latest") or {}
    change = known.get("change")
    return bool(change and not change["proposed"]) and known["date"] < change["from"] <= today.isoformat()


def latest(data, state, key, searched, source, *, now=None, quote=None, starts=None, proposed=False, today=None, fetch=refresh_rules.fetch_text):
    """Record a search for a newer law. A change keeps MWID's earlier rule beside the updated one."""
    today = today or india_today()
    duty = at_home(data, find(data, key))
    if len(searched.split()) < 4:
        raise ValueError("say in one line what you searched for, where, and what you found")
    if not source.startswith("https://prsindia.org/"):  # A copy of the text of an Act or Bill. Everything else comes from the authority.
        official(source)
    record = state["duties"].setdefault(key, {})
    names = [law["source"] for law in newer_names(state, key, record)]
    entry = {"date": today.isoformat(), "searched": " ".join(searched.split()), "source": source,
             "saw": [*(record.get("latest") or {}).get("saw", []), *names]}
    if now or quote or starts or proposed:
        if not (now and quote) or not (starts or proposed):
            raise ValueError("for a change give all of these: --now \"what the rule says now\", --quote \"exact words\", and --from YYYY-MM-DD, or --proposed if it is not law yet")
        read_now = reading(duty, quote, source, today, fetch, copy=source.startswith("https://prsindia.org/"))
        entry["code_checked"] = read_now["code_checked"]
        starts = date.fromisoformat(starts).isoformat() if starts else None
        # The first record stays the earlier rule, however often the law changes after it.
        entry["change"] = {"now": " ".join(now.split()), "quote": read_now["quote"], "source": source, "from": starts, "proposed": proposed,
                           "earlier": {"law": duty["law"], "quote": duty.get("quote"), "source": duty["source"], "read": str(duty.get("seen") or "")}}
        if not proposed and starts <= today.isoformat():
            record["confirmed"] = dict(read_now, note=entry["change"]["now"])
            if record.get("status") in ("done", "skipped"):
                record.pop("status")  # It was settled under the earlier rule.
    elif (record.get("latest") or {}).get("change"):
        entry["change"] = record["latest"]["change"]
    record["latest"] = entry
    return entry


def told(record, today=None):
    """The words for the founder when the law moved on: the earlier rule, then the updated one."""
    change = (record.get("latest") or {}).get("change")
    if not change:
        return []
    today, old = (today or india_today()).isoformat(), change["earlier"]
    before = f"{old['law']}" + (f": \"{old['quote']}\"" if old.get("quote") else "")
    lines = [f"  EARLIER RULE{f', as MWID read it on ' + old['read'] if old['read'] else ''}: {before}"]
    if change["proposed"] or change["from"] > today:
        when = "It is proposed and not law yet" if change["proposed"] else f"It starts on {change['from']}"
        return [*lines, f"  A CHANGE IS COMING. {when}: {change['now']}", f"  Words read: \"{change['quote']}\" {change['source']}",
                "  Tell the founder both. Follow the earlier rule until the change starts, and prepare for it now."]
    lines += [f"  UPDATED RULE, since {change['from']}: {change['now']}", f"  Words read: \"{change['quote']}\" {change['source']}"]
    if old["read"] and change["from"] <= old["read"]:
        lines.append("  The law had changed before MWID's last reading, so MWID's record was behind. Say that plainly.")
    return [*lines, "  Tell the founder: this rule existed earlier, it has since been updated, and this is what applies now. "
            "Follow the updated rule. The steps below were written for the earlier one: where they differ, change them and have a professional confirm before filing."]


def search_words(data, duty, today):
    """Ready searches, so a newer law is looked for in the same way every time."""
    name = re.match(r"(.*?\b(?:19|20)\d\d\b)?", duty["law"])[0] or duty["law"].split(",")[0].split(":")[0]
    place = " ".join(data["places"][:1]) if duty.get("states") else "India"
    return [f"{name} amendment {today.year}", f"{duty['title']} new rule notification {today.year} {place}".replace("  ", " ")]


def assess(data, state, today=None):
    """Return every duty with its status, plus the questions still open."""
    today = today or india_today()
    facts = facts_for(data, state)
    rows, questions = [], {}
    order = {name: n for n, name in enumerate(data["stages"])}
    for duty in data["duties"]:
        applies, missing = evaluate(duty["when"], facts)
        if applies is False:
            continue
        duty = at_home(data, duty)
        record = state["duties"].get(duty["id"], {})
        current = seen(duty, record, today, state.get("pages", {}).get(duty["id"]))
        for name in missing:
            questions.setdefault(name, []).append(duty["id"])
        expires = record.get("expires")
        if applies is None:
            status, why = "ask", "depends on: " + ", ".join(sorted(missing))
        elif names := newer_names(state, duty["id"], record):
            status, why = "confirm", "a newer law may change this, read it first: " + "; ".join(law["title"] for law in names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
        elif just_started(record, today):
            status, why = "confirm", f"the updated rule has started on {record['latest']['change']['from']}: read it and record it"
        elif record.get("status") == "skipped" and current and looked_lately(record, today, RELOOK_DAYS):
            status, why = "not_needed", record["reason"]
        elif record.get("status") == "done" and expires and date.fromisoformat(expires) < today:
            status, why = "expired", f"ended on {expires}"
        elif record.get("status") in ("done", "skipped") and not duty.get("practice") and not looked_lately(record, today, RELOOK_DAYS):
            status, why = "confirm", "look again for a newer law"
        elif not current:
            where = duty.get("unread_states") if duty.get("states") == "all" else None
            status, why = "confirm", ("read the official page before relying on this" if where is None else
                                      f"find and read the page of {', '.join(where)}" if where else "name the State first, then read its own page")
        elif record.get("status") == "done":
            soon = expires and (date.fromisoformat(expires) - today).days <= RENEW_DAYS
            status, why = ("renew", f"ends on {expires}") if soon else ("done", record["proof"])
        else:
            status, why = "open", "collect the papers and pass the checks"
        if status == "open" and data["stages"][duty["stage"]].get("event"):
            status, why = "if_it_happens", "keep the steps ready"
        rows.append(dict(duty, status=status, why=why, gate=data["stages"][duty["stage"]]["gate"]))
    rows.sort(key=lambda row: order[row["stage"]])
    return rows, questions, facts


def blockers(rows):
    """Duties that must be settled before anything is sold or advertised."""
    return [f"{row['title']}: {row['why']}" for row in rows
            if row["gate"] and row["status"] in ("ask", "confirm", "open", "expired")]


def next_question(data, questions):
    """The unknown fact that settles the most duties comes first."""
    known = [name for name in questions if name in data["ask"] or name in data["sector"]]
    if not known:
        return None
    name = max(known, key=lambda n: (len(questions[n]), n))
    return name, data["ask"].get(name) or f"Does this describe the business: {name.replace('_', ' ')}?"


def set_fact(data, state, name, value, *, ended=None, mistake=False, today=None):
    """A yes becomes a no only when it has really ended. A plan to close removes nothing."""
    if value == "no" and state["facts"].get(name) is True and not mistake:
        if not ended:
            raise ValueError(f"{name} was yes. Its duties stay until it has really ended. If it has: --ended YYYY-MM-DD. "
                             "If the yes was wrong: --mistake. If it is only planned, change nothing yet and see: python3 mwid.py legal show closing")
        if date.fromisoformat(ended) > (today or india_today()):
            raise ValueError(f"{ended} is in the future. The duties stay until then")
        state.setdefault("ended", {})[name] = ended
    if name not in data["ask"] and name not in data["sector"]:
        raise ValueError(f"no fact called {name}")
    if name == "staff" and value != "unknown":
        if not value.isdigit():
            raise ValueError("give a number of people, 0 if none")
        state["facts"][name] = int(value)
    elif value in ("yes", "no"):
        state["facts"][name] = value == "yes"
    elif value == "unknown":
        state["facts"].pop(name, None)
    else:
        raise ValueError("answer yes, no or unknown")


def find(data, key):
    duty = next((d for d in data["duties"] if d["id"] == key), None)
    if duty is None:
        raise ValueError(f"no duty called {key}")
    return duty


def official(url):
    problem = refresh_rules.source_error({"source": url, "source_authority": "sebi"})
    hosts = ("crsbis.in", "gov.in", "nic.in", "org.in")
    if problem and not any(url.split("/")[2].endswith(h) for h in hosts if url.startswith("https://")):
        raise ValueError(f"{url}: use the official government or regulator page")


def reading(duty, quote, source, today, fetch, copy=False):
    if not copy:
        official(source)
    return {"date": today.isoformat(), "quote": " ".join(quote.split()), "source": source,
            "code_checked": refresh_rules.check_quote({"value": "", "source": source}, quote, source, fetch)}


def confirm(data, state, key, quote, source=None, note="", today=None, fetch=refresh_rules.fetch_text):
    duty = at_home(data, find(data, key))
    if duty.get("states") == "all" and not duty.get("quote") and source in (None, duty["example"]["source"]):
        raise ValueError("State law decides this. Give the page of the founder's own State with --source")
    record = state["duties"].setdefault(key, {})
    record["confirmed"] = dict(reading(duty, quote, source or duty["source"], today or india_today(), fetch), note=note)
    return record["confirmed"]


def done(data, state, key, proof, checks, expires=None, today=None):
    today = today or india_today()
    duty = at_home(data, find(data, key))
    record = state["duties"].setdefault(key, {})
    if not seen(duty, record, today, state.get("pages", {}).get(key)):
        raise ValueError(f"first read the official page: python3 mwid.py legal confirm {key} --quote \"exact words\"")
    if not duty.get("practice") and (newer_names(state, key, record) or not looked_lately(record, today)):
        raise ValueError(f"first look for a newer law, then record it: {LATEST_COMMAND.format(key)}")
    if len(proof.split()) < 2:
        raise ValueError("say which paper proves it and where it is kept: " + "; ".join(duty["documents"]))
    notes = [" ".join(note.split()) for note in checks]
    if len(notes) != len(duty["checks"]) or any(len(n.split()) < 3 for n in notes) or len({n.casefold() for n in notes}) != len(notes):
        raise ValueError("say how each check was verified, in this order, with 1 --check for each: " + "; ".join(duty["checks"]))
    if expires and date.fromisoformat(expires) <= today:
        raise ValueError("that end date has already passed")
    record.update(status="done", proof=proof.strip(), checks=notes, expires=expires, on=today.isoformat())


def skip(data, state, key, reason, quote, source, today=None, fetch=refresh_rules.fetch_text):
    if len(reason.split()) < 4:
        raise ValueError("say in one line which fact takes this business outside the rule")
    today = today or india_today()
    if not find(data, key).get("practice") and (newer_names(state, key, state["duties"].get(key, {})) or not looked_lately(state["duties"].get(key, {}), today)):
        raise ValueError(f"first look for a newer law, then record it: {LATEST_COMMAND.format(key)}")
    checked = confirm(data, state, key, quote, source, reason, today, fetch)
    state["duties"][key].update(status="skipped", reason=reason.strip(), on=today.isoformat())
    return checked


def label(field):
    return field.rstrip("?").replace("_", " ").capitalize()


def draft(data, name, answers, folder=None, now=None):
    """Write a draft document. A missing mandatory field stops it."""
    spec = data["documents"].get(name)
    if spec is None:
        raise ValueError(f"no document called {name}. Choose from: {', '.join(sorted(data['documents']))}")
    fields = {f.rstrip("?"): not f.endswith("?") for f in spec["fields"]}
    unknown = sorted(set(answers) - set(fields))
    empty = [f for f, must in fields.items() if must and str(answers.get(f, "")).strip() == ""]
    if unknown:
        raise ValueError("not part of this document: " + ", ".join(unknown))
    if empty:
        raise ValueError("still missing: " + ", ".join(empty))
    lines = [f"# {spec['name']}", "", f"Draft for approval. Field list based on: {spec['basis']}. "
             "Not signed, sent or filed. A lawyer or accountant should approve it first.", ""]
    for field in fields:
        if str(answers.get(field, "")).strip():
            value = answers[field]
            value = "\n".join(f"- {v}" for v in value) if isinstance(value, list) else str(value).strip()
            lines += [f"## {label(field)}", "", value, ""]
    folder = folder or DRAFTS
    folder.mkdir(parents=True, exist_ok=True)
    when = (now or datetime.now(timezone.utc)).strftime("%Y%m%d-%H%M%S")
    path = folder / f"{name}-{when}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def template(data, name, folder=None):
    spec = data["documents"].get(name)
    if spec is None:
        raise ValueError(f"no document called {name}. Choose from: {', '.join(sorted(data['documents']))}")
    folder = folder or DRAFTS
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}-answers.json"
    if not path.exists():
        path.write_text(json.dumps({f.rstrip("?"): "" for f in spec["fields"]}, indent=1) + "\n", encoding="utf-8")
    return path


def next_duty(rows, stages):
    """The first unsettled duty in order. Duties for an event wait for the event."""
    return next((r for r in rows if r["status"] in ("expired", "confirm", "open") and not stages[r["stage"]].get("event")), None)


def show_path(data, rows, questions):
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print(f"{len(rows)} legal duties for this business: " + ", ".join(f"{n} {s.replace('_', ' ')}" for s, n in counts.items()))
    stage = None
    for row in rows:
        if row["stage"] != stage:
            stage = row["stage"]
            print(f"\n{data['stages'][stage]['name']}")
        print(f"  [{row['status'].replace('_', ' ')}] {row['id']}: {row['title']}" + (f" ({row['why']})" if row["status"] in ("ask", "expired", "renew") else ""))
    question = next_question(data, questions)
    if question:
        print(f"\nASK THE FOUNDER: {question[1]}\n  then: python3 mwid.py legal fact {question[0]} ...")
    todo = next_duty(rows, data["stages"])
    if todo:
        print(f"\nDO NEXT: python3 mwid.py legal show {todo['id']}")


def show_change(data, before, rows):
    """After the business changed: what is new and what no longer comes up."""
    title = {d["id"]: d["title"] for d in data["duties"]}
    now = {r["id"] for r in rows}
    for name, ids in (("NEW SINCE THE CHANGE", sorted(now - set(before))),
                      ("NO LONGER COMES UP (drop it only when that part has really ended)", sorted(set(before) - now))):
        print(f"{name}: " + ("; ".join(title.get(i, i) for i in ids) or "nothing"))


def show_law(law, source, quote, seen_in="", day=None):
    print(f"  Law: {law}\n  {page_name(source)}: {human_link(source)}" + (f"\n  Same text for code and AI: {source}" if human_link(source) != source else ""))
    if quote:
        print(f"  Words seen {f'({seen_in})' if seen_in else 'there'}{f' on {day}' if day else ''}: \"{quote}\"")


def show_newer(data, row, record, state, today):
    """Before the steps: what has changed, or how to find out."""
    print("\n".join(told(record, today)) or f"  MWID's record of this rule was read on {row.get('seen') or 'no date yet'}. A government can change it on any day.")
    for law in newer_names(state, row["id"], record):
        print(f"  NEW NAME IN THE LISTS, read it: {law['title']} ({'passed' if law['passed'] else 'Bill or Ordinance, ask whether it has started'}) {law['source']}")
    if not looked_lately(record, today) or newer_names(state, row["id"], record):
        print("  LOOK FOR A NEWER LAW BEFORE YOU ADVISE ON THIS. Search the web, the authority's own site first:")
        print("\n".join(f"    - {words}" for words in search_words(data, row, today)))
        print(f"  Nothing newer: {LATEST_COMMAND.format(row['id'])}\n  It changed: the same command with --now \"what it says now\" --quote \"exact words\" --from YYYY-MM-DD (or --proposed if it is not law yet)")
        print("  Cannot search? Tell the founder the date above and that later changes were not checked. Do not file, pay or sell on it.")


def show_duty(data, row, record, state=None, today=None):
    print(row["title"])
    if not row.get("practice"):
        show_newer(data, row, record, state or {}, today or india_today())
    print(f"  Do: {row['do']}\n  Authority: {row['authority']}")
    if row.get("states") == "all" and not row.get("quote"):
        place = ", ".join(row["unread_states"]) or "the founder's State (not named yet)"
        print(f"  NOT READ YET for {place}. State law decides this. Find that State's page, read it and quote it before relying on this.")
        for state in row["unread_states"]:
            if general := general_law(data, row["id"], state):
                print(f"  No separate order of {state} was found. Its trade licence law still covers the place. "
                      "Ask the municipality and the police in writing which rule they use, then record their answer.")
                show_law(general["law"], general["source"], general["quote"])
        print("  An example from another State, to know what to look for. It does not settle this duty:")
        show_law(row["example"]["law"], row["example"]["source"], row["example"]["quote"])
    else:
        show_law(row["law"], row["source"], row.get("quote"), row.get("seen_in"), row.get("seen"))
        if row["id"] in CITY_OR_TOWN and row.get("quote"):
            print(f"  {BY_CITY}")
        if row.get("act_at"):
            print(f"  Where to act, or see the current text (it may not open for code): {row['act_at']}")
        if row.get("unread_states"):
            print(f"  NOT READ YET for {', '.join(row['unread_states'])}. Find that State's own page too.")
        elif not row.get("quote") and not row.get("practice"):
            print("  NOT READ YET. This link is where to start. Find the page for this duty, read it and quote it before relying on this.")
    for more in row.get("also", []):
        print("  And:")
        show_law((f"{more['state']}: " if more.get("state") else "") + more["law"], more["source"], more["quote"])
    if row.get("states") == "some":
        print("  Your State may add its own rule. Ask its department and read that page too.")
    print("  Papers to hold:\n" + "\n".join(f"    - {d}" for d in row["documents"]))
    print("  Checks that must be true:\n" + "\n".join(f"    - {c}" for c in row["checks"]))
    print("  Close it with: python3 mwid.py legal done " + row["id"] + " --proof \"...\"" + " --check \"...\"" * len(row["checks"]))
    print(f"  Status: {record.get('status', 'open')}")


def readings(data, day=None):
    """Every (name, (source, scanned page), quote) recorded. State pages are large, so 1 in 7 is opened each day unless all are asked for."""
    rows = []
    for duty in data["duties"]:
        if duty.get("quote"):
            rows.append((duty["id"], (duty["source"], scan(duty.get("page"))), duty["quote"]))
        rows += [(f"{duty['id']} (also)", (more["source"], ""), more["quote"]) for more in duty.get("also", [])]
    states = [(f"{key} in {place}", (page["source"], scan(page.get("page"))), page["quote"])
              for key, pages in data["state_pages"].items() for place, whole in pages.items() for page in (whole, *whole.get("also", []))]
    return rows + [row for n, row in enumerate(states) if day is None or n % 7 == day.toordinal() % 7]


def recheck(data, today=None, fetch=refresh_rules.fetch_text):
    """Open the quoted sources again and say what code saw. It changes nothing."""
    rows = readings(data, today)
    pages = open_all([address for _, address, _ in rows], fetch)
    return [(name, *refresh_rules.judge({"quote": quote, "value": ""}, *pages[address])) for name, address, quote in rows]


def public_section(results):
    """Duties by kind of business whose recorded words code could or could not see today."""
    gone = [r for r in results if r[1] != "reread"]
    lines = ["", "## Duties by kind of business", "",
             f"{len(results)} recorded readings of official pages were due today, from legal/obligations.yaml and 1 in 7 of the State pages. "
             f"Code saw {len(results) - len(gone)} of them again. The rest are listed here: read each at its source before relying on it.", ""]
    lines += [f"- {key}: {note}" for key, _, note in gone]
    return "\n".join(lines) + "\n"


def show_updates(data, state, today=None):
    """Every rule that moved on, ready to send back so that the next founder gets it from the start."""
    changed = [(key, record) for key, record in state["duties"].items() if (record.get("latest") or {}).get("change")]
    for key, record in changed:
        print("\n".join([f"{key}: {find(data, key)['title']}", *told(record, today)]))
    print(f"{len(changed)} updated since MWID's record." + (" Check that these lines hold nothing private. With the founder's yes, send them to "
          "https://github.com/teasaffronservices-ai/mwid/issues so that MWID itself is updated." if changed else ""))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("kinds")
    commands.add_parser("recheck", help="open every quoted source again")
    chosen = commands.add_parser("is")
    chosen.add_argument("kind", nargs="+")
    fact = commands.add_parser("fact")
    fact.add_argument("name")
    fact.add_argument("value")
    commands.add_parser("questions")
    many = commands.add_parser("facts")
    many.add_argument("pairs", nargs="+")
    for sub in (fact, many):
        sub.add_argument("--ended", help="the date it really ended, when a yes becomes a no")
        sub.add_argument("--mistake", action="store_true", help="the earlier yes was wrong")
    view = commands.add_parser("show")
    view.add_argument("duty")
    newest = commands.add_parser("latest", help="record a search for a newer law, and what changed")
    newest.add_argument("duty")
    newest.add_argument("--searched", required=True)
    newest.add_argument("--source", required=True)
    newest.add_argument("--now")
    newest.add_argument("--quote")
    newest.add_argument("--from", dest="starts")
    newest.add_argument("--proposed", action="store_true")
    commands.add_parser("updates", help="every rule found to be updated since MWID's record")
    for name in ("confirm", "skip"):
        sub = commands.add_parser(name)
        sub.add_argument("duty")
        sub.add_argument("--quote", required=True)
        sub.add_argument("--source", required=name == "skip")
        sub.add_argument("--note" if name == "confirm" else "--reason", default="", required=name == "skip")
    finish = commands.add_parser("done")
    finish.add_argument("duty")
    finish.add_argument("--proof", required=True)
    finish.add_argument("--check", action="append", default=[])
    finish.add_argument("--expires")
    paper = commands.add_parser("draft")
    paper.add_argument("document")
    paper.add_argument("--from", dest="answers", type=Path)
    args = parser.parse_args(argv)
    data, state = load(), load_state()
    try:
        if args.command == "kinds":
            company = json.loads((ROOT / "founder/company.json").read_text(encoding="utf-8"))
            for name in suggest(company["doing"], data["kinds"]):
                print(f"{name}: {data['kinds'][name]['name']}")
            print("Ask the founder which fit, and whether anything else is sold or done. "
                  "Then: python3 mwid.py legal is KIND [KIND ...]\nAll kinds: " + ", ".join(data["kinds"]))
            return 0
        if args.command == "recheck":
            for key, page, note in recheck(data):
                print(f"{page:9} {key}: {note}")
            return 0
        if args.command == "is":
            wrong = [k for k in args.kind if k not in data["kinds"]]
            if wrong:
                raise ValueError(f"no kind called {', '.join(wrong)}")
            state["kinds"] = list(dict.fromkeys(args.kind))
        elif args.command == "fact":
            set_fact(data, state, args.name, args.value, ended=args.ended, mistake=args.mistake)
        elif args.command == "facts":
            for pair in args.pairs:
                name, _, value = pair.partition("=")
                set_fact(data, state, name, value, ended=args.ended, mistake=args.mistake)
        elif args.command == "questions":
            _, questions, _ = assess(data, state)
            for name in sorted(questions, key=lambda n: (-len(questions[n]), n)):
                print(f"{name}: {data['ask'].get(name, name.replace('_', ' '))}")
            print("Then: python3 mwid.py legal facts NAME=yes NAME=no staff=NUMBER ...")
            return 0
        elif args.command == "show":
            show_duty(data, at_home(data, find(data, args.duty)), state["duties"].get(args.duty, {}), state)
            return 0
        elif args.command == "latest":
            entry = latest(data, state, args.duty, args.searched, args.source, now=args.now, quote=args.quote, starts=args.starts, proposed=args.proposed)
            if entry.get("code_checked") is False:
                print("Recorded as read by you. Code could not open the page, so tell the founder that.")
            if entry.get("change"):
                print("\n".join([find(data, args.duty)["title"], *told(state["duties"][args.duty])]))
        elif args.command == "updates":
            show_updates(data, state)
            return 0
        elif args.command == "confirm":
            if not confirm(data, state, args.duty, args.quote, args.source, args.note)["code_checked"]:
                print("Recorded as read by you. Code could not open the page, so tell the founder that.")
        elif args.command == "skip":
            if not skip(data, state, args.duty, args.reason, args.quote, args.source)["code_checked"]:
                print("Recorded as read by you. Code could not open the page, so tell the founder that.")
        elif args.command == "done":
            done(data, state, args.duty, args.proof, args.check, args.expires)
        elif args.command == "draft":
            if not args.answers:
                print(f"Fill every field, then add --from: {template(data, args.document).relative_to(ROOT)}")
                return 0
            print(draft(data, args.document, json.loads(args.answers.read_text(encoding="utf-8"))).relative_to(ROOT))
            return 0
        save_state(state)
        if not state["kinds"]:
            print("First: python3 mwid.py legal kinds")
        rows, questions, _ = assess(data, state)
        if state["kinds"] and "before_change" in state:
            show_change(data, state.pop("before_change"), rows)
            save_state(state)
        show_path(data, rows, questions)
    except (ValueError, KeyError, OSError) as error:
        print(f"Not done: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
