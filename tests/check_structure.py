"""Structure test: every desk has an agent file with valid frontmatter, counts match the inventory, no em dashes."""
import json, sys, re, shlex
import subprocess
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


def markdown_document_errors(label, text):
    """Count top-level document headings outside examples and frontmatter."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0] == "---" and "---" in lines[1:]:
        start = lines.index("---", 1) + 1
    headings = {"H1": [], "Sources": []}
    fence = None
    previous = None
    comment = False
    for number, line in enumerate(lines[start:], start + 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + r"{" + str(len(fence)) + r",}[ \t]*", line):
                fence = None
            continue
        if comment or re.match(r"^ {0,3}<!--", line):
            comment = "-->" not in line
            previous = None
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening[1]
            previous = None
            continue
        heading = re.fullmatch(r" {0,3}(#{1,6})(?:[ \t]+(.*))?", line)
        if heading:
            title = re.sub(r"(?:^|[ \t]+)#+[ \t]*$", "", heading[2] or "").strip()
            if heading[1] == "#":
                headings["H1"].append(number)
            elif heading[1] == "##" and title == "Sources":
                headings["Sources"].append(number)
            previous = None
            continue
        if previous and re.fullmatch(r" {0,3}(=+|-+)[ \t]*", line):
            if line.strip()[0] == "=":
                headings["H1"].append(number - 1)
            elif previous == "Sources":
                headings["Sources"].append(number - 1)
            previous = None
            continue
        paragraph = re.match(r"^ {0,3}[^ \t>#<]", line)
        previous = line.strip() if paragraph and not re.match(
            r"^ {0,3}(?:[-+*]|\d+[.)])[ \t]+", line
        ) else None
    return [f"{label}: multiple {kind} headings on lines {', '.join(map(str, positions))}"
            for kind, positions in headings.items() if len(positions) > 1]


def tracked_markdown_errors(root):
    try:
        files = subprocess.check_output(["git", "ls-files", "-z", "--", "*.md"], cwd=root,
                                        stderr=subprocess.DEVNULL).decode("utf-8").split("\0")
    except (OSError, subprocess.CalledProcessError):
        files = [p.relative_to(root).as_posix() for p in sorted(root.rglob("*.md"))
                 if ".git" not in p.parts]
    errors = []
    for filename in files:
        if filename:
            try:
                errors.extend(markdown_document_errors(filename, (root / filename).read_text(encoding="utf-8")))
            except (OSError, UnicodeError) as error:
                errors.append(f"{filename}: cannot read tracked Markdown ({type(error).__name__})")
    return errors



PRIVATE_ROOTS = (
    "founder/", "memory/", "drafts/", "governance/snapshots/",
    "governance/ledger/", "scouts/state/",
)
PUBLIC_DATA_TEMPLATES = {
    "founder/README.md", "founder/templates/README.md",
    "founder/templates/decisions.md", "founder/templates/field_sources.json",
    "founder/templates/profile.md", "founder/templates/taste.yaml",
    "founder/templates/thresholds.yaml", "memory/README.md", "drafts/README.md",
    "governance/snapshots/README.md", "governance/ledger/README.md",
}


def private_data_errors(root):
    """Check the Git index before reading any tracked file contents."""
    try:
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root,
                                          stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        print("NOTE: not a Git checkout (or git missing); private data index check "
              "skipped. Before sharing a copy, confirm it holds no files under "
              + ", ".join(PRIVATE_ROOTS) + " other than READMEs and blank templates.",
              file=sys.stderr)
        return []
    errors = []
    for path in tracked.decode("utf-8", errors="surrogateescape").split("\0"):
        if path in PUBLIC_DATA_TEMPLATES:
            continue
        folded = path.casefold()
        parts = folded.split("/")
        if folded.startswith(PRIVATE_ROOTS) or any(part.startswith(".restore-") for part in parts):
            errors.append(f"Private data path tracked by Git: {path!r}")
    return errors

def main():
    R = Path(__file__).resolve().parents[1]; bad = []
    private_data = private_data_errors(R)
    if private_data:
        sys.exit("\n".join([
            *private_data,
            "Remove the path from the index with git rm --cached -- <path>.",
            "If already pushed, treat it as published. Coordinate history cleanup and rotate exposed secrets.",
        ]))
    bad.extend(ci_coverage_errors(R))
    bad.extend(tracked_markdown_errors(R))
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
