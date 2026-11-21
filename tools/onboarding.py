"""Print the next onboarding question from a local JSON state. Never calls a provider.
Usage: python3 tools/onboarding.py /path/to/state.json
State: {"answers": {"stage": "idea"}, "evidence": {}, "deferred": []}
Evidence fields contain {"value": ..., "source": ..., "confirmed": true}.
"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = json.loads((ROOT / 'onboarding/questions.yaml').read_text())['questions']


def next_question(state):
    answers = dict(state.get('answers', {}))
    evidence = state.get('evidence', {})
    deferred = set(state.get('deferred', []))
    selectors = {dependency for question in QUESTIONS for dependency in question["when"]}
    status = {}
    unresolved = {}
    question = None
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
            elif "*" not in allowed:
                value = answers[dependency]
                if dependency == "state" and isinstance(value, str):
                    value = value.split(",", 1)[0].strip().casefold()
                    allowed = [entry.casefold() for entry in allowed]
                if value not in allowed:
                    applicable = False
        if not applicable:
            status[key] = "inactive"
            continue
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
        if question is None:
            return {"complete": True, "unresolved": entries}
        question["unresolved"] = entries
    return question


if __name__ == '__main__':
    state = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {}
    print(json.dumps(next_question(state), ensure_ascii=False, indent=2))
