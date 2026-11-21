"""Validate each sourced rule independently, including typed YAML dates."""
import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
import yaml


def india_today():
    return datetime.datetime.now(ZoneInfo('Asia/Kolkata')).date()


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
        if name in seen:
            errors.append(f'{at}: duplicate rule {name}')
        seen.add(name)
        source = urlparse(str(block.get('source', '')))
        if source.scheme != 'https' or not source.hostname or not source.hostname.endswith(('.gov.in', '.nic.in')):
            errors.append(f'{at}: source must be an official HTTPS government URL')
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
        if len(dates) == 2 and dates['next_check'] < dates['checked']:
            errors.append(f'{at}: next_check precedes checked')
        if 'next_check' in dates and dates['next_check'] < today:
            warnings.append(f"{at}: re-check due {dates['next_check']}")
    return errors, warnings
