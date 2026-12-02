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
try:
    from tools.rule_validation import source_error
except ModuleNotFoundError:
    from rule_validation import source_error
ROOT = Path(__file__).resolve().parents[1]
STATE_RULES = ROOT / "rules/india/state.yaml"
QUESTIONS = json.loads((ROOT / 'onboarding/questions.yaml').read_text())['questions']


def professional_tax_status(state, today=None, period=None):
    """Return a screening decision with named Tax verification evidence."""
    result = {"decision": None, "rules": [], "issues": []}
    if not isinstance(state, str):
        result["issues"].append({"issue": "missing location"})
        return result
    primary, *locations = [value.strip().casefold() for value in state.split(",")]
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    period = period or today
    try:
        rules = yaml.safe_load(STATE_RULES.read_text())
        if not isinstance(rules, list) or not rules:
            raise ValueError("missing registry")
        known, decisions = set(), set()
        for rule in rules:
            groups = {key: rule.get(key, []) for key in
                      ("screening_states", "non_levying_states", "local_body_states", "unresolved_states")}
            for values in groups.values():
                if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                    raise ValueError("invalid jurisdiction list")
                known.update(value.casefold() for value in values)
            matched = [key for key, values in groups.items()
                       if primary in {value.casefold() for value in values}]
            if not matched:
                continue
            name = rule["rule"]
            result["rules"].append(name)
            issue = {"rule": name, "source": rule.get("source"),
                     "next_check": str(rule["next_check"])}
            checked = date.fromisoformat(str(rule["checked"]))
            due = date.fromisoformat(str(rule["next_check"]))
            effective = date.fromisoformat(str(rule.get("effective_from", date.min)))
            if source_error(rule) or rule.get("source_kind", "primary") != "primary":
                issue["issue"] = "primary authority required"
            elif checked > today:
                issue["issue"] = "verification date is in the future"
            elif due < today:
                issue["issue"] = "expired"
            elif period < effective:
                issue["issue"] = "period precedes effective date"
            elif "unresolved_states" in matched or len(matched) != 1:
                issue["issue"] = "scope unresolved or conflicting"
            else:
                decisions.add({"screening_states": True, "non_levying_states": False,
                               "local_body_states": "local_body_evidence"}[matched[0]])
                continue
            result["issues"].append(issue)
        if any(location in known for location in locations):
            result["issues"].append({"issue": "multiple jurisdictions"})
        if not result["rules"]:
            result["issues"].append({"issue": "no matching verified rule"})
        elif not result["issues"] and len(decisions) == 1:
            result["decision"] = decisions.pop()
        elif not result["issues"]:
            result["issues"].append({"issue": "conflicting coverage"})
    except (OSError, ValueError, KeyError, TypeError, AttributeError, yaml.YAMLError):
        result["decision"] = None
        result["issues"].append({"issue": "registry unreadable or malformed"})
    result["rules"] = sorted(set(result["rules"]))
    return result


def professional_tax_gate(state, today=None, period=None, *, stale_rules=None, issues=None):
    """Return an evidence routing decision, a skip, or an unresolved hold."""
    result = professional_tax_status(state, today, period)
    if stale_rules is not None:
        stale_rules.extend(issue["rule"] for issue in result["issues"]
                           if issue["issue"] == "expired")
    if issues is not None:
        issues.extend(result["issues"])
    return result["decision"]


def next_question(state, *, today=None):
    answers = dict(state.get('answers', {}))
    evidence = state.get('evidence', {})
    deferred = set(state.get('deferred', []))
    selectors = {dependency for question in QUESTIONS for dependency in question["when"]}
    status = {}
    unresolved = {}
    question = None
    stale_rules = []
    verification_issues = []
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
            verification = professional_tax_status(answers.get("state"), today=today)
            gate = verification["decision"]
            verification_issues = verification["issues"]
            stale_rules = [issue["rule"] for issue in verification_issues
                           if issue["issue"] == "expired"]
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
            if key == "professional_tax" and gate == "local_body_evidence":
                question["jurisdiction_scope"] = "local_body_evidence"
                question["prompt"] = ("Which municipality, cantonment or other local body covers the workplace? "
                                      "Share any profession tax notice or registration for that location.")
            if invalid:
                question["issue"] = "Unexpected answer. Clarify the offered choices without guessing; defer if unavailable."

    if unresolved:
        entries = [
            {"id": key, "blocked_by": blockers}
            for key, blockers in unresolved.items()
        ]
        for entry in entries:
            if entry["id"] == "professional_tax" and "state_rule_verification" in entry["blocked_by"]:
                entry["owner"] = "tax-and-compliance.registrations-and-licences"
                entry["verification"] = verification
                if stale_rules:
                    entry["stale_rules"] = sorted(set(stale_rules))
                    entry["runbook"] = "docs/RULE_RENEWAL.md"  # who renews an overdue rule and what to tell the founder meanwhile
        if question is None:
            return {"complete": True, "unresolved": entries}
        question["unresolved"] = entries
    return question


if __name__ == '__main__':
    state = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {}
    print(json.dumps(next_question(state), ensure_ascii=False, indent=2))
