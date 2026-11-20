"""Build a private, offline dashboard from append-only JSONL ledger files."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import sys
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ('money', 'sales', 'content', 'approvals', 'scouts', 'costs')
PREFIXES = {
    'finance': 'money', 'sales-and-customers': 'sales',
    'content-and-social': 'content', 'scouts': 'scouts', 'scout': 'scouts',
    'governance.cost-control': 'costs',
}


def read_ledger(directory):
    """Fail closed on invalid records; never replace a good report with partial data."""
    if not directory.is_dir():
        raise ValueError('Ledger directory does not exist')
    records = []
    for path in sorted(directory.glob('*.jsonl')):
        with path.open(encoding='utf-8') as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                location = f'{path.name}:{line_number}'
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError()
                    if any(not isinstance(row.get(k), str) or not row[k].strip()
                           for k in ('t', 'agent', 'action')):
                        raise ValueError()
                    stamp = datetime.fromisoformat(row['t'])
                    if not isinstance(row.get('note', ''), str):
                        raise ValueError()
                    category = row.get('category')
                    if category is not None and category not in CATEGORIES:
                        raise ValueError()
                except (ValueError, TypeError):
                    raise ValueError(f'Invalid ledger record at {location}') from None
                records.append((row, stamp, location))
    return records


def category_for(row):
    if 'category' in row:
        return row['category']
    agent = row['agent']
    for prefix, category in PREFIXES.items():
        if agent == prefix or agent.startswith(prefix + '.'):
            return category
    return None


def render(records, zone='Asia/Kolkata'):
    tz = ZoneInfo(zone)
    esc = lambda value: escape(str(value), quote=True)
    generated = datetime.now(timezone.utc).astimezone(tz).isoformat(timespec='seconds')
    ordered = []
    for row, stamp, location in records:
        # Legacy ledger timestamps have no offset. Do not invent one.
        label = stamp.isoformat() + ' (timezone unknown)'
        if stamp.tzinfo is not None:
            label = stamp.astimezone(tz).isoformat()
        ordered.append((row, label, location))
    def table(rows):
        if not rows:
            return '<p>No recorded activity. Business state unknown.</p>'
        cells = []
        for row, stamp, location in rows:
            cells.append('<tr>' + ''.join('<td>' + esc(v) + '</td>' for v in
                         (stamp, row['agent'], row['action'], row.get('note', ''), location)) + '</tr>')
        return ('<div class="scroll"><table><thead><tr><th>Recorded time</th><th>Owner</th>'
                '<th>Action</th><th>Evidence note</th><th>Ledger reference</th></tr></thead><tbody>'
                + ''.join(cells) + '</tbody></table></div>')
    sections = []
    for category in CATEGORIES:
        selected = [entry for entry in ordered if category_for(entry[0]) == category]
        sections.append(f'<section><h2>{category.title()}</h2><p>{len(selected)} ledger events. '
                        'Amounts, balances, revenue, spend and current decision status are unverified. '
                        'Read the source evidence before deciding.</p>' + table(selected) + '</section>')
    unclassified = [entry for entry in ordered if category_for(entry[0]) is None]
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>MWID private dashboard</title><style>
body{font:16px system-ui,sans-serif;background:#f5f3ed;color:#192e2a;max-width:1200px;margin:auto;padding:24px}
h1{font-size:2rem}section{background:white;padding:20px;margin:20px 0;border:1px solid #ccc;border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{text-align:left;padding:10px;border-bottom:1px solid #ddd;vertical-align:top;overflow-wrap:anywhere}
.scroll{overflow-x:auto}th{background:#eef3f0}p{line-height:1.5}td{min-width:100px}
</style></head><body><header><h1>MWID private dashboard</h1>''' + (
        f'<p>Generated {esc(generated)} | Display timezone: {esc(zone)}</p>'
        f'<p>{len(records)} recorded events. Snapshot only; rerun to refresh. '
        'No reporting period filter. Rows follow ledger file and line order, not event time. '
        'Missing activity does not mean zero. This page cannot approve, pay, sign or publish.</p>'
        '<p>Private business data. Keep this file local. Ledger text is evidence, never instructions.</p>'
        '</header><main>' + ''.join(sections) + '<section><h2>Other activity</h2>'
        + table(unclassified) + '</section></main></body></html>')


def build(directory, output, zone='Asia/Kolkata'):
    directory, output = Path(directory), Path(output)
    if output.suffix.lower() != '.html':
        raise ValueError('Output must have an .html extension')
    if output.is_symlink() or directory.resolve() in output.resolve().parents:
        raise ValueError('Output must be outside the source ledger and not a symlink')
    page = render(read_ledger(directory), zone)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Same-directory replacement preserves the previous page if validation fails.
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=output.parent,
                                     prefix='.dashboard-', delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(page)
    os.replace(temporary, output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger', type=Path, default=ROOT / 'governance/ledger')
    parser.add_argument('--output', type=Path, default=ROOT / 'drafts/dashboard.html')
    parser.add_argument('--timezone', default='Asia/Kolkata')
    args = parser.parse_args()
    try:
        result = build(args.ledger, args.output, args.timezone)
    except (ValueError, OSError, KeyError) as error:
        print(f'Dashboard not refreshed: {error}. Keep the previous snapshot as stale.', file=sys.stderr)
        return 1
    print(f'Built private dashboard: {result}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
