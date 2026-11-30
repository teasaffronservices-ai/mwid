"""Compare configured public HTTP sources without calling a model.

Run python scouts/check.py [--source ID]. Configuration is a YAML list of
objects with id, url and kind (feed, page or api). Set enabled: false to
skip a source. Page comparisons use visible text and links. Feed and JSON API comparisons
ignore formatting changes. The first successful
observation seeds the baseline silently. Later changes emit one JSON line
with the source ID, URL, old and new hashes, and bounded differences. Errors go to stderr.
"""

import argparse
from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sqlite3
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import yaml


SCOUTS = Path(__file__).resolve().parent
MAX_BYTES = 4 * 1024 * 1024
TIMEOUT_SECONDS = 15
DIFF_RECORD_LIMIT = 12
DIFF_RECORD_LENGTH = 240
USER_AGENT = "MWID-Scout/1.0 (+https://github.com/teasaffronservices-ai/mwid)"


def load_sources(path, selected, *, include_disabled=False):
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
            policy = entry.get("normalisation", {})
            if not isinstance(policy, dict):
                raise ValueError(f"{source_id}: normalisation must be a mapping")
            query_keys = policy.get("ignore_link_query", [])
            aliases = policy.get("text_aliases", {})
            if (not isinstance(query_keys, list) or not all(isinstance(key, str) for key in query_keys)
                    or not isinstance(aliases, dict)
                    or not all(isinstance(key, str) and isinstance(value, str)
                               for key, value in aliases.items())):
                raise ValueError(f"{source_id}: invalid normalisation filters")
        sources[source_id] = entry
    unknown = set(selected) - sources.keys()
    if unknown:
        raise ValueError(f"unknown source IDs: {', '.join(sorted(unknown))}")
    return [
        item for key, item in sources.items()
        if (include_disabled or item.get("enabled", True)) and (not selected or key in selected)
    ]


class VisiblePage(HTMLParser):
    ignored = {"script", "style", "template", "head"}
    blocks = {"a", "article", "br", "div", "h1", "h2", "h3", "h4", "h5", "h6",
              "li", "main", "p", "section", "td", "th", "tr"}

    def __init__(self, policy):
        super().__init__()
        self.policy = policy
        self.hidden = []
        self.parts = []
        self.records = []

    def flush(self):
        record = " ".join("".join(self.parts).split())
        if self.policy.get("ignore_numeric_records") and record.isdecimal():
            record = ""
        if self.policy.get("normalise_kilobyte_labels"):
            record = re.sub(r"(?<=\d)\s*kb\b", " KB", record, flags=re.IGNORECASE)
        for variant, canonical in self.policy.get("text_aliases", {}).items():
            if record == variant:
                record = canonical
        if record:
            self.records.append(record)
        self.parts.clear()

    def handle_starttag(self, tag, attrs):
        if tag in self.ignored:
            self.hidden.append(tag)
        if self.hidden:
            return
        if tag in self.blocks:
            self.flush()
        if tag == "a":
            href = dict(attrs).get("href") or ""
            target = urlsplit(href)
            if href and not href.startswith("#") and target.scheme in ("", "http", "https"):
                ignored = self.policy.get("ignore_link_query", [])
                query = parse_qsl(target.query, keep_blank_values=True) if ignored else []
                if any(key in ignored for key, _ in query):
                    href = target._replace(query=urlencode(
                        [(key, value) for key, value in query if key not in ignored]
                    )).geturl()
                self.records.append("Link: " + href)

    def handle_endtag(self, tag):
        if self.hidden:
            if tag == self.hidden[-1]:
                self.hidden.pop()
            return
        if tag in self.blocks:
            self.flush()

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def read_observation(source):
    request = Request(source["url"], headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(MAX_BYTES + 1)
        charset = response.headers.get_content_charset() or "utf-8"
    if len(body) > MAX_BYTES:
        raise ValueError("response exceeds the configured size limit")
    if source["kind"] == "page":
        try:
            return body.decode(charset, errors="replace").encode("utf-8")
        except LookupError as error:
            raise ValueError("unknown response charset") from error
    return body


def normalise_observation(source, body):
    kind = source["kind"]
    policy = source.get("normalisation", {})
    if kind == "page":
        page = VisiblePage(policy)
        page.feed(body.decode("utf-8", errors="replace"))
        page.close()
        page.flush()
        return "\n".join(sorted(page.records))
    if kind == "api":
        document = json.loads(body)
        if policy.get("repository_identities"):
            items = document.get("items") if isinstance(document, dict) else None
            if not isinstance(items, list) or any(
                not isinstance(item, dict) or not isinstance(item.get("full_name"), str)
                or not item["full_name"] for item in items
            ):
                raise ValueError("GitHub search response lacks repository identities")
            return "\n".join(sorted({item["full_name"] for item in items}))
        return json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False)
    try:
        root = ElementTree.fromstring(body)
    except ElementTree.ParseError as error:
        raise ValueError("invalid XML feed") from error
    entries = []
    for entry in root.iter():
        if entry.tag.rsplit("}", 1)[-1] in {"item", "entry"}:
            entries.append(ElementTree.canonicalize(ElementTree.tostring(entry), strip_text=True))
    return "\n".join(sorted(entries))


