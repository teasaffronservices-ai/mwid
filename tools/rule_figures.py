"""Fetch each rule source, run tools/figure_match.py and print what matched.
Read-only: never edits a rule. A human still reads amendments (docs/RULE_RENEWAL.md)."""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import re
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure_match import match_report

ROOT = Path(__file__).resolve().parents[1]


def fetch_text(url):
    """Return (http_status, text). Status 0 means no response. Redirects are followed for reading only."""
    with tempfile.NamedTemporaryFile() as tmp:
        proc = subprocess.run(['curl', '-sL', '-m', '25', '-o', tmp.name, '-w', '%{http_code}|%{content_type}', url],
                              capture_output=True, text=True)
        code, _, ctype = (proc.stdout or '0|').partition('|')
        status = int(code) if code.isdigit() else 0
        body = Path(tmp.name).read_bytes()
    if status != 200 or not body:
        return status, ''
    if body[:4] == b'%PDF':
        out = subprocess.run(['pdftotext', '-layout', '-', '-'], input=body, capture_output=True)
        return status, out.stdout.decode('utf-8', 'replace')
    text = re.sub(r'<(script|style).*?</\1>', ' ', body.decode('utf-8', 'replace'), flags=re.S | re.I)
    return status, re.sub(r'<[^>]+>', ' ', text)


def main(root=ROOT, fetch=fetch_text):
    from concurrent.futures import ThreadPoolExecutor
    rules = [(path.name, rule) for path in sorted((root / 'rules/india').glob('*.yaml'))
             for rule in yaml.safe_load(path.read_text())]
    sources = sorted({r['source'] for _, r in rules})  # one list, zipped with its own map, so a source never gets another's text
    with ThreadPoolExecutor(8) as pool:
        fetched = dict(zip(sources, pool.map(fetch, sources)))
    report = []
    for name, rule in rules:
        status, text = fetched[rule['source']]
        matched, missing = match_report(rule['value'], text) if text else ([], [])
        report.append({'file': name, 'rule': rule['rule'], 'http': status, 'matched': matched, 'missing': missing})
    return report


def runbook_rows(report, root=ROOT):
    """Markdown rows for docs/RULE_RENEWAL.md: every rule without confirmed_by, with the HTTP status from this run.
    Paste the output over the table; never type the HTTP column by hand."""
    rules = {(path.name, r['rule']): r for path in sorted((root / 'rules/india').glob('*.yaml'))
             for r in yaml.safe_load(path.read_text())}
    rows = []
    for item in report:
        rule = rules[(item['file'], item['rule'])]
        if rule.get('confirmed_by'):
            continue
        s = item['http']
        if s == 200:
            why = '200 but not confirmed; read the source and the amendments by hand'
        elif s == 404:
            why = '404, source moved; find a current official source'
        else:
            why = 'no HTTP 200 from the cloud runner (%s); open from a machine with open internet' % (s or 'no response')
        rows.append('| %s | %s | %s | %s | %s |' % (item['file'], item['rule'], s, why, rule['source']))
    return rows


if __name__ == '__main__':
    report = main()
    if '--runbook' in sys.argv:
        print('\n'.join(runbook_rows(report)))
    else:
        json.dump(report, sys.stdout, indent=1)
