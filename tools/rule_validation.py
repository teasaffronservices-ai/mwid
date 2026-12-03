"""Validate each sourced rule independently, including typed YAML dates."""
import datetime
import re
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
import yaml
import unicodedata


RULE_RECHECK_LEAD_DAYS = 7


def rule_name_key(name):
    """Ignore cosmetic Unicode, case and spacing differences, not legal scope."""
    return ' '.join(unicodedata.normalize('NFKC', str(name)).casefold().split())


MAX_SHARED_NEXT_CHECK = 1 / 3  # BUILD_BOARD.md [rule-renewal-2026-12], 2026-11-25.
WINDOW_DAYS = 7  # reviewer ask 2026-11-26: a window, not one date, so adjacent days cannot hide a cliff.
CONFIRMED_BY = ('figure-match', 'builder-read', 'person')  # schemas/rule.md: only a rule with one of these counts as re-verified.
RUNBOOK = 'docs/RULE_RENEWAL.md'


def runbook_rows(text):
    for line in text.splitlines():
        if line.startswith('|'):
            cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
            if cells and cells[0].endswith('.yaml'):
                yield cells


def rule_runbook_errors(documents, text):
    expected = {}
    for filename, document in documents:
        if not filename.startswith('rules/india/'):
            continue
        try:
            blocks = yaml.safe_load(document)
        except yaml.YAMLError:
            continue
        for block in blocks if isinstance(blocks, list) else []:
            if isinstance(block, dict) and isinstance(block.get('rule'), str) and not block.get('confirmed_by'):
                expected[(filename.rsplit('/', 1)[-1], block['rule'])] = block.get('source')
    seen = set()
    errors = []
    for cells in runbook_rows(text):
        if len(cells) != 5 or not cells[2].isascii() or not cells[2].isdigit():
            errors.append(f'{RUNBOOK}: malformed rule row for {cells[0]}')
            continue
        filename, rule, _, _, source = cells
        key = filename, rule
        if key in seen:
            errors.append(f'{RUNBOOK}: duplicate row for {filename}: {rule}')
        seen.add(key)
        if key not in expected:
            errors.append(f'{RUNBOOK}: unexpected row for {filename}: {rule}')
        elif source != expected[key]:
            errors.append(f'{RUNBOOK}: source mismatch for {filename}: {rule}')
    errors.extend(f'{RUNBOOK}: missing row for {filename}: {rule}' for filename, rule in sorted(expected.keys() - seen))
    return errors


def unreachable_rules_from_runbook(text):
    """Return rules whose validated runbook rows record a non-200 result."""
    return {rule_name_key(cells[1]) for cells in runbook_rows(text)
            if len(cells) == 5 and cells[2].isascii() and cells[2].isdigit() and int(cells[2]) != 200}


def next_check_concentration_errors(documents, unreachable=()):
    """Fail when more than a third of all rules, except those recorded unreachable, fall due inside any 7-day span.
    Confirmed or not makes no difference: an unconfirmed rule on a reachable source counts."""
    skip = {rule_name_key(n) for n in unreachable}
    dues = []
    for _, text in documents:
        try:
            blocks = yaml.safe_load(text)
        except yaml.YAMLError:
            continue
        for block in blocks if isinstance(blocks, list) else []:
            if not isinstance(block, dict) or not block.get('next_check') or rule_name_key(block.get('rule', '')) in skip:
                continue
            try:
                dues.append(datetime.date.fromisoformat(str(block['next_check'])))
            except ValueError:
                continue
    total = len(dues)
    if total < 3:
        return []
    dues.sort()
    for start in dues:
        size = sum(1 for d in dues if 0 <= (d - start).days < WINDOW_DAYS)
        if size > total * MAX_SHARED_NEXT_CHECK:
            return [f'rules: {size} of {total} rules (unreachable sources excluded) fall due in the {WINDOW_DAYS} days from {start}; '
                    f'spread re-checks so no {WINDOW_DAYS}-day span holds more than a third']
    return []


# BUILD_BOARD.md [rule-expiry-cluster], checked 2026-12-02.
EXPIRY_CLUSTER_LIMIT = 5
EXPIRY_CLUSTER_LEAD_DAYS = 14


def expiry_cluster_rules(documents, today):
    """Return named rules in crowded expiry windows that are imminent or overdue."""
    dated = []
    for filename, document in documents:
        try:
            blocks = yaml.safe_load(document)
        except yaml.YAMLError:
            continue
        for rule in blocks if isinstance(blocks, list) else []:
            if not isinstance(rule, dict):
                continue
            try:
                due = datetime.date.fromisoformat(str(rule['next_check']))
                dated.append((due, filename, str(rule['rule']), str(rule['source'])))
            except (KeyError, ValueError):
                continue
    dated.sort()
    members = set()
    for start in {entry[0] for entry in dated}:
        if (start - today).days > EXPIRY_CLUSTER_LEAD_DAYS:
            continue
        window = [entry for entry in dated if 0 <= (entry[0] - start).days < WINDOW_DAYS]
        if len(window) > EXPIRY_CLUSTER_LIMIT:
            members.update(window)
    return [{'next_check': str(due), 'file': filename, 'rule': name, 'source': source}
            for due, filename, name, source in sorted(members)]


