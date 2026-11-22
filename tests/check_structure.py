"""Structure test: every desk has an agent file with valid frontmatter, counts match the inventory, no em dashes."""
import json, sys, re, shlex
import yaml
from pathlib import Path
def ci_coverage_errors(root):
    """Require an executable discovery command for each test-bearing directory.

    Explicit commands keep the check independent of shell loop interpretation.
    Nested test directories need their own command because unittest discovery
    does not recurse into directories without an __init__.py.
    """
    required = {p.parent.relative_to(root).as_posix()
                for p in (root / "tests").rglob("test_*.py")}
    workflow = yaml.safe_load((root / ".github/workflows/ci.yml").read_text())
    covered = set()
    for job in workflow.get("jobs", {}).values():
        if job.get("if") is not None or job.get("continue-on-error", False):
            continue
        for step in job.get("steps", []):
            if step.get("if") is not None or step.get("continue-on-error", False):
                continue
            for line in str(step.get("run", "")).splitlines():
                try:
                    args = shlex.split(line)
                except ValueError:
                    continue
                if args[:4] not in (["python3", "-m", "unittest", "discover"],
                                    ["python", "-m", "unittest", "discover"]):
                    continue
                # Only a standalone discovery command qualifies, never echo,
                # comments, shell fallbacks or a narrower test pattern.
                if any(x in args for x in ("||", "&&", ";", "|")):
                    continue
                if "-p" in args and (args.index("-p") + 1 >= len(args) or
                                       args[args.index("-p") + 1] != "test_*.py"):
                    continue
                if "-s" in args:
                    index = args.index("-s") + 1
                    if index < len(args):
                        covered.add(args[index].rstrip("/"))
    return [f"CI missing unittest discovery for {directory}"
            for directory in sorted(required - covered)]


def board_item_errors(board):
    """Check board policy against active rows, using IDs recognized by the commit gate."""
    ids, descriptions = {}, {}
    errors = []
    for number, line in enumerate(board.splitlines(), 1):
        row = re.fullmatch(r"- \[([ xb])\] (.*)", line)
        if not row:
            continue
        status, description = row.groups()
        item = re.fullmatch(r"\[([a-z0-9-]+)\] (\S.*)", description)
        if item:
            item_id, description = item.groups()
            if item_id in ids:
                errors.append(f"BUILD_BOARD.md:{number}: duplicate item ID {item_id} (line {ids[item_id]})")
            ids.setdefault(item_id, number)
        elif status != "x" or description.startswith("["):
            errors.append(f"BUILD_BOARD.md:{number}: missing or invalid item ID")

        key = " ".join(description.casefold().split())
        if key in descriptions:
            errors.append(f"BUILD_BOARD.md:{number}: duplicate item text (line {descriptions[key]})")
        descriptions.setdefault(key, number)
    return errors


def main():
    R = Path(__file__).resolve().parents[1]; bad = []
    bad.extend(ci_coverage_errors(R))
    bad.extend(board_item_errors((R / "BUILD_BOARD.md").read_text()))
    T = json.loads((R / "docs/task_inventory.json").read_text())
    slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    for dep, desks in T.items():
        for desk in desks:
            f = R / "org/agents" / slug(dep) / (slug(desk) + ".md")
            if not f.exists(): bad.append(f"missing {f.relative_to(R)}"); continue
            t = f.read_text()
            for k in ("id:", "reports_to:", "model_tier:", "may_never:", "playbook:"):
                if k not in t: bad.append(f"{f.name}: no {k}")
    for f in R.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".yaml", ".py", ".json") and "\u2014" in f.read_text(errors="ignore"):
            bad.append(f"em dash in {f.relative_to(R)}")
    print("\n".join(bad) or f"PASS: {sum(len(d) for d in T.values())} desks, structure ok")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
