"""The founder first: what they want, what the market allows, and the plan closest to what they want.

  python3 mwid.py plan                                   the next step, always 1 step
  python3 mwid.py plan say feel "their own words"        an answer. Add --number 999 where a figure is asked
  python3 mwid.py plan notsure feel                      not known yet. It becomes something to test, never a guess
  python3 mwid.py plan own "question" "answer"           a question you added because this exact trade or answer needs it
  python3 mwid.py plan market rivals --found "..." --source https://... [--source ...] [--prices 799,999] [--number 300] [--guess]
  python3 mwid.py plan fit                               every wish against the market, and the nearest ways to make them meet
  python3 mwid.py plan paths [--from FILE]               write the form for 3 paths, or check a filled one
  python3 mwid.py plan choose 1 --words "the founder's yes"
  python3 mwid.py plan later --why "..."                 the founder wants no questions now

No plan, name, product idea or list of laws comes before the questions. Private: founder/plan.json.
"""
import argparse
from decimal import ROUND_CEILING, Decimal, InvalidOperation
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402

import legal  # noqa: E402
import problem  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "founder/plan.json"
FORM = ROOT / "founder/paths.json"
OWN_NEEDED = 2
PER_MESSAGE = 4
WEEKS = Decimal(52) / 12
# Words that fit every business say nothing about this one.
EMPTY = ("define your niche", "target audience", "high quality", "good quality", "best quality", "stand out", "build a strong brand",
         "leverage", "social media presence", "competitive pricing", "customer satisfaction", "scale the business")


@lru_cache
def script():
    return yaml.safe_load((ROOT / "onboarding/founder.yaml").read_text(encoding="utf-8"))


@lru_cache
def every_kind():
    return yaml.safe_load((ROOT / "legal/kinds.yaml").read_text(encoding="utf-8"))


def blank():
    return {"answers": {}, "notsure": [], "own": [], "market": {}, "paths": None, "chosen": None, "later": None}


def load(path=None):
    path = path or FILE
    if not path.exists():
        return blank()
    try:
        return {**blank(), **json.loads(path.read_text(encoding="utf-8"))}
    except ValueError as error:
        raise ValueError(f"founder/plan.json is damaged ({error}). Bring back your last good copy, or move it away and answer again")


def save(state, path=None):
    path = path or FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    temporary.replace(path)


def trade(company):
    """The questions and the unit word of this trade, from the founder's own description."""
    kinds = legal.load_state()["kinds"] or legal.suggest(company["doing"], every_kind())[:1]
    facts = {fact for kind in kinds for fact in every_kind()[kind]["is"]}
    groups = script()["trades"]
    return next((g for g in groups if g["fact"] in facts), groups[-1])


def questions(company, group=None):
    """Every question for this founder in rounds, in the words of the trade."""
    told, group = script(), group or trade(company)
    running = company["stage"] == "running"
    rounds = [{"name": r["name"], "questions": [q for q in r["questions"] if not (running and q["id"] in told["running"]["skip"])]} for r in told["rounds"]]
    if running:
        rounds[0]["questions"].insert(0, {"id": "now", **told["running"]["now"]})
    rounds.insert(2, {"name": "This trade", "questions": group["questions"]})
    return [{"name": r["name"], "questions": [{**q, "ask": q["ask"].replace("{unit}", group["unit"]), "help": q.get("help", "")} for q in r["questions"]]}
            for r in rounds if r["questions"]]


def wishes(company):
    return [q["id"] for r in questions(company) for q in r["questions"] if q.get("wish")]


def settled(state, name):
    return name in state["answers"] or name in state["notsure"]


def next_round(state, company):
    """(round name, open questions), or None when the founder has been heard."""
    for part in questions(company):
        waiting = [q for q in part["questions"] if not settled(state, q["id"])]
        if waiting:
            return part["name"], waiting[:PER_MESSAGE]
    return None


