"""Read the business tables and refuse anything that is not what it claims to be.

  python3 mwid.py data                 which tables exist, how many rows, what is wrong
  python3 mwid.py data new NAME        make an empty table to fill in Excel or Sheets
"""
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "founder/data"
GSTIN_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def schema():
    raw = yaml.safe_load((ROOT / "desks/tables.yaml").read_text(encoding="utf-8"))
    return {name: [column(part) for part in text.split()] for name, text in raw.items()}


def column(part):
    optional = part.endswith("?")
    name, _, kind = part.rstrip("?").partition(":")
    kind, _, choices = kind.partition("=")
    return {"name": name, "type": kind or "text", "choices": choices.split("/") if choices else [], "optional": optional}


def gstin_ok(value):
    """Shape and check digit of a GST number. It does not prove the number is active."""
    if not re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]", value):
        return False
    total = 0
    for index, char in enumerate(value[:14]):
        product = GSTIN_CHARS.index(char) * (2 if index % 2 else 1)
        total += product // 36 + product % 36
    return GSTIN_CHARS[(36 - total % 36) % 36] == value[14]


def number(text):
    text = re.sub(r"^(?:Rs\.?|INR|\u20b9)\s*", "", text.strip()).replace(",", "")
    value = Decimal(text)
    if not value.is_finite():
        raise InvalidOperation
    return value


def convert(text, spec):
    kind = spec["type"]
    if kind in ("text", "id", "in"):
        return text
    if kind == "date":
        return date.fromisoformat(text)
    if kind == "time":
        return datetime.fromisoformat(text)
    if kind == "month":
        date.fromisoformat(text + "-01")
        return text
    if kind == "money":
        value = number(text)
        if value != value.quantize(Decimal("0.01")):
            raise ValueError("more than 2 decimals")
        return value.quantize(Decimal("0.01"))
    if kind in ("num", "pct"):
        return number(text.rstrip("%") if kind == "pct" else text)
    if kind == "int":
        value = number(text)
        if value != value.to_integral_value():
            raise ValueError("not a whole number")
        return int(value)
    if kind == "yes":
        return {"yes": True, "no": False}[text.casefold()]
    if kind == "one":
        if text not in spec["choices"]:
            raise ValueError("not one of the choices")
        return text
    if kind == "gstin":
        if not gstin_ok(text.upper()):
            raise ValueError("bad check digit")
        return text.upper()
    if kind == "url":
        if urlsplit(text).scheme not in ("http", "https") or not urlsplit(text).hostname:
            raise ValueError("not a web address")
        return text
    raise ValueError(f"unknown type {kind}")


WANT = {"date": "a date like 2026-12-29", "time": "a time like 2026-12-29T14:30", "month": "a month like 2026-12",
        "money": "an amount with at most 2 decimals", "num": "a number", "pct": "a percentage", "int": "a whole number",
        "yes": "yes or no", "gstin": "a valid 15 character GST number", "url": "a full web address"}


def check_rows(rows, columns, name, others=None):
    """Return (typed rows, problems). Every problem names the row, the column and what is expected."""
    typed, problems, ids = [], [], set()
    for line, row in enumerate(rows, 2):
        if not any(str(v or "").strip() for v in row.values()):
            continue
        clean = {}
        for spec in columns:
            text = str(row.get(spec["name"]) or "").strip()
            where = f"{name} row {line}, {spec['name']}"
            if not text:
                clean[spec["name"]] = None
                if not spec["optional"]:
                    problems.append(f"{where}: empty")
                continue
            try:
                clean[spec["name"]] = convert(text, spec)
            except (ValueError, KeyError, InvalidOperation):
                clean[spec["name"]] = None
                want = WANT.get(spec["type"]) or "one of " + ", ".join(spec["choices"])
                problems.append(f"{where}: {text!r} is not {want}")
                continue
            if spec["type"] == "id":
                if text in ids:
                    problems.append(f"{where}: {text!r} appears twice")
                ids.add(text)
            if spec["type"] == "in" and others is not None:
                target = others(spec["choices"][0])
                if target is not None and text not in target:
                    problems.append(f"{where}: {text!r} is not in {spec['choices'][0]}")
        typed.append(clean)
    return typed, problems


def load(name, folder=None, schemas=None):
    """Return (rows, problems), or (None, [reason]) when the table does not exist."""
    folder, schemas = folder or FOLDER, schemas or schema()
    path = folder / f"{name}.csv"
    if not path.is_file():
        return None, [f"{name}: table missing. Make it with: python3 mwid.py data new {name}"]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header, rows = reader.fieldnames or [], list(reader)
    missing = [c["name"] for c in schemas[name] if c["name"] not in header and not c["optional"]]
    if missing:
        return [], [f"{name}: columns missing: {', '.join(missing)}"]
    extra = [i for i, row in enumerate(rows, 2) if None in row]
    if extra:
        return [], [f"{name} row {extra[0]}: more cells than columns"]

    def ids(target):
        other = folder / f"{target}.csv"
        if not other.is_file():
            return None
        key = next((c["name"] for c in schemas[target] if c["type"] == "id"), None)
        with other.open(encoding="utf-8-sig", newline="") as stream:
            return {(r.get(key) or "").strip() for r in csv.DictReader(stream)}

    return check_rows(rows, schemas[name], name, ids)


def new(name, folder=None):
    folder, schemas = folder or FOLDER, schema()
    if name not in schemas:
        raise ValueError(f"no table called {name}. Tables: {', '.join(schemas)}")
    path = folder / f"{name}.csv"
    if path.exists():
        raise ValueError(f"{name} already exists")
    folder.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerow([c["name"] for c in schemas[name]])
    return path


def describe(name):
    parts = []
    for spec in schema()[name]:
        kind = WANT.get(spec["type"], "")
        if spec["type"] == "one":
            kind = "one of " + ", ".join(spec["choices"])
        elif spec["type"] == "in":
            kind = f"an id from {spec['choices'][0]}"
        parts.append(spec["name"] + (f" ({kind})" if kind else "") + (" optional" if spec["optional"] else ""))
    return "; ".join(parts)


def overview(folder=None):
    lines, schemas = [], schema()
    for name in schemas:
        rows, problems = load(name, folder, schemas)
        if rows is not None:
            lines.append(f"{name}: {len(rows)} rows, {len(problems)} problems")
            lines += [f"  {p}" for p in problems[:5]]
    return lines or ["No tables yet. Start with: python3 mwid.py data new products"]
