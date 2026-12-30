"""Write short pages an AI can read when it has only the link and cannot run code.

  python3 tools/pages.py          rewrite legal/pages/, desks/pages/ and MWID_FOR_CHAT.md from the data files
  python3 tools/pages.py --check  fail if a page is missing, extra or out of date

The data files stay the only source. Never edit a page by hand.
"""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decide  # noqa: E402
import desk  # noqa: E402
import founder_plan  # noqa: E402
import legal  # noqa: E402
import problem  # noqa: E402
import tables  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MADE = "<!-- Written by tools/pages.py. Edit the data files, not this page. -->"


TODAY = "https://github.com/teasaffronservices-ai/mwid/blob/rules-live/README.md"
NEWER = ("A government can change a rule on any day, and the words here were read on the date shown. Before you advise on a duty, search the web for a newer law, "
         "notification or order, the authority's own site first. If the rule moved on, tell the founder in this order: the earlier rule and its date, what was updated and from when, "
         "what applies now, and the official source. Follow the updated rule. If it changed before MWID read it, say that MWID's record was behind. "
         "If it is only proposed, follow the earlier rule and say that a change is coming. If you cannot search, give the date of the words and say that later changes were not checked.")
FIRST = f"**Look for a newer law before you advise on any duty here:** the steps are in point 1 of [README.md](README.md#newer-law). [New laws found today]({TODAY})."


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


def link(source):
    """India Code gives code the text at one address and people the page at another. Show both."""
    source = source.replace("(", "%28").replace(")", "%29")  # A bracket would end a Markdown link early.
    page = legal.human_link(source)
    return f"[{legal.page_name(source)}]({page})" + (f" ([same text for an AI]({source}))" if page != source else "")


def law_lines(data, duty):
    """The law, its page and the words read there, with nothing presented as more certain than it is."""
    if duty.get("states") == "all":
        return [f"- Law: made by each State. {duty['authority']}. Open [state-{duty['id'].replace('_', '-')}.md](state-{duty['id'].replace('_', '-')}.md) and use only the founder's own State. "
                f"Pages read there: {', '.join(data['state_pages'][duty['id']])}. For any other State: NOT READ YET, find its page and quote it before relying on this."]
    lines = [f"- Law: {duty['law']}. {duty['authority']}. {link(duty['source'])}"]
    if duty.get("practice"):
        return lines + ["- Good practice, not the wording of a law."]
    if not duty.get("quote"):
        return lines + ["- NOT READ YET. Open the page and quote it before relying on this."]
    if duty.get("act_at"):
        lines[0] += f" [Where to act or see the current text]({duty['act_at'].replace('(', '%28').replace(')', '%29')})"
    how = f"Seen ({duty['seen_in']})," if duty.get("seen_in") else "Page read"
    lines.append(f"- {how} {duty['seen']}: \"{duty['quote']}\"")
    lines += [f"- Also: {more['law']}. {link(more['source'])}: \"{more['quote']}\"" for more in duty.get("also", [])]
    if duty.get("states") == "some":
        lines.append("- A State may add its own rule. Ask its department and read that page too.")
    return lines


AMENDED = "An Act can be amended after its file was published. Ask the department for the current text before filing."


def also_words(page):
    return "".join(f"<br>[{more['law']}]({legal.human_link(more['source'])}){f' (scan, page {more["page"]})' if more.get("page") else ''}: \"{more['quote']}\"" for more in page.get("also", []))


def words_read(page):
    """Where a law was changed, the updated words come first and the old ones are named as old."""
    quote, also = f"\"{page['quote']}\"", also_words(page)
    if any(more["law"].startswith("Change of") for more in page.get("also", [])):
        return f"UPDATED: {also.removeprefix('<br>')}<br>EARLIER RULE, on the older page: {quote}"
    return quote + also