def stage(state, company):
    if state["chosen"]:
        return "chosen"
    if state["later"]:
        return "later"
    if next_round(state, company):
        return "ask"
    if len(state["own"]) < OWN_NEEDED:
        return "own"
    if any(m["id"] not in state["market"] for m in script()["market"]):
        return "market"
    return "choose" if state["paths"] else "paths"


def number(text, name):
    try:
        value = Decimal(re.sub(r"[,\s]|rs\.?|₹", "", str(text), flags=re.I))
    except InvalidOperation:
        raise ValueError(f"{name}: give 1 figure, for example 999")
    if not value.is_finite() or value < 0:
        raise ValueError(f"{name}: a figure cannot be below 0")
    return value


def say(state, company, name, words, figure=None):
    known = {q["id"]: q for r in questions(company) for q in r["questions"]}
    if name not in known:
        raise ValueError(f"no question called {name}. The questions are: {', '.join(known)}")
    if not words.strip():
        raise ValueError("give the founder's own words, or use notsure")
    entry = {"words": " ".join(words.split())}
    if known[name].get("number"):
        if figure is None:
            raise ValueError(f"this answer needs a figure too: --number. If the founder has none: python3 mwid.py plan notsure {name}")
        entry["number"] = str(number(figure, name))
    state["answers"][name] = entry
    state["notsure"] = [n for n in state["notsure"] if n != name]
    state["paths"] = state["chosen"] = None  # A plan made for other wishes is not this founder's plan any more.


def market(state, name, found, sources=(), prices=None, figure=None, guess=False):
    spec = next((m for m in script()["market"] if m["id"] == name), None)
    if spec is None:
        raise ValueError(f"no market check called {name}")
    if len(found.split()) < 4:
        raise ValueError("say in 1 line what you found")
    sources = list(dict.fromkeys(sources))
    if any(not re.match(r"https://[^\s/]+\.[^\s/]+", s) for s in sources):
        raise ValueError("a source is the full https:// address of the page you read")
    if len(sources) < spec["sources"] and not guess:
        raise ValueError(f"{name} needs {spec['sources']} different pages. If nothing can be found, add --guess: it is then shown as a guess to test")
    entry = {"found": " ".join(found.split()), "sources": sources, "guess": bool(guess)}
    if spec.get("prices"):
        listed = [number(p, "prices") for p in (prices or "").split(",") if p.strip()]
        if len(listed) < spec["prices"]:
            raise ValueError(f"give at least {spec['prices']} prices: --prices 799,999,1299,...")
        entry["prices"] = [str(p) for p in sorted(listed)]
    if spec.get("number"):
        if figure is None:
            raise ValueError(f"{name} needs a figure: --number")
        entry["number"] = str(number(figure, name))
        if name == "tax" and Decimal(entry["number"]) > 100:
            raise ValueError("tax: give the rate in percent, for example 5")
    state["market"][name] = entry
    state["paths"] = state["chosen"] = None


def rupees(value):
    return f"{Decimal(value).quantize(Decimal('1')):,}"


def up(value):
    return value.to_integral_value(ROUND_CEILING)


