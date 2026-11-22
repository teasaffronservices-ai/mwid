"""Print the next onboarding question from a local JSON state. Never calls a provider.
Usage: python3 tools/onboarding.py /path/to/state.json
State: {"answers": {"stage": "idea"}, "evidence": {}, "deferred": []}
Evidence fields contain {"value": ..., "source": ..., "confirmed": true}.
"""
from datetime import date, datetime
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = json.loads((ROOT / 'onboarding/questions.yaml').read_text())['questions']


def professional_tax_gate(state, today=None, *, stale_rules=None):
    """Return True for verified levy, False for verified non-levy, or None."""
    if not isinstance(state, str):
        return None
    primary, *locations = [value.strip().casefold() for value in state.split(",")]
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    try:
        rules = yaml.safe_load((ROOT / "rules/india/state.yaml").read_text())
        positive, negative = set(), set()
        for rule in rules or []:
            if not any(key in rule for key in ("screening_states", "non_levying_states")):
                continue
            if not rule.get("source"):
                continue
            checked = date.fromisoformat(str(rule["checked"]))
            due = date.fromisoformat(str(rule["next_check"]))
            if checked <= today and due < today and stale_rules is not None:
                locations_in_rule = rule.get("screening_states", []) + rule.get("non_levying_states", [])
                if primary in {value.casefold() for value in locations_in_rule}:
                    stale_rules.append(rule["rule"])
            if not checked <= today <= due:
                continue
            positive.update(value.casefold() for value in rule.get("screening_states", []))
            negative.update(value.casefold() for value in rule.get("non_levying_states", []))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, yaml.YAMLError):
        return None

    if any(location in positive | negative for location in locations):
        return None
    if primary in positive and primary not in negative:
        return True
    if primary in negative and primary not in positive:
        return False
    return None


def next_question(state):
    answers = dict(state.get('answers', {}))
    evidence = state.get('evidence', {})
    deferred = set(state.get('deferred', []))
    selectors = {dependency for question in QUESTIONS for dependency in question["when"]}
    status = {}
    unresolved = {}
    question = None
    stale_rules = []
    for q in QUESTIONS:
        key = q["id"]
        blockers = set()
        applicable = True
        for dependency, allowed in q["when"].items():
            dependency_status = status[dependency]
            if dependency_status == "inactive":
                applicable = False
            elif dependency_status == "blocked":
                blockers.update(unresolved[dependency])
            elif dependency_status == "pending":
                applicable = False
            elif "*" not in allowed and answers[dependency] not in allowed:
                applicable = False
        if not applicable:
            status[key] = "inactive"
            continue
        if key == "professional_tax" and not blockers:
            gate = professional_tax_gate(answers.get("state"), stale_rules=stale_rules)
            if gate is False:
                status[key] = "inactive"
                continue
            if gate is None:
                blockers.add("state_rule_verification")
        if key in deferred:
            blockers.add(key)
        if blockers:
            status[key] = "blocked"
            unresolved[key] = sorted(blockers)
            continue

        value = answers.get(key)
        # The previously free-text country field commonly used title case.
        if key == "country" and isinstance(value, str):
            value = value.strip().lower()
            answers[key] = value
        choices = q["choices"]
        invalid = bool(choices and key in answers and value not in choices)
        if value not in (None, "") and not invalid:
            status[key] = "answered"
            continue
        known = evidence.get(key, {})
        if (not invalid and q["section"] != "access" and key not in selectors
                and not choices and known.get("confirmed") is True and known.get("source")
                and known.get("value") not in (None, "")):
            status[key] = "answered"
            continue
        status[key] = "pending"
        if question is None:
            question = dict(q)
            if invalid:
                question["issue"] = "Unexpected answer. Clarify the offered choices without guessing; defer if unavailable."

    if unresolved:
        entries = [
            {"id": key, "blocked_by": blockers}
            for key, blockers in unresolved.items()
        ]
        if stale_rules:
            for entry in entries:
                if entry["id"] == "professional_tax" and "state_rule_verification" in entry["blocked_by"]:
                    entry["stale_rules"] = sorted(set(stale_rules))
        if question is None:
            return {"complete": True, "unresolved": entries}
        question["unresolved"] = entries
    return question


if __name__ == '__main__':
    state = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {}
    print(json.dumps(next_question(state), ensure_ascii=False, indent=2))
