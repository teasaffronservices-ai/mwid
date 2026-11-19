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
    for q in QUESTIONS:
        key = q['id']
        if key in deferred:
            continue
        if any(answers.get(k) not in allowed for k, allowed in q['when'].items()):
            continue
        if key in answers:
            value = answers[key]
            if q['choices'] and value not in q['choices']:
                return dict(q, issue='Unexpected answer. Clarify the offered choices without guessing; defer if unavailable.')
            if value not in (None, ''):
                continue
        # Access and branch selectors always require founder confirmation.
        known = evidence.get(key, {})
        if q['section'] != 'access' and not q['choices'] and known.get('confirmed') is True and known.get('source') and known.get('value') not in (None, ''):
            continue
        return q
    return None


if __name__ == '__main__':
    state = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {}
    print(json.dumps(next_question(state), ensure_ascii=False, indent=2))
