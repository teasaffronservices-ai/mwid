"""Run one desk task from its data to its checked result.

  python3 mwid.py run W0001      read the tables, do the sums, list every problem
  python3 mwid.py check W0001    check the result file, row by row
  python3 mwid.py desks [DESK]   every task a desk can do, with its number

Files for a request are in drafts/work/<number>/ and stay private:
  result-<job>.csv   what code worked out
  problems.csv       what code found; every line needs an action, an owner and a date
  output.csv         the finished result, with the columns the task requires
"""
import csv
from datetime import date, timedelta
from pathlib import Path
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deskwork  # noqa: E402
import tables  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "drafts/work"
SETTINGS = ROOT / "founder/settings.yaml"
PROBLEM_COLUMNS = "problem action owner by:date"


def tasks():
    return yaml.safe_load((ROOT / "desks/work.yaml").read_text(encoding="utf-8"))


def find(desk, title):
    return next((t for t in tasks().get(desk, []) if t["task"] == title), None)


def load_settings(today, path=None):
    """Opening values, then what the founder has set. Months default to the last full month."""
    path = path or SETTINGS
    last_month = (today.replace(day=1) - timedelta(days=1)).isoformat()[:7]
    values = {name: last_month if spec["start"] == "last_month" else spec["start"]
              for name, spec in SETTING_LIST().items() if "start" in spec}
    if path.exists():
        values.update({k: v for k, v in (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).items() if v is not None})
    return values


def SETTING_LIST():
    return yaml.safe_load((ROOT / "desks/settings.yaml").read_text(encoding="utf-8"))


def set_value(name, text, path=None):
    """Keep the kind of value the job expects, so a typing slip is caught here."""
    path = path or SETTINGS
    if name not in SETTING_LIST():
        raise ValueError(f"no setting called {name}")
    value = text.strip()
    if name in ("cover_needed", "trusted_domains"):
        value = [part.strip() for part in value.strip("[]").split(",") if part.strip()]
    elif name in ("report_month", "pay_month"):
        date.fromisoformat(value + "-01")
    elif name == "cash_on_delivery":
        value = {"yes": True, "no": False}[value.casefold()]
    elif name not in ("home_state", "zone"):
        try:
            value = str(tables.number(value))
        except ArithmeticError:
            raise ValueError(f"{name} must be a number") from None
        if value.startswith("-") and name not in ("opening_cash", "cash_now"):
            raise ValueError(f"{name} cannot be below 0")
    stored = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.exists() else {}
    stored[name] = value
    path.write_text(yaml.safe_dump(stored, sort_keys=True, allow_unicode=True), encoding="utf-8")
    return value


def questions_for(spec, settings):
    names = dict.fromkeys(n for j in spec.get("job", []) for n in deskwork.JOBS[j]["settings"])
    return [(n, SETTING_LIST()[n]) for n in names if settings.get(n) in (None, "")]


def needed_tables(spec):
    must = list(spec.get("tables", []))
    for name in spec.get("job", []):
        must += [t for t in deskwork.JOBS[name]["tables"] if t not in must]
    return must


def write(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream)
        out.writerow(columns)
        out.writerows([["" if row.get(c) is None else "yes" if row.get(c) is True else "no" if row.get(c) is False
                        else row.get(c) for c in columns] for row in rows])
    temporary.replace(path)


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def compute(spec, today, data=None, settings=None):
    """Return ({job: rows}, problems found, reasons the data cannot be used)."""
    settings = load_settings(today) if settings is None else settings
    schemas, loaded, faults = tables.schema(), {}, []
    names = needed_tables(spec) + [o for j in spec.get("job", []) for o in deskwork.JOBS[j]["optional"]]
    for name in dict.fromkeys(names):
        rows, problems = tables.load(name, data, schemas)
        if rows is None and name not in needed_tables(spec):
            continue
        faults += problems
        loaded[name] = rows
    if faults:
        return {}, [], faults
    faults = [f"ask the founder: {q['ask']} Then: python3 mwid.py set {n} VALUE" for n, q in questions_for(spec, settings)]
    if faults:
        return {}, [], faults
    results, problems = {}, []
    for name in spec.get("job", []):
        try:
            rows, found = deskwork.run(name, loaded, today, settings)
        except (ValueError, ArithmeticError) as error:
            faults.append(f"{name}: {error}")
            continue
        results[name] = rows
        problems += found
    return results, list(dict.fromkeys(problems)), faults