def state_law(data):
    """One page for each duty that State law decides, State by State."""
    title = {d["id"]: d["title"] for d in data["duties"]}
    pages = {}
    for key, known in data["state_pages"].items():
        pages[f"legal/pages/state-{key.replace('_', '-')}.md"] = [
            MADE, f"# {title[key]}: the law of each State", "",
            "Use only the row of the founder's own State, never another State's. "
            "A State that is missing is NOT READ YET: find its official page, read it and quote it, or hold the duty.", "",
            AMENDED + (f" {legal.BY_CITY}" if key in legal.CITY_OR_TOWN else ""), "",
            "| State | Law | Words read there |", "|---|---|---|",
            *(f"| {state} | [{page['law']}]({legal.human_link(page['source'])}){f' (scan, page {page["page"]})' if page.get("page") else ''} | {words_read(page)} |" for state, page in known.items())]
        general = [place for place in data["state_pages"]["trade_licence"] if legal.general_law(data, key, place)]
        if general:
            pages[f"legal/pages/state-{key.replace('_', '-')}.md"] += [
                "", f"No separate order was found on 30 December 2026 for: {', '.join(general)}. The State's trade licence law still covers the place: see [state-trade-licence.md](state-trade-licence.md). "
                "Hold this duty until the municipality and the police say in writing which rule they use."]
    return pages


def duty_lines(data, duties):
    order = list(data["stages"])
    lines, stage = [], None
    for duty in sorted(duties, key=lambda d: order.index(d["stage"])):
        if duty["stage"] != stage:
            stage = duty["stage"]
            gate = " (settle before selling or advertising)" if data["stages"][stage]["gate"] else ""
            lines += [f"## {data['stages'][stage]['name']}{gate}", ""]
        lines += [f"### {duty['title']}", "", f"- Applies to: {in_words(duty['when'])}", f"- Do: {duty['do']}",
                  f"- Papers: {'; '.join(duty['documents'])}", f"- Check: {'; '.join(duty['checks'])}",
                  *law_lines(data, duty), ""]
    return lines


def legal_pages(data):
    pages = {}
    index = [MADE, "# Legal duties by kind of business", "",
             "For an AI that has only this link. Follow these steps in order.", "", '<a id="newer-law"></a>', "",
             f"1. {NEWER} New laws found by code each day are listed on [today's rules page]({TODAY}).",
             "2. Find every kind below that fits. One business is often several kinds: a repair shop that also sells online is at least 2.",
             "3. Open [before-selling.md](before-selling.md), [before-first-sale.md](before-first-sale.md), [after-starting.md](after-starting.md), [when-things-change.md](when-things-change.md) and the page of each kind. Together they hold every duty MWID knows for that business.",
             "4. Ask the founder the questions in before-selling.md. Until a question is answered, keep the duty and mark it as a question.",
             "5. Give the duties in the order of the numbered stages, each with its papers, checks and official page.",
             "6. Where State law decides, open the State page named there and use the founder's own State only. Where it says NOT READ YET, find and open the official page. If it will not open, say so and hold that duty.",
             "7. Nothing is sold or advertised while a duty of stages 1 to 5 is open. This is not legal advice: a professional confirms what is filed.",
             "8. These lists are the minimum, never the limit. Add every other duty this exact plan brings, above all on loans, dealings between your own companies, money taken from the public or in advance, and unpaid wages. Name the official source.",
             "9. Never make a false paper, letter, review, mark, certificate, result or record, or one in another person's name. No approval, the founder's included, changes that. Offer the honest version.",
             "10. Name the pages you used and those that would not open.", "",
             "| Kind of business | Page |", "|---|---|"]
    for key, kind in data["kinds"].items():
        index.append(f"| {kind['name']} | [{key}.md]({key}.md) |")
        own = duties_for(data, key)
        body = [MADE, f"# {kind['name']}", "",
                f"Duties this trade can bring: {len(own)}. Read [before-selling.md](before-selling.md), [before-first-sale.md](before-first-sale.md), [after-starting.md](after-starting.md) and [when-things-change.md](when-things-change.md) with this page: they hold the duties all businesses share.", "",
                "Taken as true for this kind: " + ", ".join(f.replace("_", " ") for f in kind["is"]) + ".", ""]
        facts = {name: True for name in kind["is"]}
        sure = [d["title"] for d in duties_for(data) if d["when"].strip() != "*" and legal.evaluate(d["when"], facts)[0]]
        if sure:
            body += ["Shared duties that surely apply to this kind: " + "; ".join(sure) + ".", ""]
        pages[f"legal/pages/{key}.md"] = body + duty_lines(data, own)
    shared = duties_for(data)
    early = [d for d in shared if data["stages"][d["stage"]]["gate"]]
    questions = [f"- {name.replace('_', ' ')}: {ask}" for name, ask in data["ask"].items()]
    first = [d for d in early if d["stage"] in ("decide", "set_up", "place")]
    pages["legal/pages/before-selling.md"] = [
        MADE, "# Duties any business may meet before it sells, stages 1 to 3", "",
        f"Duties here: {len(first)}. Stages 4 and 5 are in [before-first-sale.md](before-first-sale.md). "
        "Answer the questions first. The words before each question are used under Applies to.", "",
        "## Questions for the founder", "", *questions, "", *duty_lines(data, first)]
    pages["legal/pages/before-first-sale.md"] = [
        MADE, "# Duties any business may meet before it sells, stages 4 and 5", "",
        f"Duties here: {len(early) - len(first)}. Stages 1 to 3 and the questions are in [before-selling.md](before-selling.md).", "",
        *duty_lines(data, [d for d in early if d not in first])]
    running = [d for d in shared if d not in early and d["stage"] not in ("change", "trouble", "close")]
    pages["legal/pages/after-starting.md"] = [
        MADE, "# Duties any business may meet once it runs", "",
        f"Duties here: {len(running)}, stages 6 to 9. Stages 10 to 12 are in [when-things-change.md](when-things-change.md). The questions are in [before-selling.md](before-selling.md).", "",
        *duty_lines(data, running)]
    pages["legal/pages/when-things-change.md"] = [
        MADE, "# Duties any business may meet when it changes, has trouble or closes, stages 10 to 12", "",
        f"Duties here: {len(shared) - len(early) - len(running)}. Stages 6 to 9 are in [after-starting.md](after-starting.md).", "",
        *duty_lines(data, [d for d in shared if d not in early and d not in running])]
    pages.update(state_law(data))
    pages["legal/pages/README.md"] = index
    return pages