def fit(state):
    """Every figure the founder wished for against the market. Returns (rows, ways). A missing wish is said, never filled in."""
    wish = {k: Decimal(v["number"]) for k, v in state["answers"].items() if "number" in v}
    found = {k: Decimal(v["number"]) for k, v in state["market"].items() if "number" in v}
    prices = [Decimal(p) for p in state["market"].get("rivals", {}).get("prices", [])]
    rows, ways = [], []
    costs = found["cost_each"] + found["sell_each"]
    keep = 1 / (1 + found["tax"] / 100)

    def left(price):
        return price * keep - costs
    price, want = wish.get("price"), wish.get("profit_each")
    middle = prices[len(prices) // 2]
    if price is None:
        price = middle
        rows.append(("price", "TEST", f"no price was wished for, so the sums use {rupees(middle)}, the middle price of the {len(prices)} rivals"))
    elif price > prices[-1]:
        rows.append(("price", "STRETCH", f"{rupees(price)} is above all {len(prices)} rivals ({rupees(prices[0])} to {rupees(prices[-1])}). The reason to pay more must be seen before buying"))
    elif price < prices[0]:
        rows.append(("price", "STRETCH", f"{rupees(price)} is below all {len(prices)} rivals ({rupees(prices[0])} to {rupees(prices[-1])}). There may be room for a higher price"))
    else:
        rows.append(("price", "FITS", f"{rupees(price)} sits between the rivals ({rupees(prices[0])} to {rupees(prices[-1])}, middle {rupees(middle)})"))
    real = left(price)
    sums = f"{rupees(price)} less tax {rupees(price - price * keep)}, making {rupees(found['cost_each'])} and selling {rupees(found['sell_each'])} leaves {rupees(real)}"
    if want is None:
        rows.append(("profit_each", "TEST" if real > 0 else "CLASH", sums))
    elif real >= want:
        rows.append(("profit_each", "FITS", f"{sums}. Wished: {rupees(want)}"))
    else:
        rows.append(("profit_each", "CLASH", f"{sums}. Wished: {rupees(want)}, so {rupees(want - real)} is missing"))
        dearer = up((want + costs) / keep)
        ways.append(("price", f"keep the profit of {rupees(want)} and charge {rupees(dearer)}" + (", which is above every rival found" if dearer > prices[-1] else ", still inside the rivals' prices")))
        if real > 0:
            ways.append(("profit_each", f"keep the price of {rupees(price)} and accept {rupees(real)} from each"))
        cheaper = costs - (want - real)
        if cheaper > 0:
            ways.append(("cost", f"keep both, and bring making and selling together from {rupees(costs)} down to {rupees(cheaper)}"))
    each = min(real, want) if want is not None and want < real else real
    if "income" in wish:
        if each <= 0:
            rows.append(("income", "CLASH", "nothing is left from a sale, so no number of sales pays an income"))
        else:
            sales = up((wish["income"] + found["fixed"]) / each)
            hours = wish.get("hours")
            text = f"{rupees(wish['income'])} a month needs {rupees(sales)} sales a month at {rupees(each)} each, with {rupees(found['fixed'])} of fixed costs"
            if hours:
                text += f". That is {(hours * WEEKS * 60 / sales).quantize(Decimal('0.1'))} minutes of your time for each sale"
            rows.append(("income", "TEST", text + ". Reaching that many buyers is unproven until the first test"))
            most = found.get("capacity")
            if most and sales > most:
                rows.append(("capacity", "CLASH", f"{rupees(sales)} sales a month are needed and {rupees(most)} are possible. More buyers cannot repair this: what is sold, or how it is charged, must change"))
                ways.append(("offer", f"each of the {rupees(most)} possible sales must leave {rupees(up((wish['income'] + found['fixed']) / most))}, not {rupees(each)}: "
                                      "charge for time, a place, a month or a set instead of 1 piece, or add something that takes no extra room"))
            ways.append(("income", f"start with a smaller first goal: {rupees(up((wish['income'] / 4 + found['fixed']) / each))} sales a month pays a quarter of it"))
    start = found["first_batch"] * found["cost_each"]
    for name, words in (("money_in", "the money you can put in"), ("money_lose", "what you can afford to lose")):
        if name in wish:
            fits = start <= wish[name]
            rows.append((name, "FITS" if fits else "CLASH", f"the smallest first batch is {rupees(found['first_batch'])} at {rupees(found['cost_each'])}: {rupees(start)}, against {rupees(wish[name])}, {words}"))
    if "money_lose" in wish and start > wish["money_lose"]:
        ways.append(("money_lose", f"take paid orders first, or find a maker for {rupees((wish['money_lose'] / found['cost_each']).to_integral_value('ROUND_FLOOR')) if found['cost_each'] else 0} or fewer"))
    return rows, ways


def form(state, company):
    path = {"name": "", "for_you": "", "must": "", "keeps": {}, "gives_up": {}, "price": 0, "profit_each": 0, "sales_a_month": 0, "start_money": 0,
            "test": {"do": "", "days": 0, "pass": 0, "stop": 0}, "first_steps": ["", "", ""]}
    return {"how": "Fill 3 paths, the one closest to the founder's wishes first. Every wish goes in keeps (how it is kept) or in gives_up (what the market said). "
                   f"Wishes: {', '.join(n for n in wishes(company) if n in state['answers'])}. must says how the path protects the 1 thing that may not change. best is 1, 2 or 3. why names the founder's own words.",
            "paths": [path, path, path], "best": 1, "why": ""}


def check_paths(state, company, filled):
    """Refuse a plan that would fit anybody, forgets a wish, or does not add up."""
    faults, paths = [], filled.get("paths") or []
    if len(paths) != 3:
        return ["give exactly 3 paths"]
    mine = [n for n in wishes(company) if n in state["answers"]]
    found = {k: Decimal(v["number"]) for k, v in state["market"].items() if "number" in v}
    lose = state["answers"].get("money_lose", {}).get("number")
    for n, path in enumerate(paths, 1):
        text = json.dumps(path, ensure_ascii=False).lower()
        faults += [f"path {n}: \"{words}\" fits any business. Say it for this founder" for words in EMPTY if words in text]
        for name in mine:
            kept, dropped = path.get("keeps", {}).get(name, ""), path.get("gives_up", {}).get(name, "")
            if bool(str(kept).strip()) == bool(str(dropped).strip()):
                faults.append(f"path {n}: {name} (\"{state['answers'][name]['words'][:60]}\") must be in keeps or in gives_up, once")
        said = [" ".join(str(s).lower().split()) for part in ("keeps", "gives_up") for s in path.get(part, {}).values() if str(s).strip()]
        if len(set(said)) < len(said) or any(len(s.split()) < 4 for s in said):
            faults.append(f"path {n}: say for each wish, in its own words, how it is kept or what forces it to go. The same line twice says nothing")
        if state["answers"].get("must") and len(str(path.get("must", "")).split()) < 4:
            faults.append(f"path {n}: must needs 1 line on how this path protects what may not change: {state['answers']['must']['words']}")
        if len(str(path.get("for_you", "")).split()) < 12:
            faults.append(f"path {n}: for_you needs 1 or 2 real sentences to this founder")
        steps = [s for s in path.get("first_steps", []) if len(str(s).split()) >= 4]
        if len(steps) < 3:
            faults.append(f"path {n}: give 3 first steps. The first must be possible today")
        test = path.get("test", {})
        try:
            price, each, start, sales = (number(path.get(k, ""), f"path {n} {k}") for k in ("price", "profit_each", "start_money", "sales_a_month"))
            days, passed, stop = (number(test.get(k, ""), f"path {n} test {k}") for k in ("days", "pass", "stop"))
        except ValueError as error:
            faults.append(str(error))
            continue
        if not (days and passed > stop) or len(str(test.get("do", "")).split()) < 5:
            faults.append(f"path {n}: the test needs what to do, a number of days, and a pass number above the stop number")
        most = price / (1 + found["tax"] / 100)
        if each > most:
            faults.append(f"path {n}: {rupees(each)} cannot be left from {rupees(price)}, which is {rupees(most)} after tax")
        elif each > most - found["cost_each"] - found["sell_each"] + 1 and "cost" not in path.get("gives_up", {}):
            faults.append(f"path {n}: with the costs found, {rupees(price)} leaves {rupees(most - found['cost_each'] - found['sell_each'])}, not {rupees(each)}. "
                          "If this path has lower costs, say how under gives_up: cost")
        left = each * sales - found["fixed"]
        for name, real, met in (("price", price, lambda w: price == w), ("profit_each", each, lambda w: each >= w),
                                ("income", left, lambda w: left >= w), ("money_in", start, lambda w: start <= w)):
            wish = state["answers"].get(name, {}).get("number")
            if wish is not None and met(Decimal(wish)) != bool(str(path.get("keeps", {}).get(name, "")).strip()):
                faults.append(f"path {n}: {name} is {rupees(real)} here and the wish was {rupees(wish)}, so it belongs in {'keeps' if met(Decimal(wish)) else 'gives_up'}")
        if lose is not None and start > Decimal(lose):
            faults.append(f"path {n}: {rupees(start)} is spent before a customer pays, and the founder can lose {rupees(lose)}")
    best = filled.get("best")
    if best not in (1, 2, 3):
        faults.append("best must be 1, 2 or 3")
    if len(str(filled.get("why", "")).split()) < 12:
        faults.append("why needs 1 or 2 sentences that use the founder's own words")
    names = [str(p.get("name", "")).strip().lower() for p in paths]
    if len(set(names)) != 3 or "" in names:
        faults.append("each path needs its own name")
    return faults


def show_round(name, asked):
    print(f"ASK THE FOUNDER, in this 1 message and nothing else ({name}):")
    for q in asked:
        print(f"  - {q['ask']}" + (f" ({q['help']})" if q["help"] else ""))
        print(f"      python3 mwid.py plan say {q['id']} \"their words\"" + (" --number 0" if q.get("number") else ""))
    print("Use the words of their business. Skip what they already told you and record it. \"Not sure\" is a good answer: plan notsure NAME.\n"
          "Start with 1 line on what their last answers changed. Give no plan, name, product, price or law yet.")


def show_heard(state, company):
    known = {q["id"]: q["ask"] for r in questions(company) for q in r["questions"]}
    for name, entry in state["answers"].items():
        print(f"  {name}: {entry['words']}" + (f" [{rupees(entry['number'])}]" if "number" in entry else ""))
        known.pop(name, None)
    for name in state["notsure"]:
        print(f"  {name}: NOT SURE, so it must be tested")
    for row in state["own"]:
        print(f"  {row['question']} {row['answer']}")


def show(state, company):
    now = stage(state, company)
    if now == "ask":
        show_round(*next_round(state, company))
    elif now == "own":
        print(f"ASK {OWN_NEEDED - len(state['own'])} MORE QUESTION(S) OF YOUR OWN. Read the answers below. What would change this founder's plan and has not been asked? "
              "A contradiction, an unusual wish, a detail of this trade.")
        show_heard(state, company)
        print("  then: python3 mwid.py plan own \"question\" \"answer\"")
    elif now == "market":
        unit = trade(company)["unit"]
        todo = [m for m in script()["market"] if m["id"] not in state["market"]]
        print(f"LOOK IT UP for this founder's customer, place, price and taste ({len(todo)} left):\n  {todo[0]['find'].replace('{unit}', unit)}")
        who = state["answers"].get("customer", {}).get("words")
        if who:
            print(f"  The customer, in the founder's words: {who}")
        extra = " --prices 799,999,..." if todo[0].get("prices") else " --number 0" if todo[0].get("number") else ""
        print(f"  then: python3 mwid.py plan market {todo[0]['id']} --found \"...\" --source https://...{extra}")
    elif now == "paths":
        show_fit(state)
        print("\nNow make 3 paths: python3 mwid.py plan paths")
    elif now == "choose":
        show_paths(state)
        print("\nASK THE FOUNDER which path, or what to change. Then: python3 mwid.py plan choose 1 --words \"their yes\"")
    elif now == "later":
        print(f"The founder put the questions off: {state['later']}. Say with every plan that it was not made for their wishes. Start again: python3 mwid.py plan say feel \"...\"")
    else:
        path = state["paths"]["paths"][state["chosen"]["path"] - 1]
        print(f"The founder chose: {path['name']}. First step: {path['first_steps'][0]}")


def show_fit(state):
    rows, ways = fit(state)
    print("WHAT THE FOUNDER WANTS AGAINST THE MARKET")
    for name, verdict, why in rows:
        print(f"  {verdict:8}{name}: {why}")
    guesses = [n for n, m in state["market"].items() if m["guess"]]
    if guesses:
        print(f"  GUESSES, to be tested first: {', '.join(guesses)}")
    must = state["answers"].get("must", {}).get("words")
    if ways:
        print("THE NEAREST WAYS TO MAKE THEM MEET" + (f". The founder said this must not change: {must}" if must else ""))
        print("\n".join(f"  - change the {name.replace('_', ' ')}: {how}" for name, how in ways))


def show_paths(state):
    filled = state["paths"]
    for n, path in enumerate(filled["paths"], 1):
        print(f"\nPATH {n}{', closest to what you want' if n == filled['best'] else ''}: {path['name']}\n  {path['for_you']}")
        print(f"  Price {rupees(path['price'])}, you keep {rupees(path['profit_each'])} from each, {rupees(path['sales_a_month'])} sales a month, {rupees(path['start_money'])} at risk before anyone pays")
        if path.get("must"):
            print(f"  WILL NOT CHANGE: {path['must']}")
        for name, how in path["keeps"].items():
            print(f"  KEEPS {name}: {how}")
        for name, how in path["gives_up"].items():
            print(f"  GIVES UP {name}: {how}")
        print(f"  Test: {path['test']['do']} In {path['test']['days']} days: go on at {path['test']['pass']}, stop at {path['test']['stop']}.")
        print("\n".join(f"  {k}. {s}" for k, s in enumerate(path["first_steps"], 1)))
    print(f"\nWhy path {filled['best']}: {filled['why']}")


def parser():
    top = argparse.ArgumentParser(prog="python3 mwid.py plan", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = top.add_subparsers(dest="command")
    line = commands.add_parser("say")
    line.add_argument("name")
    line.add_argument("words")
    line.add_argument("--number")
    commands.add_parser("notsure").add_argument("name")
    own = commands.add_parser("own")
    own.add_argument("question")
    own.add_argument("answer")
    look = commands.add_parser("market")
    look.add_argument("name")
    look.add_argument("--found", required=True)
    look.add_argument("--source", action="append", default=[])
    look.add_argument("--prices")
    look.add_argument("--number")
    look.add_argument("--guess", action="store_true")
    commands.add_parser("fit")
    commands.add_parser("heard", help="everything the founder said")
    commands.add_parser("paths").add_argument("--from", dest="form", type=Path)
    pick = commands.add_parser("choose")
    pick.add_argument("path", type=int, choices=(1, 2, 3))
    pick.add_argument("--words", required=True)
    commands.add_parser("later").add_argument("--why", required=True)
    return top


def main(argv, company):
    args, state = parser().parse_args(argv), load()
    if args.command == "say":
        say(state, company, args.name, args.words, args.number)
        state["later"] = None
    elif args.command == "notsure":
        if args.name not in {q["id"] for r in questions(company) for q in r["questions"]}:
            raise ValueError(f"no question called {args.name}")
        state["answers"].pop(args.name, None)
        state["notsure"] = sorted({*state["notsure"], args.name})
        state["paths"] = state["chosen"] = None
    elif args.command == "own":
        if len(args.question.split()) < 4 or not args.answer.strip():
            raise ValueError("give the full question and the founder's answer")
        state["own"].append({"question": args.question, "answer": args.answer})
        state["paths"] = state["chosen"] = None
    elif args.command == "market":
        market(state, args.name, args.found, args.source, args.prices, args.number, args.guess)
    elif args.command == "later":
        state["later"] = args.why
    elif args.command == "heard":
        show_heard(state, company)
        return 0
    elif args.command in ("fit", "paths", "choose") and stage(state, company) in ("ask", "own", "market"):
        print("NOT YET. The founder or the market has not been heard to the end.")
    elif args.command == "fit":
        show_fit(state)
        return 0
    elif args.command == "paths":
        if args.form is None:
            FORM.write_text(json.dumps(form(state, company), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("Fill founder/paths.json, then: python3 mwid.py plan paths --from founder/paths.json")
            show_fit(state)
            return 0
        filled = json.loads(args.form.read_text(encoding="utf-8"))
        faults = check_paths(state, company, filled)
        if faults:
            print("Not this founder's plan yet:\n" + "\n".join(f"  {f}" for f in faults))
            return 1
        state["paths"], state["chosen"] = filled, None
    elif args.command == "choose":
        if not state["paths"]:
            raise ValueError("there are no checked paths to choose from")
        if len(args.words.split()) < 2:
            raise ValueError("give the founder's own words")
        state["chosen"] = {"path": args.path, "words": args.words}
    save(state)
    show(state, company)
    return 0


def page():
    """The same work for an AI that has only the link or the file."""
    told = script()
    lines = ["# The founder first", "",
             "**Does the business run already and have a problem or a decision to take, such as members who leave, too few sales, no profit, a loan? Then your whole first reply is the 3 questions of that problem in "
             "[problems.md](problems.md) and \"" + problem.book()["always"][0]["ask"] + "\" Give no causes, tips or plan yet, even if you know the usual ones.** If you cannot open that page, ask: "
             "how many customers, sales or cases a month and what each brings; what the last 10 people said; what it costs each month and what is left; and the result they want, by when.", "",
             "Use the rest of this page before anything else when a person brings an idea or a broad question, for example \"I want to start a clothing brand\". A plan that would fit anybody is a failure.", "",
             "## Your first reply", "",
             "1. Your whole first reply is 1 short line and round 1 below, at most 4 questions. No plan, headings, tables, budget, names, products, competitors or laws. Do not explain MWID.",
             "2. Put the questions in the words of their business. Leave out what they already told you.",
             "3. \"Not sure\" is a good answer. Turn it into something to test. Never fill it in for them and never offer your own guess as their wish.",
             "4. Skip a question whose answer is already clear, and never use more than 6 replies before the plan. Each next reply: 1 line on what their answers changed, then the next round. After the rounds, ask 2 questions of your own that only this founder's answers could raise.",
             "5. If they want no questions, say what will be missing, ask only feel, customer, profit from 1 sale and money they can lose, and go on.",
             f"6. {problem.answering()['again'].replace('[this form](PROBLEMS)', 'this page')} The promise: \"{problem.answering()['promise_new']}\"", "",
             "## The rounds", ""]
    trade_round = ["### This trade", "", "Ask the 3 questions of the first line that fits. The word in brackets is what 1 sale is called.", ""]
    trade_round += [f"- {g['fact'].replace('_', ' ')} ({g['unit']}): " + " ".join(q["ask"] for q in g["questions"]) for g in told["trades"]]
    for n, part in enumerate(told["rounds"]):
        if n == 2:
            lines += [*trade_round, ""]
        lines += [f"### {part['name']}", ""]
        lines += [f"- {q['ask'].replace('{unit}', 'piece, pack, visit or job')} {q['help']}" for q in part["questions"]] + [""]
    lines += [f"A business that already runs: read its records, ask \"{told['running']['now']['ask']}\", then leave out what the records show.", "",
              "## Then look at the market, for this founder only", "",
              "Search with their customer, place, price and taste. Give each finding its page. Mark what you could not find as a guess to test.", "",
              *[f"- {m['find'].replace('{unit}', 'sale')}" for m in told["market"]], "",
              "## Then put wish and market side by side", "",
              "Show 1 table: what they want, what the market says, and FITS, STRETCH (needs proof) or CLASH. Use these sums:", "",
              "1. Left from 1 sale = price / (1 + GST rate) - cost to make - cost to sell. Compare it with the profit they want.",
              "2. Sales needed a month = (income they want + fixed costs) / what 1 sale leaves. Compare it with the people they can reach and their hours.",
              "3. The most that can be served or made in a month = seats x turns x open days, or machines, or hours. If more sales are needed than are possible, this is the first thing to say: "
              "more buyers cannot repair it. Change what is sold or how it is charged: time, a place, a month, a set.",
              "4. First money at risk = smallest first batch x cost to make. It must not be more than they can lose.",
              "5. For every CLASH give the nearest ways out: a higher price, a smaller profit, a lower cost, or a smaller first goal. Never touch the 1 thing they said must not change.", "",
              *problem.answer_lines("")]
    return lines
