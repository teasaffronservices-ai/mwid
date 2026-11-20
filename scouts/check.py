"""Compare configured public HTTP sources without calling a model.

Run python scouts/check.py [--source ID]. Configuration is a YAML list of
objects with id, url and kind (feed, page or api). Set enabled: false to
skip a source. Feed and page comparisons use response bytes. API responses
must be JSON and are compared with object keys sorted. The first successful
observation seeds the baseline silently. Later changes emit one JSON line
with the source ID, URL and old and new hashes. Errors go to stderr.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from urllib.parse import urlsplit
from urllib.request import urlopen

import yaml


SCOUTS = Path(__file__).resolve().parent
MAX_BYTES = 4 * 1024 * 1024
TIMEOUT_SECONDS = 15


def load_sources(path, selected):
    entries = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise ValueError("expected a YAML list of sources")
    sources = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("each source must be a mapping")
        source_id = entry.get("id")
        if not isinstance(source_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", source_id):
            raise ValueError("source IDs must use letters, digits, underscores or hyphens")
        if source_id in sources:
            raise ValueError(f"duplicate source ID: {source_id}")
        enabled = entry.get("enabled", True)
        if not isinstance(enabled, bool):
            raise ValueError(f"{source_id}: enabled must be a boolean")
        if enabled:
            url = entry.get("url")
            parsed = urlsplit(url) if isinstance(url, str) else None
            if not parsed or parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None:
                raise ValueError(f"{source_id}: expected an HTTP(S) URL without credentials")
            if entry.get("kind") not in ("feed", "page", "api"):
                raise ValueError(f"{source_id}: expected kind feed, page or api")
        sources[source_id] = entry
    unknown = set(selected) - sources.keys()
    if unknown:
        raise ValueError(f"unknown source IDs: {', '.join(sorted(unknown))}")
    return [
        item for key, item in sources.items()
        if item.get("enabled", True) and (not selected or key in selected)
    ]


def read_observation(source):
    with urlopen(source["url"], timeout=TIMEOUT_SECONDS) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("response exceeds the configured size limit")
    if source["kind"] == "api":
        body = json.dumps(json.loads(body), sort_keys=True, separators=(",", ":")).encode()
    return body


def fingerprint(source):
    return hashlib.sha256(read_observation(source)).hexdigest()


def check_source(database, source):
    key = (source["id"], source["url"], source["kind"])
    # Serialize observations as well as writes so an overlapping run cannot
    # replace a later baseline with an earlier observation.
    with database:
        database.execute("BEGIN IMMEDIATE")
        digest = fingerprint(source)
        previous = database.execute(
            "SELECT digest FROM baselines WHERE id = ? AND url = ? AND kind = ?", key
        ).fetchone()
        database.execute(
            "INSERT INTO baselines VALUES (?, ?, ?, ?) "
            "ON CONFLICT (id, url, kind) DO UPDATE SET digest = excluded.digest",
            (*key, digest),
        )
    if previous and previous[0] != digest:
        print(json.dumps({
            "id": source["id"],
            "url": source["url"],
            "kind": source["kind"],
            "previous_sha256": previous[0],
            "sha256": digest,
        }), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=SCOUTS / "sources.yaml")
    parser.add_argument("--state-dir", type=Path, default=SCOUTS / "state")
    parser.add_argument("--source", action="append", default=[], metavar="ID")
    args = parser.parse_args()
    try:
        sources = load_sources(args.sources, args.source)
        if not sources:
            return 0
        args.state_dir.mkdir(parents=True, exist_ok=True)
        database = sqlite3.connect(args.state_dir / "baselines.sqlite3", timeout=TIMEOUT_SECONDS)
        try:
            database.execute(
                "CREATE TABLE IF NOT EXISTS baselines (id TEXT, url TEXT, kind TEXT, "
                "digest TEXT NOT NULL, PRIMARY KEY (id, url, kind))"
            )
            failed = False
            for source in sources:
                try:
                    check_source(database, source)
                except (OSError, ValueError, sqlite3.Error) as error:
                    print(f"{source['id']}: {error}", file=sys.stderr)
                    failed = True
        finally:
            database.close()
    except (OSError, ValueError, yaml.YAMLError, sqlite3.Error) as error:
        print(f"scout check: {error}", file=sys.stderr)
        return 1
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
