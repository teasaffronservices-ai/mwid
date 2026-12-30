"""A business that runs and has a problem: which problem is it, and what must the founder be asked before anybody advises?

  python3 mwid.py ask "members keep leaving"     prints the questions first
The questions, sums and usual mistakes are in onboarding/problems.yaml.
"""
from functools import lru_cache
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402

import plain  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MAIN = 5  # The first words of a problem name it. The later ones only support them.
BUYERS = {"customer", "customers", "clients", "client", "members", "member", "students", "patients", "guests"}  # Who left decides what the problem is.
NOT = {"nahi", "nahin", "nai"}  # The Hindi no turns coming and giving into leaving and not paying.
GONE = {"leave", "leaving", "left", "stopped", "stopping", "stop", "quit", "cancel"}


@lru_cache
def book():
    return yaml.safe_load((ROOT / "onboarding/problems.yaml").read_text(encoding="utf-8"))


@lru_cache
def answering():
    return yaml.safe_load((ROOT / "onboarding/answering.yaml").read_text(encoding="utf-8"))


def find(text):
    """The problem in the founder's words, or None. A stray word is not a problem."""
    said = set(re.findall(r"[a-z]+", plain.english(text)))
    if said & NOT and said & BUYERS and said & {"aate", "aata", "aati", "aa"}:
        return "customers_leave"
    if said & NOT and said & {"money", "payment", "unpaid"} and said & {"de", "dete", "deta", "deti", "mil", "milte", "milta"}:
        return "cash_short"
    scores = {}
    for key, row in book()["problems"].items():
        known = row["words"].split()
        hits = [w for w in known if w in said]
        score = sum(2 if known.index(w) < MAIN else 1 for w in hits)
        if key == "customers_leave" and not said & BUYERS and said & {"employee", "employees", "worker", "workers", "staff", "team", "manager"}:
            score = 0
        elif key == "customers_leave":
            score = score + 2 if said & BUYERS and said & GONE else 0 if not said & BUYERS and said & {"left", "stopped", "stopping"} else score
        if score >= 2:
            scores[key] = score
    return max(scores, key=lambda k: (scores[k], -list(book()["problems"]).index(k))) if scores else None


def questions(key):
    return [*book()["problems"][key]["ask"], *(q["ask"] for q in book()["always"])]


def steps(key):
    """The rows that keep a request open until the founder was heard and the answer was checked."""
    row = book()["problems"][key]
    return ([("founder", f"Ask the founder and write the answer down: {ask}") for ask in questions(key)]
            + [("sums", f"Work out: {' '.join(row['sums'])}"), ("look", f"Look up, with the page: {row['look']}"), ("trap", row["trap"]),
               ("shape", "Give the answer in the 7 parts of onboarding/answering.yaml, then go through its check list line by line.")])


def show(key):
    row = book()["problems"][key]
    first = [*row["ask"], book()["always"][0]["ask"]]
    print(f"ASK THE FOUNDER FIRST, in 1 message and with no advice yet ({row['name']}):")
    print("\n".join(f"  - {ask}" for ask in first))
    print(f"  In the next message: {book()['always'][1]['ask']}")
    print(f"The usual mistake: {row['trap']}")


def gate(base):
    """The line that stands at the top of every page an AI can land on."""
    return answering()["gate"].replace("FOUNDER", f"{base}founder.md")


def desk_lines(desk):
    """An AI often opens the desk page and never the list of problems, so the questions stand there too."""
    for row in book()["problems"].values():
        if desk in row.get("desks", "").split():
            return ["", f"> **{row['name']}, and not yet asked?** Send only this now: {' '.join(row['ask'])} {book()['always'][0]['ask']} Then close with: {answering()['promise']}", "",
                    f"> {link(answering()['again'], '')}"]
    return []


def link(text, base):
    return text.replace("FOUNDER", f"{base}founder.md").replace("PROBLEMS", f"{base}problems.md").replace("DESKS", f"{base}README.md")


def answer_lines(base, level="##"):
    told = answering()
    return [f"{level} How to answer", "", "| The founder brings | Your reply |", "|---|---|",
            *(f"| {k['when']} | {link(k['reply'], base)} |" for k in told["kinds"]), "",
            f"{level} The answer, in this order and nothing else", "", *(f"{n}. {row}" for n, row in enumerate(told["answer"], 1)), "",
            link(told["depth"], base), "",
            f"{level} Before you send it", "", *(f"- {row}" for row in told["check"])]


def page():
    told = book()
    lines = ["# A business that runs and has a problem", "",
             "Find the problem in the founder's words. Your whole first reply is its 3 questions and \"" + told["always"][0]["ask"] + "\" Leave out what they already told you. "
             "Your second reply asks what is still open and \"" + told["always"][1]["ask"] + "\" Then answer in the form at the end of this page. Two problems at once: take the one that decides the other, and say so.", ""]
    lines += [f"**{link(answering()['again'], '').replace('[this form](problems.md)', 'this page')}** The promise: \"{answering()['promise']}\"", ""]
    for row in told["problems"].values():
        lines += [f"## {row['name']}", "", *(f"{n}. {ask}" for n, ask in enumerate(row["ask"], 1)), "",
                  f"- Sums: {' '.join(row['sums'])}", f"- Look up: {row['look']}", f"- Usual mistake: {row['trap']}", ""]
    return lines + answer_lines("", "##")
