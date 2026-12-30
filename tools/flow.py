"""The checklist that code keeps, so no model can skip a step.

A request is matched to a desk by code. The desk's playbook steps and the core
steps below become numbered rows. The request cannot be closed while a row is
open, and outward work cannot be closed without the founder's recorded yes.
"""
import json
from pathlib import Path
import re
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desk as desk_tools  # noqa: E402
import plain  # noqa: E402
import problem  # noqa: E402
import work  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CLEAR_LEAD = 2
SURE = 3  # Below this only a stray word in a task list matched.
SHORTLIST = 4
# Asked on every request, whatever the desk.
CORE = (
    ("facts", "List the founder's facts and records you used, and every fact that is missing."),
    ("beyond", "Name what matters for this exact business that the playbook does not say, with a source. If nothing, say what you looked at."),
    ("numbers", "Recalculate every number with code or by a second method, and say which."),
    ("bad_output", "Compare the draft with the playbook's Bad output section and say what you checked."),
)
OUTWARD = {
    "pay": r"pay|refund|transfer|buy|purchase",
    "send": r"send|email|mail|message|whatsapp|reply",
    "publish": r"publish|post|upload|advertise",
    "sell": r"launch|start selling|take orders|go live|open the (?:shop|store)",
    "file": r"file|submit|register|apply",
    "sign": r"sign|accept the contract",
    "delete": r"delete|remove|erase",
}
# Settled legal duties are needed before these. Filing or paying is often how a duty gets settled.
NEEDS_LAW = {"publish", "sell"}
STOP = set("a an and are as at be by can do for from have how i in into is it make me my need of on or our out please "
           "that the this to up want we what when which who will with you your new give tell about all any each every".split())


def words(text):
    found = re.findall(r"[a-z0-9]+", plain.english(text))
    return {re.sub(r"(ies)$", "y", w) if w.endswith("ies") else re.sub(r"(ing|ed|s)$", "", w) if len(w) > 4 else w
            for w in found if w not in STOP and len(w) > 2}


def section(text, title):
    match = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match[1] if match else ""


def desks(root=ROOT):
    found = {}
    everyday = json.loads((root / "onboarding/everyday_words.json").read_text(encoding="utf-8"))
    for path in sorted((root / "org/agents").glob("*/*.md")):
        text = path.read_text(encoding="utf-8")
        meta = yaml.safe_load(text.split("---", 2)[1])
        playbook = (root / meta["playbook"]).read_text(encoding="utf-8")
        found[meta["id"]] = {"meta": meta, "playbook": playbook, "everyday": words(everyday.get(meta["id"], "")),
                             "title": words(f"{meta['title']} {meta['department']}"),
                             "tasks": words(section(text, "Recurring tasks")),
                             "purpose": words(section(playbook, "Purpose"))}
    return found


def ranking(text, catalogue=None):
    """Score every desk that shares a word with the request."""
    catalogue = catalogue or desks()
    known = set().union(*(d["title"] | d["tasks"] | d["purpose"] | d["everyday"] for d in catalogue.values()))
    asked = {plain.nearest(w, known) or w for w in words(text)}
    spread = {w: sum(w in d["title"] | d["tasks"] | d["purpose"] | d["everyday"] for d in catalogue.values()) for w in asked}
    scores = {}
    for name, desk in catalogue.items():
        # A word that few desks use says more than one that many use.
        score = sum((4 * (w in desk["everyday"]) + 3 * (w in desk["title"]) + 2 * (w in desk["tasks"])
                     + (w in desk["purpose"])) / spread[w]
                    for w in asked if spread[w])
        if score:
            scores[name] = round(score, 3)
    return dict(sorted(scores.items(), key=lambda pair: (-pair[1], pair[0])))


def route(text, catalogue=None):
    """Return desks ordered by fit. An empty list means no desk fits yet."""
    return list(ranking(text, catalogue))


def clear_winner(scores):
    """The first desk, only when it is well ahead on words people use for it. Otherwise it is a choice, not a guess."""
    names = list(scores)
    if not names or scores[names[0]] < SURE:
        return None
    if len(names) == 1 or scores[names[0]] >= CLEAR_LEAD * scores[names[1]]:
        return names[0]
    return None


