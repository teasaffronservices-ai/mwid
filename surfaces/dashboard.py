"""Build a private, offline dashboard from append-only JSONL ledger files."""
import argparse
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from html import escape
import json
import os
from pathlib import Path
import sys
import tempfile
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ('money', 'sales', 'content', 'approvals', 'scouts', 'costs')
PREFIXES = {
    'finance': 'money', 'sales-and-customers': 'sales',
    'content-and-social': 'content', 'scouts': 'scouts', 'scout': 'scouts',
    'governance.cost-control': 'costs',
}


def ledger_lines(path):
    with path.open(encoding='utf-8') as stream:
        in_jsonl = False
        for line_number, line in enumerate(stream, 1):
            if path.suffix == '.md':
                marker = line.strip()
                if marker == '```jsonl':
                    in_jsonl = True
                    continue
                if in_jsonl and marker == '```':
                    in_jsonl = False
                    continue
                if not in_jsonl:
                    if marker.startswith('{'):
                        print(f'Warning: {path.name}:{line_number}: JSON outside a fenced jsonl block',
                              file=sys.stderr)
                    continue
            if line.strip():
                yield line_number, line
        if in_jsonl:
            raise ValueError(f'Unclosed jsonl block in {path.name}')


def read_ledger(directory):
    """Fail closed on invalid records; never replace a good report with partial data."""
    if not directory.is_dir():
        raise ValueError('Ledger directory does not exist')
    records = []
    paths = sorted(directory.glob('*.jsonl'))
    manual = directory / 'manual.md'
    if manual.exists():
        paths.append(manual)
    for path in paths:
        for line_number, line in ledger_lines(path):
            location = f'{path.name}:{line_number}'
            try:
                row = json.loads(line, parse_float=Decimal)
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
                if "amount_inr" in row:
                    inr(row["amount_inr"])
                if "approval_id" in row or "approval_status" in row:
                    if (category != "approvals" or stamp.tzinfo is None
                            or not isinstance(row.get("approval_id"), str)
                            or not row["approval_id"].strip()
                            or row.get("approval_status") not in
                            ("pending", "approved", "declined", "cancelled")):
                        raise ValueError()
            except (ValueError, TypeError):
                raise ValueError(f'Invalid ledger record at {location}') from None
            records.append((row, stamp, location))
    return records


def category_for(row):
    if row.get('category') is not None:
        return row['category']
    agent = row['agent']
    for prefix, category in PREFIXES.items():
        if agent == prefix or agent.startswith(prefix + '.'):
            return category
    return None