def prepare(key, spec, today, *, folder=None, data=None, settings=None):
    """Write the results and the forms to fill. Answers already given are kept for the same problem."""
    folder = (folder or WORK) / key
    results, problems, faults = compute(spec, today, data, settings)
    if faults:
        return folder, results, problems, faults
    for name, rows in results.items():
        columns = list(dict.fromkeys(c for row in rows for c in row)) or ["nothing"]
        write(folder / f"result-{name}.csv", columns, rows)
    columns = [c["name"] for c in map(tables.column, PROBLEM_COLUMNS.split())]
    path = folder / "problems.csv"
    kept = {r.get("problem"): r for r in read_rows(path)} if path.exists() else {}
    write(path, columns, [dict(kept.get(p, {}), problem=p) for p in problems])
    form = folder / "output.csv"
    if not form.exists():
        write(form, [tables.column(c)["name"] for c in spec["gives"].split()], [])
    return folder, results, problems, []


def verify(key, spec, today, *, folder=None, data=None, settings=None, no_records=False):
    """Run the sums again and refuse a result that is empty, badly typed or leaves a problem unanswered."""
    base = folder or WORK
    if no_records:
        found, faults = [], []
        path = base / key
    else:
        path, _, found, faults = prepare(key, spec, today, folder=base, data=data, settings=settings)
    if faults:
        return faults
    form, errors = path / "output.csv", []
    if not form.is_file():
        return [f"{form.name} is missing. Run: python3 mwid.py run {key}"]
    rows, problems = tables.check_rows(read_rows(form), [tables.column(c) for c in spec["gives"].split()], "output.csv")
    errors += problems
    if not rows:
        errors.append("output.csv has no rows. If there is truly nothing to do, add 1 row that says so and why")
    if not no_records and found:
        answers, problems = tables.check_rows(read_rows(path / "problems.csv"), [tables.column(c) for c in PROBLEM_COLUMNS.split()], "problems.csv")
        errors += problems
        errors += [f"problems.csv: {a['problem'][:60]}: action date is in the past" for a in answers if a["by"] and a["by"] < today]
    return errors


def blank_form(key, spec, folder=None):
    form = (folder or WORK) / key / "output.csv"
    if not form.exists():
        write(form, [tables.column(c)["name"] for c in spec["gives"].split()], [])
    return form


def listing(desk=None):
    lines = []
    for name, rows in tasks().items():
        if desk in (None, name):
            lines.append(name)
            for n, spec in enumerate(rows, 1):
                lines.append(f"  {n}. {spec['task']}" + (f" [code: {', '.join(spec['job'])}]" if spec.get("job") else ""))
    if not lines:
        raise ValueError(f"no desk called {desk}")
    return lines


def brief(spec, today, data=None, settings=None, share=True):
    """What a scheduled model gets: the exact steps, the columns, and results already worked out by code."""
    text = "Do these steps in order:\n" + "\n".join(f"{n}. {s}" for n, s in enumerate(spec["steps"], 1))
    text += "\nReturn a table with exactly these columns: " + ", ".join(tables.column(c)["name"] for c in spec["gives"].split())
    if not share or not spec.get("job"):
        return text
    results, problems, faults = compute(spec, today, data, settings)
    if faults:
        return text + "\nCode could not work out figures. Say this and list what is missing:\n- " + "\n- ".join(faults[:10])
    text += "\nFigures worked out by code. Do not change or add to them:\n"
    for name, rows in results.items():
        text += f"{name}:\n" + "\n".join("; ".join(f"{k}={v}" for k, v in row.items() if v is not None) for row in rows[:40]) + "\n"
    return text + "Problems code found. Answer every one:\n- " + "\n- ".join(problems or ["none"])