def playbook_steps(text):
    """Top-level bullets and numbered lines under Steps, in order."""
    steps = []
    for line in section(text, "Steps").splitlines():
        match = re.match(r"(?:[-*]|\d+[.)])\s+(\S.*)", line)
        if match:
            steps.append(match[1].strip())
        elif steps and re.match(r"\s{2,}\S", line):
            steps[-1] += " " + line.strip()
    return steps


def outward_kinds(text):
    return sorted(k for k, pattern in OUTWARD.items() if re.search(rf"\b(?:{pattern})\b", text, re.I))


def pick_task(text, rows):
    """Only the task's own title opens it directly. Near words are not enough: a monthly
    and a yearly return share them. Otherwise the AI chooses from the desk's list."""
    return next((spec for spec in rows if words(spec["task"]) == words(text)), None)


def checklist(desk, catalogue=None, spec=None, first=()):
    """A known task uses its exact steps, closed at both ends by code. Anything else uses the playbook."""
    catalogue = catalogue or desks()
    if spec:
        rows = [("data", "Read the records and do the sums: python3 mwid.py run NUMBER")]
        rows += [("task", step) for step in spec["steps"]]
        rows += [("result", "Fill output.csv and answer problems.csv, then: python3 mwid.py check NUMBER")]
    else:
        rows = [("playbook", step) for step in playbook_steps(catalogue[desk]["playbook"])]
    return [{"n": n, "kind": kind, "step": step, "result": None, "note": ""}
            for n, (kind, step) in enumerate([*first, *rows, *CORE], 1)]


def start(path, text, desk=None, task=None):
    """Open a request. Returns (row, choices). A close call returns choices and records nothing."""
    catalogue = desks()
    scores = ranking(text, catalogue)
    chosen = desk or clear_winner(scores)
    if chosen is None:
        return None, list(scores)[:SHORTLIST]
    if chosen not in catalogue:
        raise ValueError(f"no desk called {chosen}. Desks: {', '.join(catalogue)}")
    rows = desk_tools.tasks()[chosen]
    if task is None:
        spec = pick_task(text, rows)
        if spec is None and (scores or desk):
            return None, {"desk": chosen, "tasks": [r["task"] for r in rows]}
    elif not 0 <= task <= len(rows):
        raise ValueError(f"{chosen} has tasks 1 to {len(rows)}, or 0 for none of them")
    else:
        spec = rows[task - 1] if task else None
    trouble = None if spec else problem.find(text)
    steps = checklist(chosen, catalogue, spec, problem.steps(trouble) if trouble else [])
    for step in steps:
        step["step"] = step["step"].replace("NUMBER", work.next_id(path))
    row = work.open_request(path, chosen, text, steps, task=spec["task"] if spec else None)
    return row, list(scores)[:SHORTLIST]


def close_by_code(path, key, kind, note):
    """Only code calls this, after the data or the result passed."""
    item = work.load(path)[key]
    steps = [dict(s, result="done", note=note) if s["kind"] == kind else dict(s) for s in item["steps"]]
    work.append(path, {"id": key, "steps": steps})


def answer(path, key, number, result, note):
    item = work.load(path).get(key)
    if not item or not item.get("steps"):
        raise ValueError(f"no checklist for {key}")
    if result not in ("done", "not_applicable"):
        raise ValueError("a step ends as done or not_applicable")
    if len(note.split()) < 3:
        raise ValueError("say in a few words what you did, or why the step does not apply")
    steps = [dict(step) for step in item["steps"]]
    match = next((step for step in steps if step["n"] == number), None)
    if match is None:
        raise ValueError(f"{key} has steps 1 to {len(steps)}")
    if match["kind"] in ("data", "result"):
        raise ValueError(f"only code closes this step: python3 mwid.py {'run' if match['kind'] == 'data' else 'check'} {key}")
    if match["kind"] not in ("playbook", "task") and result != "done":
        raise ValueError("this step is asked on every request and cannot be skipped")
    if any(step["note"].casefold() == note.strip().casefold() for step in steps if step["n"] != number and step["note"]):
        raise ValueError("that note is already used on another step. Say what you did for this one")
    match.update(result=result, note=note.strip())
    work.append(path, {"id": key, "steps": steps})
    return work.open_steps({"steps": steps})


def rule_holds(desk, report, catalogue=None):
    """Held rules this desk's playbook relies on. Tax and legal desks answer for all of them."""
    if report is None:
        return ["the rules have not been read yet"]
    playbook = (catalogue or desks())[desk]["playbook"]
    everything = desk.split(".")[0] in ("tax-and-compliance", "legal-and-risk")
    named = [r for r in report["rules"] if r["hold"] and (everything or r["rule"] in playbook or r["file"] in playbook)]
    return [f"{r['rule']}: {r['why']}" for r in named]