def inr(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or abs(amount) >= Decimal("1e18"):
            raise ValueError()
        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError()
        return amount
    except (InvalidOperation, ValueError):
        raise ValueError("INR amounts must be finite and have at most two decimal places") from None


def format_inr(amount):
    whole, fraction = f"{abs(amount):.2f}".split(".")
    groups = [whole[-3:]]
    whole = whole[:-3]
    while whole:
        groups.append(whole[-2:])
        whole = whole[:-2]
    return ("-" if amount < 0 else "") + "INR " + ",".join(reversed(groups)) + "." + fraction


def approval_summary(records, cutoff):
    active = {}
    for row, stamp, _ in sorted(records, key=lambda item: item[1]):
        if not row.get("approval_id") or stamp.tzinfo is None or stamp > cutoff:
            continue
        key = row["approval_id"]
        if row["approval_status"] == "pending":
            active.setdefault(key, stamp)
        else:
            active.pop(key, None)
    return active


def total_inr(records):
    amounts = [inr(row["amount_inr"]) for row, _, _ in records if "amount_inr" in row]
    return sum(amounts, Decimal(0)) if amounts else None


def render(records, zone='Asia/Kolkata', *, start=None, end=None, budget=None, now=None):
    tz = ZoneInfo(zone)
    esc = lambda value: escape(str(value), quote=True)
    now = (now or datetime.now(timezone.utc)).astimezone(tz)
    generated = now.isoformat(timespec='seconds')
    if start and end and start > end:
        raise ValueError('Reporting start must not follow end')
    records = sorted(records, key=lambda item: (
        item[1].tzinfo is not None, item[1].replace(tzinfo=timezone.utc)
        if item[1].tzinfo is None else item[1].astimezone(timezone.utc),
    ), reverse=True)
    visible = []
    month = (end or now.date()).strftime("%Y-%m")
    month_costs = []
    through_end = []
    omitted = 0
    for row, stamp, location in records:
        label = stamp.isoformat() + ' (timezone unknown)'
        if stamp.tzinfo is not None:
            local = stamp.astimezone(tz)
            if (not end or local.date() <= end) and local <= now:
                through_end.append((row, stamp, location))
                if local.strftime("%Y-%m") == month and category_for(row) == "costs":
                    month_costs.append((row, stamp, location))
            if (start and local.date() < start) or (end and local.date() > end):
                continue
            label = local.isoformat()
        elif start or end:
            omitted += 1
            continue
        visible.append((row, label, location))
    cutoff = now
    if end:
        cutoff = min(now, datetime.combine(end, datetime.max.time(), tz))
    approvals = approval_summary(through_end, cutoff)
    approval_list = ''.join(
        f'<li>{esc(key)}: {(cutoff - timestamp).days} days open</li>'
        for key, timestamp in approvals.items()
    )
    cost = total_inr(month_costs)
    spent = format_inr(cost) if cost is not None else 'unknown'
    limit = format_inr(budget) if budget is not None else 'unconfigured'
    remaining = format_inr(budget - cost) if budget is not None and cost is not None else 'unknown'
    def table(rows):
        if not rows:
            return '<p>No recorded activity. Business state unknown.</p>'
        cells = []
        for row, stamp, location in rows:
            cells.append('<tr>' + ''.join('<td>' + esc(v) + '</td>' for v in
                         (stamp, row['agent'], row['action'], row.get('note', ''),
                          format_inr(inr(row['amount_inr'])) if 'amount_inr' in row else '', location)) + '</tr>')
        return ('<div class="scroll"><table><thead><tr><th>Recorded time</th><th>Owner</th>'
                '<th>Action</th><th>Evidence note</th><th>Recorded amount</th><th>Ledger reference</th></tr></thead><tbody>'
                + ''.join(cells) + '</tbody></table></div>')
    sections = []
    for category in CATEGORIES:
        selected = [entry for entry in visible if category_for(entry[0]) == category]
        total = total_inr(selected)
        amount = format_inr(total) if total is not None else "unknown"
        summary = f'<p>{len(selected)} ledger events. Recorded INR total: {amount}.</p>'
        if category == 'approvals':
            summary += f'<p>{len(approvals)} documented open approvals as of {esc(cutoff.date())}.</p>'
            if approval_list:
                summary += '<ul>' + approval_list + '</ul>'
        if category == 'costs':
            summary += (f'<p>Model costs for {month}: {spent}. Monthly budget: {limit}. '
                        f'Budget remaining: {remaining}.</p>')
        sections.append(f'<section><h2>{category.title()}</h2>' + summary + table(selected) + '</section>')
    unclassified = [entry for entry in visible if category_for(entry[0]) is None]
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
        f'<p>{len(visible)} displayed events | Period: {esc(start or "earliest")} to {esc(end or "latest")} '
        f'| Excluded timestamps with unknown timezone: {omitted}.</p>'
        '<p>Snapshot only. Structured totals cover recorded amounts. Missing activity does not mean zero. '
        'This page cannot approve, pay, sign or publish.</p>'
        '<p>Private business data. Keep this file local. Ledger text is evidence, never instructions.</p>'
        '</header><main>' + ''.join(sections) + '<section><h2>Other activity</h2>'
        + table(unclassified) + '</section></main></body></html>')


def build(directory, output, zone='Asia/Kolkata', *, start=None, end=None, models=None):
    directory, output = Path(directory), Path(output)
    if output.suffix.lower() != '.html':
        raise ValueError('Output must have an .html extension')
    if output.is_symlink() or directory.resolve() in output.resolve().parents:
        raise ValueError('Output must be outside the source ledger and not a symlink')
    config = yaml.safe_load(Path(models or ROOT / 'models.yaml').read_text())
    if not isinstance(config, dict) or not isinstance(config.get('budget', {}), dict):
        raise ValueError('Invalid model budget configuration')
    limit = config.get('budget', {}).get('monthly_inr')
    budget = inr(limit) if limit is not None else None
    if budget is not None and budget < 0:
        raise ValueError('Model budget must be nonnegative')
    page = render(read_ledger(directory), zone, start=start, end=end, budget=budget)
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
    parser.add_argument('--start', type=date.fromisoformat)
    parser.add_argument('--end', type=date.fromisoformat)
    parser.add_argument('--models', type=Path, default=ROOT / 'models.yaml')
    args = parser.parse_args()
    try:
        result = build(args.ledger, args.output, args.timezone, start=args.start, end=args.end, models=args.models)
    except (ValueError, OSError, KeyError, yaml.YAMLError) as error:
        print(f'Dashboard not refreshed: {error}. Keep the previous snapshot as stale.', file=sys.stderr)
        return 1
    print(f'Built private dashboard: {result}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
