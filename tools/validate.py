"""MWID gate: schemas, structure, sources, dates, secrets, em dashes. CI runs this on every push. Exit 1 on any failure."""
import json, re, sys
from pathlib import Path
import argparse
from commit_message import check_file


def main():
    R = Path(__file__).resolve().parents[1]; fail, warn = [], []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit-message", type=Path, help="also check a proposed commit message file")
    args = parser.parse_args()
    if args.commit_message:
        try:
            fail.extend(check_file(args.commit_message, R))
        except (OSError, UnicodeError) as exc:
            fail.append(f"cannot read commit message: {exc}")
    SKIP = {".git", "node_modules", "dist"}
    files = [f for f in R.rglob("*") if f.is_file() and not (set(f.relative_to(R).parts) & SKIP)]
    schema = json.loads((R / "schemas/agent.json").read_text())
    SECRET = re.compile(r"(sk-[A-Za-z0-9_\-]{20,}|gsk_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_\-]{30,}|xox[abp]-[A-Za-z0-9\-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
    # rules-live is a branch written daily by code, so no relative path can reach it.
    # File citations must resolve within the checked-out revision. Hosted run
    # evidence, security settings endpoints and repository identity URLs remain valid.
    OWN_FILE_URL = re.compile(
        r"https?://(?:(?:raw\.githubusercontent\.com|raw\.github\.com)/"
        r"teasaffronservices-ai/mwid/(?!rules-live/)|(?:www\.)?github\.com/"
        r"teasaffronservices-ai/mwid/(?:blob|raw|tree)/(?!rules-live\b)|api\.github\.com/repos/"
        r"teasaffronservices-ai/mwid/contents(?:/|[?#]|$))",
        re.IGNORECASE,
    )
    # The message founders copy into an AI needs full links, 1 per line. Each must be a real file.
    COPY_LINK = re.compile(r"https://raw\.githubusercontent\.com/teasaffronservices-ai/mwid/build/([A-Za-z0-9_./-]+)")
    for f in files:
        if f.suffix not in (".md", ".yaml", ".yml", ".py", ".json", ".mdc", ".txt", ".html"): continue
        t = f.read_text(errors="ignore"); rel = f.relative_to(R).as_posix()
        if chr(0x2014) in t or chr(0x2013) in t: fail.append(f"en or em dash: {rel}")
        if SECRET.search(t): fail.append(f"possible secret: {rel}")
        if f.suffix in (".md", ".mdc", ".yaml", ".yml", ".json") and rel != "docs/BUILD_LOG.md":
            for number, line in enumerate(t.splitlines(), 1):
                copied = COPY_LINK.fullmatch(line) if rel == "README.md" else None
                if copied and (R / copied[1]).is_file():
                    continue
                if OWN_FILE_URL.search(line):
                    fail.append(f"{rel}:{number}: cite MWID repository files using a relative path")
    # agent files
    for f in (R / "org/agents").rglob("*.md"):
        t = f.read_text(); fm = t.split("---")[1] if t.startswith("---") else ""
        keys = {l.split(":")[0].strip() for l in fm.splitlines() if ":" in l}
        for k in schema["required"]:
            if k not in keys: fail.append(f"{f.relative_to(R).as_posix()}: missing {k}")
        m = re.search(r"model_tier:\s*(\w+)", fm)
        if m and m.group(1) not in schema["enums"]["model_tier"]: fail.append(f"{f.name}: bad model_tier")
        st = re.search(r"status:\s*(\w+)", fm)
        if st and st.group(1) not in schema["enums"]["status"]: fail.append(f"{f.name}: bad status")
        for k in schema["may_never_must_include"]:
            if k not in fm: fail.append(f"{f.name}: may_never lacks {k}")
        pb = re.search(r"playbook:\s*(\S+)", fm)
        if st and st.group(1) != "skeleton" and pb and not (R / pb.group(1)).exists(): fail.append(f"{f.name}: playbook file missing")
    # playbooks
    need = [l[3:].strip() for l in (R / "schemas/playbook.md").read_text().splitlines() if l.startswith("## ")]
    for f in (R / "playbooks").rglob("*.md"):
        if f.name == "README.md": continue
        t = f.read_text()
        for h in need:
            if f"## {h}" not in t: fail.append(f"{f.relative_to(R).as_posix()}: missing section {h}")
        srcs = re.findall(r"\(checked (\d{4}-\d{2}-\d{2})\)", t)
        if not srcs: fail.append(f"{f.relative_to(R).as_posix()}: no dated sources")
        if re.search(r"\b(TODO|TBD|lorem|placeholder)\b", t, re.I): fail.append(f"{f.relative_to(R).as_posix()}: placeholder text")
    # rules: a valid neighbour must never hide missing provenance in another block.
    from rule_validation import validate_rules, duplicate_rule_errors, next_check_concentration_errors, unreachable_rules_from_runbook, rule_runbook_errors, expiry_cluster_rules, india_today
    from hole_validation import check_holes
    open_holes, hole_errors = check_holes(R)
    fail.extend(hole_errors)
    rule_documents = []
    for f in sorted((R / "rules").rglob("*.yaml")):
        rule_documents.append((f.relative_to(R).as_posix(), f.read_text()))
        errors, warnings = validate_rules(f.read_text(), f.relative_to(R).as_posix())
        fail.extend(errors)
        warn.extend(warnings)
    fail.extend(duplicate_rule_errors(rule_documents))
    cluster = expiry_cluster_rules(rule_documents, india_today())
    if cluster:
        warn.append("grouped rule expiries: " + ", ".join(
            f"{entry['rule']} ({entry['next_check']})" for entry in cluster))
    _runbook = R / 'docs' / 'RULE_RENEWAL.md'
    runbook_text = _runbook.read_text() if _runbook.exists() else ''
    runbook_errors = rule_runbook_errors(rule_documents, runbook_text)
    fail.extend(runbook_errors)
    if not runbook_errors:
        fail.extend(next_check_concentration_errors(rule_documents, unreachable_rules_from_runbook(runbook_text)))
    print(f"INFO open verification holes: {open_holes} (HOLES.md)")
    print("\n".join(["FAIL " + x for x in fail] + ["WARN " + x for x in warn]) or "PASS")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
