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
import work  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FALLBACK = "strategy.direction"
CLEAR_LEAD = 2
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
    "publish": r"publish|post|launch|upload|go live",
    "file": r"file|submit|register|apply",
    "sign": r"sign|accept the contract",
    "delete": r"delete|remove|erase",
}
STOP = set("a an and are as at be by can do for from have how i in into is it make me my need of on or our out please "
           "that the this to up want we what when which who will with you your new give tell about all any each every".split())


def words(text):
    found = re.findall(r"[a-z0-9]+", text.casefold())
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
    asked = words(text)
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
    """The first desk, only when it is well ahead. A close call is a choice, not a guess."""
    names = list(scores)
    if not names:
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


def checklist(desk, catalogue=None):
    catalogue = catalogue or desks()
    rows = [("playbook", step) for step in playbook_steps(catalogue[desk]["playbook"])]
    return [{"n": n, "kind": kind, "step": step, "result": None, "note": ""}
            for n, (kind, step) in enumerate(rows + list(CORE), 1)]


def start(path, text, desk=None):
    catalogue = desks()
    scores = ranking(text, catalogue)
    chosen = desk or clear_winner(scores)
    if chosen is None and scores:
        return None, list(scores)[:SHORTLIST]
    chosen = chosen or FALLBACK
    if chosen not in catalogue:
        raise ValueError(f"no desk called {chosen}. Desks: {', '.join(catalogue)}")
    return work.open_request(path, chosen, text, checklist(chosen, catalogue)), list(scores)[:SHORTLIST]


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
    if match["kind"] != "playbook" and result != "done":
        raise ValueError("this step is asked on every request and cannot be skipped")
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
    holds = rule_holds(item["desk"], report) + (list(own_holds) if kinds else [])
    if kinds and holds:
        note = f"Do not {' or '.join(kinds)} yet. {len(holds)} rules are on hold, first: {holds[0]}"
        return work.set_state(path, key, "needs_you", note), holds
    if kinds and not approved(key, ledger):
        note = (f"Your yes to {' and '.join(kinds)}: {proof.strip()}. "
                f"Type it yourself: python3 governance/ledger.py approve-decision {key} \"yes\"")
        return work.set_state(path, key, "needs_you", note), []
    note = proof.strip() + (f" (draft only, {len(holds)} rules it leans on are on hold)" if holds else "")
    return work.set_state(path, key, "done", note, gated=True), holds
