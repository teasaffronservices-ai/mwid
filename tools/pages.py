"""Write short pages an AI can read when it has only the link and cannot run code.

  python3 tools/pages.py          rewrite legal/pages/ and desks/pages/ from the data files
  python3 tools/pages.py --check  fail if a page is missing, extra or out of date

The data files stay the only source. Never edit a page by hand.
"""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desk  # noqa: E402
import legal  # noqa: E402
import tables  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MADE = "<!-- Written by tools/pages.py. Edit the data files, not this page. -->"


def names(expression):
    return set(re.findall(r"[a-z_]+", expression))


def in_words(expression):
    if expression.strip() == "*":
        return "every business"
    text = re.sub(r"\b([a-z]+(?:_[a-z]+)*)\b", lambda m: m[1].replace("_", " "), expression)
    for sign, word in ((">=", " at least "), ("<=", " at most "), ("!", "not "), ("&", " and "), ("|", " or ")):
        text = text.replace(sign, word)
    return " ".join(text.split())


def duties_for(data, kind=None):
    """With no kind: duties any business may meet. With a kind: the ones its own trade can bring."""
    nothing_special = {name: False for name in data["sector"]}
    shared = [d for d in data["duties"] if legal.evaluate(d["when"], nothing_special)[0] is not False]
    if kind is None:
        return shared
    facts = {name: True for name in data["kinds"][kind]["is"]}
    own = set(facts) & data["sector"]
    return [d for d in data["duties"] if d not in shared and names(d["when"]) & own
            and legal.evaluate(d["when"], facts)[0] is not False]


def duty_lines(data, duties):
    order = list(data["stages"])
    lines, stage = [], None
    for duty in sorted(duties, key=lambda d: order.index(d["stage"])):
        if duty["stage"] != stage:
            stage = duty["stage"]
            gate = " (settle before selling or advertising)" if data["stages"][stage]["gate"] else ""
            lines += [f"## {data['stages'][stage]['name']}{gate}", ""]
        if duty.get("practice"):
            read = "Good practice, not the wording of a law."
        elif duty.get("quote"):
            how = "Seen in a search extract only, open the page," if duty.get("seen_in") else "Page read"
            read = f"{how} {duty['seen']}: \"{duty['quote']}\""
        else:
            read = "NOT READ YET. Open the page and quote it before relying on this."
        lines += [f"### {duty['title']}", "", f"- Applies to: {in_words(duty['when'])}", f"- Do: {duty['do']}",
                  f"- Papers: {'; '.join(duty['documents'])}", f"- Check: {'; '.join(duty['checks'])}",
                  f"- Law: {duty['law']}. {duty['authority']}. [Official page]({duty['source']})", f"- {read}", ""]
    return lines


def legal_pages(data):
    pages = {}
    index = [MADE, "# Legal duties by kind of business", "",
             "For an AI that has only this link. Follow these steps in order.", "",
             "1. Find every kind below that fits. One business is often several kinds: a repair shop that also sells online is at least 2.",
             "2. Open [before-selling.md](before-selling.md), [after-starting.md](after-starting.md) and the page of each kind. Together they hold every duty MWID knows for that business.",
             "3. Ask the founder the questions in before-selling.md. Until a question is answered, keep the duty and mark it as a question.",
             "4. Give the duties in the order of the numbered stages, each with its papers, checks and official page.",
             "5. Where a duty says NOT READ YET, open its official page. If it will not open, say so and hold that duty.",
             "6. Nothing is sold or advertised while a duty of stages 1 to 5 is open. This is not legal advice: a professional confirms what is filed.",
             "7. Name the pages you used. If you found a duty that is missing here, add it with its official source.", "",
             "| Kind of business | Page |", "|---|---|"]
    for key, kind in data["kinds"].items():
        index.append(f"| {kind['name']} | [{key}.md]({key}.md) |")
        own = duties_for(data, key)
        body = [MADE, f"# {kind['name']}", "",
                f"Duties this trade can bring: {len(own)}. Read [before-selling.md](before-selling.md) and [after-starting.md](after-starting.md) with this page: they hold the duties all businesses share.", "",
                "Taken as true for this kind: " + ", ".join(f.replace("_", " ") for f in kind["is"]) + ".", ""]
        pages[f"legal/pages/{key}.md"] = body + duty_lines(data, own)
    shared = duties_for(data)
    early = [d for d in shared if data["stages"][d["stage"]]["gate"]]
    questions = [f"- {name.replace('_', ' ')}: {ask}" for name, ask in data["ask"].items()]
    pages["legal/pages/before-selling.md"] = [
        MADE, "# Duties any business may meet before it sells", "",
        f"Duties here: {len(early)}. Answer the questions first. The words before each question are used under Applies to.", "",
        "## Questions for the founder", "", *questions, "", *duty_lines(data, early)]
    pages["legal/pages/after-starting.md"] = [
        MADE, "# Duties any business may meet once it runs", "",
        f"Duties here: {len(shared) - len(early)}. The questions are in [before-selling.md](before-selling.md).", "",
        *duty_lines(data, [d for d in shared if d not in early])]
    pages["legal/pages/README.md"] = index
    return pages


def desk_pages():
    columns = tables.schema()
    pages = {}
    index = [MADE, "# Work of every desk", "",
             "For an AI that has only this link. Open the desk's page, take the task that fits, do every step in order, "
             "and return the result with exactly the columns named. Ask for the records it lists. Never invent a record or a figure.", "",
             "| Desk | Tasks |", "|---|---|"]
    for name, rows in desk.tasks().items():
        index.append(f"| [{name}]({name}.md) | {'; '.join(r['task'] for r in rows)} |")
        body = [MADE, f"# {name}", ""]
        for row in rows:
            body += [f"## {row['task']}", ""]
            needed = desk.needed_tables(row)
            if needed:
                body += ["Records needed:", ""]
                body += [f"- {t}: {', '.join(c['name'] for c in columns[t])}" for t in needed] + [""]
            numbers = desk.questions_for(row, {})
            if numbers:
                body += ["Ask the founder:", ""] + [f"- {spec['ask']}" for _, spec in numbers] + [""]
            body += ["Steps:", ""] + [f"{n}. {s}" for n, s in enumerate(row["steps"], 1)] + [""]
            body += ["Result columns: " + ", ".join(tables.column(c)["name"] for c in row["gives"].split()), ""]
        pages[f"desks/pages/{name}.md"] = body
    pages["desks/pages/README.md"] = index
    return pages


def build():
    pages = {**legal_pages(legal.load()), **desk_pages()}
    return {name: "\n".join(lines).rstrip() + "\n" for name, lines in pages.items()}


def stale(root=ROOT):
    pages = build()
    there = {p.relative_to(root).as_posix() for folder in ("legal/pages", "desks/pages") for p in (root / folder).glob("*.md")}
    wrong = [n for n, text in pages.items() if n not in there or (root / n).read_text(encoding="utf-8") != text]
    return sorted(set(wrong) | (there - set(pages)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args(argv).check:
        wrong = stale()
        print("Pages out of date, run python3 tools/pages.py: " + ", ".join(wrong) if wrong else "Pages match the data files.")
        return int(bool(wrong))
    pages = build()
    for name in stale():
        if name not in pages:
            (ROOT / name).unlink()
    for name, text in pages.items():
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {len(pages)} pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