def bounded_diff(before, after):
    previous = Counter(before.splitlines())
    current = Counter(after.splitlines())
    diff = {}
    for label, records in (("added", current - previous), ("removed", previous - current)):
        entries = []
        for record in records.elements():
            if len(entries) >= DIFF_RECORD_LIMIT:
                break
            entries.append(record[:DIFF_RECORD_LENGTH])
        diff[label] = entries
        diff[label + "_count"] = sum(records.values())
    return diff


def check_source(database, source):
    key = (source["id"], source["url"], source["kind"])
    # Compare and persist under the same lock to retain observation order.
    with database:
        database.execute("BEGIN IMMEDIATE")
        observation = normalise_observation(source, read_observation(source))
        digest = hashlib.sha256(observation.encode()).hexdigest()
        policy = json.dumps(source.get("normalisation", {}), sort_keys=True)
        previous = database.execute(
            "SELECT digest, observation, policy, pending_digest FROM baselines "
            "WHERE id = ? AND url = ? AND kind = ?", key
        ).fetchone()
        if previous and previous[1] is not None and previous[2] == policy:
            old_digest, old_observation, _, pending_digest = previous
            if digest != old_digest and digest != pending_digest:
                database.execute(
                    "UPDATE baselines SET pending_digest = ? WHERE id = ? AND url = ? AND kind = ?",
                    (digest, *key),
                )
                return
        else:
            old_digest, old_observation = digest, None
        database.execute(
            "INSERT INTO baselines (id, url, kind, digest, observation, policy) VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT (id, url, kind) DO UPDATE SET digest = excluded.digest, "
            "observation = excluded.observation, policy = excluded.policy, pending_digest = NULL",
            (*key, digest, observation, policy),
        )
        if old_digest == digest:
            return
        event = {
            "id": source["id"],
            "url": source["url"],
            "kind": source["kind"],
            "previous_sha256": old_digest,
            "sha256": digest,
            **bounded_diff(old_observation, observation),
        }
        database.execute(
            "INSERT INTO latest_changes VALUES (?, ?, ?, ?) "
            "ON CONFLICT (id, url, kind) DO UPDATE SET event = excluded.event",
            (*key, json.dumps(event)),
        )
    print(json.dumps(event), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=SCOUTS / "sources.yaml")
    parser.add_argument("--state-dir", type=Path, default=SCOUTS / "state")
    parser.add_argument("--source", action="append", default=[], metavar="ID")
    parser.add_argument("--inventory", action="store_true",
                        help="list configured polling and manual coverage without fetching")
    args = parser.parse_args()
    try:
        sources = load_sources(args.sources, args.source, include_disabled=args.inventory)
        if args.inventory:
            for source in sources:
                verification = source.get("verification")
                result = verification.get("result") if isinstance(verification, dict) else None
                checked = source.get("checked")
                print(json.dumps({
                    "source": source["id"],
                    "url": source.get("url"),
                    "registry_checked": str(checked) if checked is not None else None,
                    "registry_result": result,
                    "coverage": "configured polling" if source.get("enabled", True) else "manual checklist",
                }))
            return 0
        if not sources:
            return 0
        args.state_dir.mkdir(parents=True, exist_ok=True)
        database = sqlite3.connect(args.state_dir / "baselines.sqlite3", timeout=TIMEOUT_SECONDS)
        try:
            with database:
                database.execute("BEGIN IMMEDIATE")
                database.execute(
                    "CREATE TABLE IF NOT EXISTS baselines (id TEXT, url TEXT, kind TEXT, "
                    "digest TEXT NOT NULL, observation TEXT, PRIMARY KEY (id, url, kind))"
                )
                columns = {row[1] for row in database.execute("PRAGMA table_info(baselines)")}
                if "observation" not in columns:
                    database.execute("ALTER TABLE baselines ADD COLUMN observation TEXT")
                for column in ("policy", "pending_digest"):
                    if column not in columns:
                        database.execute(f"ALTER TABLE baselines ADD COLUMN {column} TEXT")
                database.execute(
                    "CREATE TABLE IF NOT EXISTS latest_changes (id TEXT, url TEXT, kind TEXT, "
                    "event TEXT NOT NULL, PRIMARY KEY (id, url, kind))"
                )
            failed = False
            for source in sources:
                try:
                    check_source(database, source)
                except (OSError, ValueError) as error:
                    with database:
                        database.execute(
                            "UPDATE baselines SET pending_digest = NULL WHERE id = ? AND url = ? AND kind = ?",
                            (source["id"], source["url"], source["kind"]),
                        )
                    print(f"{source['id']}: {error}", file=sys.stderr)
                    failed = True
        finally:
            database.close()
    except (OSError, ValueError, yaml.YAMLError, sqlite3.Error) as error:
        print(f"scout check: {error}", file=sys.stderr)
        return 2
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
