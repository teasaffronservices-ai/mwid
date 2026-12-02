"""Re-fetch due public rule sources into private review evidence, never renew law."""
import argparse
from datetime import date
import hashlib
import sqlite3
import http.client
import json
from pathlib import Path
import sys
from urllib.request import HTTPRedirectHandler, build_opener

import yaml

try:
    from tools.rule_validation import expiry_cluster_rules, india_today, source_error, validate_rules
except ModuleNotFoundError:
    from rule_validation import expiry_cluster_rules, india_today, source_error, validate_rules

ROOT = Path(__file__).resolve().parents[1]
LEAD_DAYS = 7  # BUILD_BOARD.md [rule-expiry-cliff], checked 2026-11-22.
MAX_BYTES = 4 * 1024 * 1024
TIMEOUT_SECONDS = 15


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, *args):
        return None


def fetch_source(url):
    # Redirects need a separate authority review, even from an official host.
    with build_opener(NoRedirect()).open(url, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(MAX_BYTES + 1)
        status = response.status
        content_type = response.headers.get('Content-Type', '')
    if status != 200 or not body or len(body) > MAX_BYTES:
        raise ValueError('unexpected status, empty response or response size limit')
    return {'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body),
            'content_type': content_type, 'http_status': status}


def recheck(root, state_dir, today=None, fetch=fetch_source):
    state_dir.mkdir(parents=True, exist_ok=True)
    # Standalone chats and the scheduled runner share one local evidence lock.
    connection = sqlite3.connect(state_dir / 'rule-review-lock.sqlite3', timeout=35)
    try:
        with connection:
            connection.execute('BEGIN IMMEDIATE')
            return _recheck(root, state_dir, today, fetch)
    finally:
        connection.close()


def _recheck(root, state_dir, today=None, fetch=fetch_source):
    today = today or india_today()
    state_dir.mkdir(parents=True, exist_ok=True)
    target = state_dir / 'rule-review.json'
    previous = json.loads(target.read_text()) if target.exists() else {'observations': {}}
    observations = previous['observations']
    queue, failures, documents = [], [], []
    for path in sorted((root / 'rules/india').rglob('*.yaml')):
        text = path.read_text()
        filename = path.relative_to(root).as_posix()
        documents.append((filename, text))
        errors, _ = validate_rules(text, filename, today)
        if errors:
            raise ValueError('; '.join(errors))
        for rule in yaml.safe_load(text):
            due = date.fromisoformat(str(rule['next_check']))
            if (due - today).days > LEAD_DAYS:
                continue
            url = rule['source']
            key = hashlib.sha256(url.encode()).hexdigest()
            old = observations.get(key, {})
            observation = old
            if old.get('fetched') != str(today) or old.get('status') != 'fetched':
                try:
                    # Secondary evidence is not promoted by an automated fetch.
                    if rule.get('source_kind', 'primary') != 'primary' or source_error(rule):
                        raise ValueError('primary authority review required')
                    observation = dict(fetch(url), source=url, fetched=str(today), status='fetched')
                    observation['changed'] = (old.get('sha256') != observation['sha256']
                                              if old.get('sha256') else None)
                except (OSError, ValueError, http.client.HTTPException) as exc:
                    observation = {'source': url, 'fetched': str(today), 'status': 'failed',
                                   'issue': type(exc).__name__, 'last_success':
                                   old if old.get('status') == 'fetched' else old.get('last_success')}
                    failures.append(rule['rule'])
                observations[key] = observation
            queue.append({'rule': rule['rule'], 'file': filename,
                          'next_check': str(rule['next_check']), 'source': url,
                          'owner': 'tax-and-compliance.registrations-and-licences',
                          'observation': observation,
                          'review_status': 'held' if due < today else 'due',
                          'action': ('Hold reliance pending human verification of operative text'
                                     if due < today else 'Human review of operative text required')})
    report = {'date': str(today), 'observations': observations, 'review_queue': queue,
              'expiry_cluster_rules': expiry_cluster_rules(documents, today),
              'failed_rules': failures, 'legal_verification': False}
    # Same-directory replacement keeps the last report intact on write failure.
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(report, indent=2) + '\n')
    temporary.replace(target)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, default=ROOT / 'scouts/state')
    parser.add_argument("--report-source-outages", action="store_true",
                        help="report fetch failures in JSON without failing the process")
    args = parser.parse_args()
    try:
        result = recheck(ROOT, args.state_dir)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, yaml.YAMLError):
        print('rule recheck: registry or state invalid; retain existing evidence', file=sys.stderr)
        return 1
    print(json.dumps({'queued_rules': len(result['review_queue']),
                      'held_rules': [entry['rule'] for entry in result['review_queue']
                                     if entry.get('review_status') == 'held'],
                      'expiry_cluster_rules': result['expiry_cluster_rules'],
                      'failed_rules': result['failed_rules'], 'legal_verification': False}))
    return int(bool(result['failed_rules']) and not args.report_source_outages)


if __name__ == '__main__':
    sys.exit(main())