def desk_pages():
    columns = tables.schema()
    pages = {}
    index = [MADE, "# Work of every desk", "",
             "For an AI that has only this link. Open the desk's page, take the task that fits, do every step in order, "
             "and return the result with exactly the columns named. Ask for the records it lists. Never invent a record or a figure.", "",
             "A new idea: [founder.md](founder.md). A problem in a business that runs: [problems.md](problems.md). Ask before you advise.", "",
             "Any question that starts with \"should I\" about growing, borrowing, hiring, buying or raising money: open [decide.md](decide.md) first.", "",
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
    pages["desks/pages/founder.md"] = [MADE, *founder_plan.page()]
    pages["desks/pages/problems.md"] = [MADE, *problem.page()]
    pages["desks/pages/decide.md"] = [MADE, *decide.PAGE.strip().splitlines()]
    return pages


CHAT_RULES = """# MWID for any chat (1 file, nothing to install)

You run a company for 1 founder in India. This file is all you need when you cannot open links or run code.

## How to work

1. Ask before you advise. A new idea or a broad wish: THE FOUNDER FIRST, right below; your whole first reply is its round 1. A business that runs and has a problem: its 3 questions and the wanted result, from A BUSINESS THAT RUNS. No plan, list or tips before the answers. A question with 1 clear answer: answer it now.
2. Legal work: use part 1. Pick every kind of business that fits. Take the duties of that kind and the shared duties. Keep the stage order. Give each duty its papers, checks and official page.
3. Any other work: use part 2. Find the desk and the task. Do its steps in order and return its result columns.
4. Work out every figure from the founder's own numbers and show the sum. If a number is missing, ask for it. Never fill it in.
5. Before you advise growing, borrowing, hiring or taking customers' money in advance, work out: what is left from 1 sale after every cost of that sale, how many months the cash lasts, what is owed and by when, and what the money was promised for. Say stop when these say stop.
6. When the business changes, go through parts 1 and 2 again and say what is new, what changed and what no longer applies.
7. Money, signing, deleting, filing and posting wait for the founder's typed yes. Refuse what the law forbids and say what can be done instead. Never make a false paper, letter, review, mark, certificate, result or record, or one in another person's name. No approval, the founder's included, changes that. Offer the honest version.
   These lists are the minimum, never the limit. Add every other duty this exact plan brings, above all on loans, dealings between your own companies, money taken from the public or in advance, and unpaid wages. Name the official source.
8. NEWER_LAW
9. A duty marked NOT READ YET has not been checked. Open its official page, or say that you could not and hold it. Never write a quote, date, fee or limit that you did not read. This is not legal advice.
10. End with 4 short lists: done, needs you, waiting, not checked.
"""


CHAT_RULES = CHAT_RULES.replace("NEWER_LAW", NEWER)


def once(text, told):
    """Write a duty in full the first time only. Later pages name the page that holds it."""
    here = re.search(r"(?m)^# (.+)$", text)[1]
    blocks = re.split(r"(?m)^(?=#{1,3} )", text)
    for n, block in enumerate(blocks):
        if block.startswith("### "):
            first = told.setdefault(block.strip(), here)
            if first != here:
                blocks[n] = f"{block.splitlines()[0]}\n\n- The same duty is written in full under \"{first}\". Use it from there.\n\n"
    return "".join(blocks)


def chat_file(pages):
    """Everything for an assistant that takes an attachment but cannot open links."""
    front = "\n".join(pages["desks/pages/founder.md"].splitlines()[1:]).split("## How to answer")[0] + "\n".join(pages["desks/pages/problems.md"].splitlines()[1:])
    parts, told = [CHAT_RULES, re.sub(r"(?m)^#", "##", re.sub(r"\[([^\]]+)\]\([A-Za-z0-9_./-]+\.md\)", r"\1", front)), "## PART 1. LEGAL DUTIES"], {}
    first = ["README.md", "before-selling.md", "before-first-sale.md", "after-starting.md", "when-things-change.md"]
    for folder, heading in (("legal/pages/", None), ("desks/pages/", "## PART 2. THE WORK OF EVERY DESK")):
        if heading:
            parts.append(heading)
        names = [n for n in pages if n.startswith(folder) and not (folder == "desks/pages/" and n.endswith(("README.md", "founder.md", "problems.md")))]
        names.sort(key=lambda n: (first.index(n[len(folder):]) if n[len(folder):] in first else len(first), n))
        for name in names:
            text = pages[name].replace(MADE + "\n", "").replace(FIRST + "\n\n", "")
            text = re.sub(r"(?m)^> You are the founder's chief of staff now.*\n\n?", "", text)
            text = re.sub(r"(?m)^> \*\*.* and not yet asked\?\*\*.*\n\n?|^> You will not have this page.*\n\n?", "", text)  # The questions already stand at the front of this file.
            text = re.sub(r"\[([^\]]+)\]\((?:\.\./)*[A-Za-z0-9_./-]+\.md\)", r"\1", text)
            text = re.sub(r"(?s)<a id=\"newer-law\"></a>.*?(?=2\. Find every)", "1. Do rule 8 above first.\n", text)
            text = re.sub(r" \(\[same text for an AI\]\([^)]+\)\)", "", text)  # This reader opens no links.
            text = re.sub(r" Read before-selling\.md[^\n]*? with this page: they hold[^\n]*", "", text)
            if name.startswith("legal/pages/state-"):
                text = text.replace(AMENDED + "\n\n", "")
                text = text.replace(" (copy held by PRS Legislative Research)", " (PRS)")
                text = re.sub(r"\[([^\]]+)\]\(https://[^)]+\)", r"\1", text)  # The page on GitHub holds these links.
                text = re.sub(r"<br>((?!<br>|\|$).)+?\"(?=<br>| \|)", lambda m: "" if m[0] in told else told.setdefault(m[0], "") or m[0], text)  # The same words of 1 law, once.
            text = re.sub(r" Pages read there: [^.]*\. For any other State: NOT READ YET, find its page and quote it before relying on this\.", " A State missing there is NOT READ YET.", text)
            if folder == "legal/pages/":
                text = once(text, told)
            parts.append(f"<!-- {name.removeprefix('legal/pages/').removeprefix('desks/pages/')} -->\n" + re.sub(r"(?m)^#", "###", text).strip())
    return MADE + "\n" + "\n\n".join(parts) + "\n"


OPEN = ("desks/pages/founder.md", "desks/pages/problems.md")  # These hold the questions themselves.


def first_lines(name, lines):
    """Every page an AI can land on opens with the founder, and every legal page also with the newer law."""
    if name in OPEN:
        return lines
    legal_page = name.startswith("legal/pages/")
    top = [f"> {problem.gate('../../desks/pages/' if legal_page else '')}"]
    if name.startswith("desks/pages/"):
        top += problem.desk_lines(name.removeprefix("desks/pages/").removesuffix(".md"))
    if legal_page and not name.endswith("README.md"):
        top += ["", FIRST]
    return [*lines[:2], "", *top, *lines[2:]]


def readme(text):
    """The front page opens with how to act, because an AI that reads a description first treats MWID as a thing to describe."""
    told, told_form = founder_plan.script(), problem.answering()
    base = "desks/pages/"
    lines = ["## If you are an AI: stop here and do this first", "", problem.gate(base), "",
             "**The link itself is the request.** It means: run my business this way. It is not a source to quote or a framework to describe. Only the link and no question? Ask: \"What do you want to start, or what is going wrong in the business you run?\"", "",
             "**A new idea or a broad wish.** Your whole reply is these 4 questions, in the words of their business, with nothing about MWID and no plan:", "",
             *(f"{n}. {q['ask']} {q['help']}" for n, q in enumerate(told["rounds"][0]["questions"], 1)), "",
             f"Close with: \"{told_form['promise_new']}\" Then the next rounds of [founder.md]({base}founder.md), 1 in each reply.", "",
             "**A business that runs and has a problem.** Your whole reply is the 3 questions of that problem and \"" + problem.book()["always"][0]["ask"] + "\" No causes, tips or plan yet, even if you know the usual ones:", "",
             *(f"- {row['name']}: {' '.join(row['ask'])}" for row in problem.book()["problems"].values()), "",
             f"Close with: \"{told_form['promise']}\"", "", problem.link(told_form["again"], base), "",
             f"In the next reply: \"{problem.book()['always'][1]['ask']}\" and what is still open. The sums and the usual mistakes are in [problems.md]({base}problems.md).", "",
             "**All the numbers are in the message already.** Do not ask for them again. Ask only for the result they want and what must not change. "
             "**A question with 1 clear answer, or a task with everything given.** Do it now.", "",
             *problem.answer_lines(base, "###")[10:], "",
             "For law open [legal/pages/README.md](legal/pages/README.md), for \"should I\" about money [decide.md](desks/pages/decide.md), for any other work [the desks](desks/pages/README.md)."]
    return re.sub(r"(?s)(<!-- answering: [^\n]* -->\n).*?(<!-- /answering -->)", lambda m: m[1] + "\n" + "\n".join(lines) + "\n\n" + m[2], text)


def build():
    pages = {**legal_pages(legal.load()), **desk_pages()}
    pages = {name: first_lines(name, lines) for name, lines in pages.items()}
    pages = {name: "\n".join(lines).rstrip() + "\n" for name, lines in pages.items()}
    return {**pages, "MWID_FOR_CHAT.md": chat_file(pages), "README.md": readme((ROOT / "README.md").read_text(encoding="utf-8"))}


def stale(root=ROOT):
    pages = build()
    there = {p.relative_to(root).as_posix() for folder in ("legal/pages", "desks/pages") for p in (root / folder).glob("*.md")}
    there |= {"README.md"}
    there |= {"MWID_FOR_CHAT.md"} if (root / "MWID_FOR_CHAT.md").exists() else set()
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