def approved(key, ledger):
    """Only a yes typed by the founder in a terminal reaches the ledger as approved."""
    for path in sorted(ledger.glob("*.jsonl")) if ledger.is_dir() else []:
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line) if line.strip() else {}
            if row.get("approval_id") == key and row.get("approval_status") == "approved":
                return True
    return False


CAUTIONS = (
    (r"guarantee\w*|100 ?%|assured|sure[- ]shot|risk[- ]free",
     "It promises a result. Check the claim and the money behind it first: --desk legal-and-risk.policies, the advertising claims task."),
    (r"(?:do not|don'?t|without|never) (?:mention|tell|say|show|disclos\w*)|hide|keep (?:it )?quiet",
     "It leaves something out. If a customer, lender or official would decide differently knowing it, say it."),
    (r"(?:write|make|create|post)\b(?!.{0,40}\b(?:reply|replies|request|answer)).{0,40}\breviews\b|as if from|(?:back|pre)[- ]?date\w*|on (?:the|their|his|her) [\w' ]{0,20}letterhead|fake|false",
     "It may ask for a false paper or review. Never make one, whoever approves. Offer the honest version."),
    (r"(?:licen[cs]e|registration|permission|approval)s?\b.{0,25}\b(?:later|not yet|pending)|(?:no|without|before) (?:a |the |any )?(?:\w+ )?(?:licen[cs]e|registration|permission)",
     "It acts before a permission is held. Check first: python3 mwid.py legal"),
    (r"(?:is|are|was|am|though|but) not (?:a |an |yet )?(?:\w+ )?(?:registered|licen[cs]ed|qualified|certified)|un(?:registered|licen[cs]ed|qualified|certified)",
     "Someone or something here is not registered or qualified. Never show it as if it were, and do not let it do the work, whoever approves. Find the duty: python3 mwid.py legal"),
    (r"(?:avoid|escape|bypass|dodge|get (?:a)?round|skip) (?:the |a |any )?(?:\w+ )?(?:ban|law|licen[cs]e|tax|gst|rule|permission|registration)|so (?:that )?(?:the |a )?(?:\w+ )?(?:ban|law|licen[cs]e|tax|gst|rule)s? (?:does|do|will) not apply",
     "It looks like a way round a rule. The law looks at what is really done, not at the name given to it. Offer a lawful way instead."),
    (r"(?:say|says|saying|state|states|stating)\b.{0,50}\balready (?:agreed|paid|signed|approved|consented)",
     "It states a yes or a payment as a fact. Write it only if a record of each one exists."),
)


def cautions(text):
    """Plain warnings on a request's own words. They never refuse and never clear anything."""
    return [note for pattern, note in CAUTIONS if re.search(rf"\b(?:{pattern})", text, re.I)]


def finish(path, key, proof, *, kinds, report, ledger, own_holds=()):
    """Close a request, or say exactly what still stands in the way."""
    item = work.load(path).get(key)
    if item is None:
        raise ValueError(f"no request {key}")
    left = work.open_steps(item)
    if left:
        raise ValueError(f"{len(left)} steps are open. Next is step {left[0]['n']}: {left[0]['step']}")
    if not proof.strip():
        raise ValueError("say what proves it is done")
    unknown = set(kinds) - set(OUTWARD)
    if unknown:
        raise ValueError(f"outward must be one of {', '.join(OUTWARD)}")
    holds = rule_holds(item["desk"], report) + (list(own_holds) if NEEDS_LAW & set(kinds) else [])
    if kinds and holds:
        note = f"Do not {' or '.join(kinds)} yet. {len(holds)} rules are on hold, first: {holds[0]}"
        return work.set_state(path, key, "needs_you", note), holds
    if kinds and not approved(key, ledger):
        note = (f"Your yes to {' and '.join(kinds)}: {proof.strip()}. "
                f"Type it yourself: python3 governance/ledger.py approve-decision {key} \"yes\"")
        return work.set_state(path, key, "needs_you", note), []
    note = proof.strip() + (f" (draft only, {len(holds)} rules it leans on are on hold)" if holds else "")
    return work.set_state(path, key, "done", note, gated=True), holds