def duplicate_rule_errors(documents):
    """Check names across labelled YAML texts; validate_rules reports bad YAML."""
    seen, errors = {}, []
    for label, text in documents:
        try:
            blocks = yaml.safe_load(text)
        except yaml.YAMLError:
            continue
        if not isinstance(blocks, list):
            continue
        for index, block in enumerate(blocks, 1):
            if not isinstance(block, dict) or not block.get('rule'):
                continue
            name = rule_name_key(block['rule'])
            if not name:
                continue
            location = f'{label}: rule {index}'
            if name in seen:
                errors.append(f"{location}: duplicate rule {block['rule']!r}; first declared at {seen[name]}")
            else:
                seen[name] = location
    return errors


def india_today():
    return datetime.datetime.now(ZoneInfo('Asia/Kolkata')).date()


def source_error(block):
    kind = block.get('source_kind', 'primary')
    if kind not in ('primary', 'secondary'):
        return 'source_kind must be primary or secondary'
    raw = block.get('source')
    if not isinstance(raw, str) or any(char.isspace() for char in raw):
        return 'source must be a valid HTTPS URL'
    try:
        source = urlparse(raw)
        host = source.hostname or ''
        port = source.port
    except ValueError:
        return 'source must be a valid HTTPS URL'
    if (source.scheme != 'https' or source.username is not None
            or port not in (None, 443)
            or not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+', host)):
        return 'source must be a valid HTTPS URL'
    if kind == 'secondary':
        reason = block.get('secondary_reason')
        if not isinstance(reason, str) or not reason.strip():
            return 'secondary source requires a nonempty secondary_reason'
        return None
    if host == 'sebi.gov.in' or host.endswith('.sebi.gov.in'):
        if block.get('source_authority') != 'sebi' or source.path.lower().startswith('/sebi_data/attachdocs/'):
            return 'SEBI primary sources require SEBI rule authority and an official issuance URL'
        return None
    if (host in ('gov.in', 'nic.in', 'rbi.org.in')
            or host.endswith(('.gov.in', '.nic.in', '.rbi.org.in'))):
        return None
    return 'primary source must use an official government or RBI domain'


def validate_rules(text, label, today=None):
    today = today or india_today()
    errors, warnings = [], []
    try:
        blocks = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return [f'{label}: invalid YAML: {exc}'], []
    if not isinstance(blocks, list) or not blocks:
        return [f'{label}: expected a nonempty list of rules'], []
    seen = set()
    for index, block in enumerate(blocks, 1):
        at = f'{label}: rule {index}'
        if not isinstance(block, dict):
            errors.append(f'{at}: expected mapping')
            continue
        for field in ('rule', 'applies_to', 'value', 'source', 'checked', 'next_check'):
            if field not in block or not str(block[field] or '').strip():
                errors.append(f'{at}: missing {field}')
        name = str(block.get('rule', ''))
        key = rule_name_key(name)
        if key in seen:
            errors.append(f'{at}: duplicate rule {name}')
        seen.add(key)
        source_problem = source_error(block)
        if source_problem:
            errors.append(f'{at}: {source_problem}')
        if 'corroborating_source' in block:
            corroboration = block['corroborating_source']
            problem = source_error({'source': corroboration})
            if problem:
                errors.append(f'{at}: corroborating {problem}')
            elif corroboration == block.get('source'):
                errors.append(f'{at}: corroborating source must differ from the primary source')
        elif block.get('screening_states') or block.get('non_levying_states'):
            errors.append(f'{at}: {name}: decisive profession tax gate requires a second official source')
        if block.get('confirmed_by') in ('builder-read', 'person'):
            quote, locator = block.get('quote'), block.get('locator')
            if not isinstance(quote, str) or not quote.strip() or len(quote) > 300:
                errors.append(f'{at}: quote must contain 1 to 300 characters')
            if not isinstance(locator, str) or not locator.strip():
                errors.append(f'{at}: missing quote locator')
        dates = {}
        for field in ('checked', 'next_check'):
            try:
                value = str(block.get(field, ''))
                if len(value) != 10:
                    raise ValueError('expected YYYY-MM-DD')
                dates[field] = datetime.date.fromisoformat(value)
            except ValueError:
                errors.append(f'{at}: invalid {field}')
        if dates.get('checked', today) > today:
            errors.append(f'{at}: checked is in the future')
        if 'effective_from' in block:
            try:
                effective = str(block['effective_from'])
                if len(effective) != 10:
                    raise ValueError('expected YYYY-MM-DD')
                datetime.date.fromisoformat(effective)
            except ValueError:
                errors.append(f'{at}: invalid effective_from')
        if len(dates) == 2 and dates['next_check'] < dates['checked']:
            errors.append(f'{at}: next_check precedes checked')
        if 'next_check' in dates:
            remaining = (dates['next_check'] - today).days
            if remaining <= RULE_RECHECK_LEAD_DAYS:
                status = 'overdue' if remaining < 0 else 'approaching'
                warnings.append(f"{at}: {name}: re-check {status} ({dates['next_check']}); follow {RUNBOOK}")
    return errors, warnings
