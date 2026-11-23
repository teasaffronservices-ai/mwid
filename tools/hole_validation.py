"""Validate the source-gap register without network calls or model dependencies."""
import datetime
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo


def check_holes(root):
    root = Path(root)
    errors = []
    count = 0
    try:
        text = (root / 'HOLES.md').read_text()
        blocks = re.findall(r'```json\n(.*?)\n```', text, re.S)
        if len(blocks) != 1:
            raise ValueError('expected one JSON registry')
        rows = json.loads(blocks[0])
        if not isinstance(rows, list):
            raise ValueError('registry must be a list')
    except (OSError, ValueError) as exc:
        return 0, [f'HOLES.md: {exc}']
    ids = set()
    covered = set()
    required = {'id', 'status', 'files', 'gap', 'owner', 'checked', 'source',
                'alternative', 'result', 'evidence', 'close_when', 'hold'}
    for row in rows:
        if not isinstance(row, dict):
            errors.append('HOLES.md: record must be an object')
            continue
        label = str(row.get('id', 'missing-id'))
        for key in required:
            if not row.get(key) or (isinstance(row[key], str) and not row[key].strip()):
                errors.append(f'HOLES.md {label}: missing {key}')
            elif key not in ('files', 'evidence') and not isinstance(row[key], str):
                errors.append(f'HOLES.md {label}: {key} must be text')
        if not re.fullmatch(r'[a-z][a-z0-9-]*', label) or label in ids:
            errors.append(f'HOLES.md: invalid or duplicate id {label}')
        ids.add(label)
        status = row.get('status')
        if status == 'open':
            count += 1
        elif status != 'resolved':
            errors.append(f'HOLES.md {label}: invalid status')
        if status == 'resolved' and not row.get('resolution'):
            errors.append(f'HOLES.md {label}: resolution evidence required')
        try:
            day = datetime.date.fromisoformat(row.get('checked', ''))
            if day > datetime.datetime.now(ZoneInfo('Asia/Kolkata')).date():  # board dates are IST; CI runs UTC
                raise ValueError('future date')
        except (ValueError, TypeError):
            errors.append(f'HOLES.md {label}: invalid checked date')
        scope = row.get('scope', 'statutory')
        if scope not in ('statutory', 'repository-control'):
            errors.append(f'HOLES.md {label}: invalid scope')
        for key in ('source', 'alternative'):
            value = row.get(key)
            try:
                parsed = urlsplit(value if isinstance(value, str) else '')
            except ValueError:
                errors.append(f'HOLES.md {label}: malformed {key} URL')
                continue
            host = parsed.hostname or ''
            allowed = (host in ('api.github.com', 'docs.github.com')
                       if scope == 'repository-control'
                       else host.endswith(('.gov.in', '.nic.in')))
            if parsed.scheme != 'https' or parsed.username is not None or not allowed:
                errors.append(f'HOLES.md {label}: {key} must be an official HTTPS URL')
        if row.get('source') == row.get('alternative'):
            errors.append(f'HOLES.md {label}: distinct alternative required')
        for key in ('files', 'evidence'):
            paths = row.get(key)
            if not isinstance(paths, list) or not paths:
                errors.append(f'HOLES.md {label}: {key} must be a nonempty path list')
                continue
            for path in paths:
                if not isinstance(path, str):
                    errors.append(f'HOLES.md {label}: invalid path')
                    continue
                target = (root / path).resolve()
                if not target.is_relative_to(root.resolve()) or not target.is_file():
                    errors.append(f'HOLES.md {label}: missing or unsafe path {path}')
                elif key == 'files':
                    covered.add((label, path))
    # Explicit markers let a desk carry its evidence hold into the central queue.
    # Also catch the original failure wording even when its author forgot a marker.
    failure = re.compile(r'could not be fetched|no readable table rows|'
                         r'full .*?(?:fetch|retrieval|open|PDF attempts).*?'
                         r'(?:timed out|failed|unsuccessful)|'
                         r'still need entity-specific verification|'
                         r'current renewal/exemption application stays held', re.I)
    for directory in ('playbooks', 'rules'):
        for path in (root / directory).rglob('*'):
            if not path.is_file() or path.suffix not in ('.md', '.yaml'):
                continue
            relative = path.relative_to(root).as_posix()
            text = path.read_text()
            for marker in re.findall(r'Verification hole: ([a-z0-9-]+)', text):
                if (marker, relative) not in covered:
                    errors.append(f'{relative}: unregistered verification hole {marker}')
            if failure.search(text) and not any(p == relative for _, p in covered):
                errors.append(f'{relative}: source failure missing from HOLES.md')
    return count, errors
