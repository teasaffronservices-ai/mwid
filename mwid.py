"""MWID front door. Run this first, every time: python3 mwid.py

Code decides the next step here, so an AI cannot forget one.
  python3 mwid.py                                   re-read the rules if due, then show the next step
  python3 mwid.py begin --doing "..." --stage idea  start for a new idea (or --stage running)
  python3 mwid.py fact NAME yes|no|VALUE            record one fact about the business
  python3 mwid.py answer QUESTION "..."             record an onboarding answer (or --later)
  python3 mwid.py rule QUESTION STATUS ...          record a rule for this exact business
  python3 mwid.py read "RULE" --quote ...           record a shared rule you re-read yourself
  python3 mwid.py legal                             every legal duty for this kind of business, in order
  python3 mwid.py desks                             the 204 tasks and which code does the sums
  python3 mwid.py data                              the business tables; data new NAME makes one
  python3 mwid.py ask "what the founder wants"      open a request with its checklist
  python3 mwid.py run W0001                         read the records, do the sums, list the problems
  python3 mwid.py check W0001                       check the finished result
  python3 mwid.py step W0001 1 done "what you did"  answer one checklist step
  python3 mwid.py finish W0001 --proof "..."        close it, if nothing is missing
"""
import argparse
import json
from pathlib import Path
import subprocess
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
try:
    import decide  # noqa: E402
    import desk
    import deskwork
    import flow
    import legal
    import onboarding
    import own_rules
    import refresh_rules
    import tables
    import work
    from rule_validation import india_today
except ModuleNotFoundError as error:
    if error.name != "yaml":
        raise
    raise SystemExit("One package is missing. Run: python3 -m pip install -r requirements/founder.txt")

COMPANY = ROOT / "founder/company.json"
OWN = refresh_rules.PRIVATE / "own-rules.yaml"
LEDGER = ROOT / "governance/ledger"
STAGES = {"idea": "idea", "running": "sparse"}


def load():
    return json.loads(COMPANY.read_text(encoding="utf-8")) if COMPANY.exists() else None


def save(company):
    COMPANY.write_text(json.dumps(company, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def newer_copy():
    """Say when this copy of MWID is behind the public one. It never changes files."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=20)
    try:
        if not (ROOT / ".git").exists() or git("fetch", "--quiet").returncode:
            return None
        behind = git("rev-list", "--count", "HEAD..@{upstream}").stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return int(behind) if behind.isdigit() and int(behind) else None


def refresh(company, force=False):
    """The trigger. Any command that gives advice passes through here first."""
    report = refresh_rules.load_report()
    if force or refresh_rules.stale(report, company["facts"]):
        print("Reading the official pages behind the rules that touch this business...", flush=True)
        report = refresh_rules.run(company["facts"])
        data, state = legal.load(), legal.load_state()
        moved = [k for k, page in legal.refresh(data, state).items() if page["page"] == "not_found"]
        legal.save_state(state)
        if moved:
            print("The words behind these duties are no longer on their page. Read them again: " + ", ".join(moved))
        behind = newer_copy()
        if behind:
            print(f"MWID itself has {behind} newer updates. Get them with: git pull --ff-only")
    return report


def own_tasks(company):
    """Questions about this exact trade that nobody has settled yet."""
    import yaml
    pack = yaml.safe_load(OWN.read_text(encoding="utf-8")) if OWN.exists() else {"activity": company["doing"], "rules": []}
    _, holds = own_rules.review(pack, india_today())
    todo = {hold.split(":")[0] for hold in holds if "proof is missing" not in hold}
    place = company["facts"].get("state") or "India"
    return [task for task in own_rules.plan(company["doing"], place) if task["id"] in todo]


def sync(company):
    """One set of facts. What the kind of business settles is not asked again."""
    facts = legal.facts_for(legal.load(), legal.load_state())
    company["facts"].update({name: bool(facts[name]) for name in refresh_rules.FACTS if name in facts})
    save(company)


def next_steps(company, report):
    """One question for the founder and one job for the AI. Nothing else to choose from."""
    data, state = legal.load(), legal.load_state()
    duties, open_facts, _ = legal.assess(data, state)
    ask = None
    if not company["facts"].get("state"):
        ask = ("In which Indian state is the business? Name every state you sell in.", 'python3 mwid.py fact state "..."')
    elif not state["kinds"]:
        likely = legal.suggest(company["doing"], data["kinds"])
        names = "; ".join(f"{k} ({data['kinds'][k]['name']})" for k in likely) or "see python3 mwid.py legal kinds"
        ask = (f"Which of these describe the business, and is anything else sold or done? {names}",
               "python3 mwid.py legal is KIND [KIND ...]")
    else:
        question = legal.next_question(data, open_facts)
        if question:
            ask = (question[1], f"python3 mwid.py fact {question[0]} yes|no" if question[0] != "staff" else "python3 mwid.py fact staff NUMBER")
    if ask is None:
        question = onboarding.next_question({"answers": company["answers"], "deferred": company["deferred"]})
        if question and not question.get("complete"):
            choices = f" ({', '.join(question['choices'])})" if question.get("choices") else ""
            ask = (question["prompt"] + choices,
                   f"python3 mwid.py answer {question['id']} \"...\"   (or: answer {question['id']} --later)")
    held = [r for r in report["rules"] if r["state"] == "to_read"]
    tasks = own_tasks(company)
    duty = legal.next_duty(duties, data["stages"]) if state["kinds"] else None
    do = None
    if duty and duty["gate"]:
        do = (f"Legal duty, {data['stages'][duty['stage']]['name']}: {duty['title']}. {duty['why'].capitalize()}.",
              f"python3 mwid.py legal show {duty['id']}")
    elif tasks:
        task = tasks[0]
        do = (f"Research on official pages: {task['question']} Search: {task['search']}",
              f"python3 mwid.py rule {task['id']} applies|not_applicable|unknown --rule \"...\" --source https://... "
              "--quote \"exact words\" --next-check YYYY-MM-DD --evidence \"founder's proof, if any\"")
    elif held:
        rule = held[0]
        do = (f"Re-read this rule: {rule['rule']}. {rule['why']}. Page: {rule['source']}",
              f"python3 mwid.py read \"{rule['rule']}\" --quote \"exact words\" --amendments \"what you checked\" "
              "--amendments-source https://...")
    elif duty:
        do = (f"Legal duty, {data['stages'][duty['stage']]['name']}: {duty['title']}. {duty['why'].capitalize()}.",
              f"python3 mwid.py legal show {duty['id']}")
    return ask, do, len(tasks), len(held), duties


def show(company, report):
    ask, do, tasks, held, duties = next_steps(company, report)
    stops = legal.blockers(duties)
    usable = sum(not r["hold"] for r in report["rules"])
    print(f"Business: {company['doing']} ({company['stage']})")
    print(f"Rules read {report['date']}: {len(report['rules'])} touch this business, {usable} usable, {held} to re-read. "
          f"Trade questions open: {tasks} of {len(own_rules.DIMENSIONS)}.")
    print(f"Legal duties: {len(duties)}, of which {len(stops)} must be settled before selling or advertising. See: python3 mwid.py legal")
    if held or tasks or stops:
        print("Until these are settled: prepare drafts, but do not file, pay, publish or start selling on them.")
    print(f"\nASK THE FOUNDER: {ask[0]}\n  then: {ask[1]}" if ask else "\nASK THE FOUNDER: nothing now.")
    print(f"\nDO YOURSELF: {do[0]}\n  then: {do[1]}" if do else "\nDO YOURSELF: every rule is settled for today.")
    print("\nOPEN WORK:\n" + work.brief(work.FILE))
    print("\nWhen the founder asks for something: python3 mwid.py ask \"...\"")


def set_fact(company, name, value):
    if name == "state":
        company["facts"]["state"] = company["answers"]["state"] = value.strip()
    elif value == "unknown" and name in refresh_rules.FACTS:
        company["facts"][name] = None
    else:
        state = legal.load_state()
        legal.set_fact(legal.load(), state, name, value)
        legal.save_state(state)
        sync(company)


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("refresh", help="read the rules again now")
    commands.add_parser("rules", help="list every rule on hold and why")
    begin = commands.add_parser("begin")
    begin.add_argument("--doing", required=True, help="what the business makes, sells or does, in one line")
    begin.add_argument("--stage", choices=sorted(STAGES), required=True)
    begin.add_argument("--state", default="")
    fact = commands.add_parser("fact")
    fact.add_argument("name")
    fact.add_argument("value")
    reply = commands.add_parser("answer")
    reply.add_argument("question")
    reply.add_argument("text", nargs="?", default="")
    reply.add_argument("--later", action="store_true")
    rule = commands.add_parser("rule")
    rule.add_argument("dimension", choices=sorted(own_rules.DIMENSIONS))
    rule.add_argument("status", choices=own_rules.STATUSES)
    for name in ("rule", "source", "quote", "next-check", "evidence"):
        rule.add_argument(f"--{name}")
    commands.add_parser("read", add_help=False)
    commands.add_parser("legal", add_help=False)
    commands.add_parser("decide", add_help=False, help="should I grow, borrow, hire, buy or raise money?")
    ask = commands.add_parser("ask")
    ask.add_argument("text")
    ask.add_argument("--desk", help="only if the chosen desk is wrong")
    ask.add_argument("--task", type=int, help="the number of the desk's task, or 0 if none fits")
    for name in ("run", "check"):
        sub = commands.add_parser(name)
        sub.add_argument("id")
        sub.add_argument("--no-records", help="say why no records exist yet. This is shown to the founder")
    setting = commands.add_parser("set", help="record one of the founder's own numbers")
    setting.add_argument("name")
    setting.add_argument("value")
    desks = commands.add_parser("desks")
    desks.add_argument("desk", nargs="?")
    data = commands.add_parser("data")
    data.add_argument("action", nargs="?", choices=("new", "show"))
    data.add_argument("table", nargs="?")
    step = commands.add_parser("step")
    step.add_argument("id")
    step.add_argument("n", type=int)
    step.add_argument("result", choices=("done", "not_applicable"))
    step.add_argument("note")
    finish = commands.add_parser("finish")
    finish.add_argument("id")
    finish.add_argument("--proof", required=True)
    finish.add_argument("--outward", default=None, help=f"none, or any of: {', '.join(flow.OUTWARD)} (comma separated)")
    return parser


def log(action, note):
    sys.path.insert(0, str(ROOT / "governance"))
    import ledger
    ledger.add("mwid", action, note)


def show_checklist(item):
    for row in item["steps"]:
        mark = {"done": "done", "not_applicable": "n/a", None: "open"}[row["result"]]
        print(f"  {row['n']:>2} [{mark}] {row['step']}")


def run_task(args):
    """Close the first and last step of a desk task, only when code agrees."""
    item = work.load(work.FILE).get(args.id)
    if item is None or not item.get("task"):
        raise ValueError(f"{args.id} is not a desk task with data")
    spec, today = desk.find(item["desk"], item["task"]), india_today()
    done = {s["kind"]: s for s in item["steps"] if s["kind"] in ("data", "result")}
    if args.command == "run":
        if args.no_records:
            if len(args.no_records.split()) < 4:
                raise ValueError("say in one line why there are no records")
            form = desk.blank_form(args.id, spec)
            flow.close_by_code(work.FILE, args.id, "data", f"NO RECORDS: {args.no_records}")
            print(f"Recorded. Figures cannot be claimed in this result. Fill {form.relative_to(ROOT)}")
            return 0
        folder, results, problems, faults = desk.prepare(args.id, spec, today)
        if faults:
            print("Not usable yet:\n" + "\n".join(f"  {f}" for f in faults[:20]))
            for name in [n for n in desk.needed_tables(spec) if any(f.startswith(n) for f in faults)]:
                print(f"  {name} holds: {tables.describe(name)}")
            return 1
        flow.close_by_code(work.FILE, args.id, "data", f"{sum(map(len, results.values()))} rows worked out, {len(problems)} problems")
        opening = [n for j in spec.get("job", []) for n in deskwork.JOBS[j]["settings"] if "start" in desk.SETTING_LIST()[n]]
        if opening:
            values = desk.load_settings(today)
            print("Using: " + ", ".join(f"{n} {values[n]}" for n in dict.fromkeys(opening)) + ". Change one with: python3 mwid.py set NAME VALUE")
        for name, rows in results.items():
            print(f"{name}: {len(rows)} rows in {(folder / f'result-{name}.csv').relative_to(ROOT)}")
        print("\n".join(f"PROBLEM {p}" for p in problems) or "No problems found by code.")
        print(f"Answer each problem in {(folder / 'problems.csv').relative_to(ROOT)} and fill {(folder / 'output.csv').relative_to(ROOT)}")
        return 0
    if done["data"]["result"] is None:
        raise ValueError(f"first: python3 mwid.py run {args.id}")
    errors = desk.verify(args.id, spec, today, no_records=done["data"]["note"].startswith("NO RECORDS"))
    if errors:
        print("The result does not pass:\n" + "\n".join(f"  {e}" for e in errors[:30]))
        return 1
    flow.close_by_code(work.FILE, args.id, "result", "result passed every check")
    left = work.open_steps(work.load(work.FILE)[args.id])
    print(f"The result passes. Next, step {left[0]['n']}: {left[0]['step']}" if left else f"The result passes. Close it: python3 mwid.py finish {args.id} --proof \"...\"")
    return 0


def run(args, company):
    if args.command == "desks":
        print("\n".join(desk.listing(args.desk)))
        return 0
    if args.command == "data":
        if args.action and not args.table:
            raise ValueError("name the table")
        if args.action == "new":
            print(f"Made {tables.new(args.table).relative_to(ROOT)}. Columns: {tables.describe(args.table)}")
        elif args.action == "show":
            print(tables.describe(args.table))
        else:
            print("\n".join(tables.overview()))
        return 0
    if args.command == "set":
        print(f"{args.name} is now {desk.set_value(args.name, args.value)}")
        return 0
    if args.command in ("run", "check"):
        return run_task(args)
    if args.command == "begin":
        if company:
            raise ValueError("this copy already has a business. Change facts with: python3 mwid.py fact")
        own_rules.plan(args.doing)
        company = {"doing": " ".join(args.doing.split()), "stage": args.stage,
                   "facts": {"state": args.state} if args.state else {},
                   "answers": {"stage": STAGES[args.stage], "country": "india",
                               "activity": args.doing, **({"state": args.state} if args.state else {})},
                   "deferred": []}
        save(company)
        log("begin", f"{args.stage}: {company['doing']}")
    elif company is None:
        print("STEP 1. Ask the founder what the business makes, sells or does, whether it is an idea or already running, "
              "and which state it is in.\n  then: python3 mwid.py begin --doing \"...\" --stage idea|running --state \"...\"")
        return 0
    if args.command == "fact":
        set_fact(company, args.name, args.value)
        save(company)
        data, state = legal.load(), legal.load_state()
        question = legal.next_question(data, legal.assess(data, state)[1]) if state["kinds"] else None
        if question:  # Read the pages once, when the facts are in, not after each one.
            print(f"Recorded. ASK THE FOUNDER: {question[1]}\n  then: python3 mwid.py fact {question[0]} ...")
            return 0
    elif args.command == "answer":
        known = {q["id"] for q in onboarding.QUESTIONS}
        if args.question not in known:
            raise ValueError(f"no question called {args.question}")
        if args.later:
            company["deferred"] = sorted({*company["deferred"], args.question})
        elif not args.text.strip():
            raise ValueError("give the founder's answer, or --later")
        else:
            company["answers"][args.question] = args.text.strip()
            company["deferred"] = [q for q in company["deferred"] if q != args.question]
        save(company)
    elif args.command == "rule":
        row = own_rules.record(OWN, company["doing"], {
            "dimension": args.dimension, "status": args.status, "rule": args.rule, "source": args.source,
            "quote": args.quote, "next_check": args.next_check, "evidence": args.evidence}, india_today(),
            check_quote=lambda r: refresh_rules.check_quote(r, r["quote"], r["source"]))
        print("Recorded." if row.get("code_checked", True) else
              "Recorded as read by you. Code could not open the page, so tell the founder that.")
    elif args.command == "step":
        left = flow.answer(work.FILE, args.id, args.n, args.result, args.note)
        print(f"Next, step {left[0]['n']}: {left[0]['step']}" if left else
              f"Every step is answered. Close it: python3 mwid.py finish {args.id} --proof \"...\"")
        return 0
    report = refresh(company, force=args.command == "refresh")
    if args.command == "rules":
        print(refresh_rules.summary(report))
    elif args.command == "ask":
        item, ranked = flow.start(work.FILE, args.text, args.desk, args.task)
        if item is None and isinstance(ranked, dict):
            print(f"{ranked['desk']} takes this. Which task is it? Nothing is recorded yet:")
            for n, title in enumerate(ranked["tasks"], 1):
                print(f"  {n}. {title}")
            print(f"Then: python3 mwid.py ask {json.dumps(args.text, ensure_ascii=False)} --desk {ranked['desk']} --task N   (0 if none fits)")
            return 0
        for note in flow.cautions(args.text):
            print(f"CAREFUL {note}")
        if re.search(r"\bshould (i|we)\b", args.text, re.I):
            print("First work out whether the money allows it: python3 mwid.py decide")
        if item is None:
            print("Pick the desk that fits best, then open it. Nothing is recorded yet:")
            for name in ranked:
                print(f"  python3 mwid.py ask {json.dumps(args.text, ensure_ascii=False)} --desk {name}")
            print("If none fits: --desk strategy.direction, and follow docs/PLAN.md section 7. Never refuse it.")
            return 0
        log("request-opened", f"{item['id']} {item['desk']}")
        print(f"{item['id']} goes to {item['desk']}." + (f" Task: {item['task']}" if item.get("task") else " No standard task, so the whole playbook applies."))
        if not ranked and not args.desk:
            print("No desk fits yet. Follow the new capability steps in docs/PLAN.md section 7. Never refuse it.")
        kinds = flow.outward_kinds(args.text)
        if kinds:
            print(f"This sounds like it leaves the company ({', '.join(kinds)}). Prepare it, then the founder says yes.")
        for hold in flow.rule_holds(item["desk"], report):
            print(f"HOLD {hold}")
        show_checklist(item)
        print(f"Answer each one: python3 mwid.py step {item['id']} 1 done|not_applicable \"what you did\"")
    elif args.command == "finish":
        item = work.load(work.FILE).get(args.id)
        if item is None:
            raise ValueError(f"no request {args.id}")
        if item["state"] == "done":
            raise ValueError(f"{args.id} is already done")
        expected = flow.outward_kinds(item["request"])
        if args.outward is None and expected:
            raise ValueError(f"this request mentions {', '.join(expected)}. Add --outward {','.join(expected)}, "
                             "or --outward none if you only made a private draft")
        kinds = [k.strip() for k in (args.outward or "none").split(",") if k.strip() not in ("", "none")]
        row, holds = flow.finish(work.FILE, args.id, args.proof, kinds=kinds, report=report, ledger=LEDGER,
                                 own_holds=own_rules_holds(company))
        log(f"request-{row['state']}", f"{args.id} {row['note']}")
        print(f"{args.id} {row['state']}: {row['note']}")
        if row["state"] == "done" and own_rules_holds(company):
            print("This closes the piece of work only. Selling and advertising stay blocked: python3 mwid.py legal")
        for hold in holds:
            print(f"HOLD {hold}")
    else:
        show(company, report)
    return 0


def own_rules_holds(company):
    """Everything that must be settled before this business sells or advertises."""
    duties, _, _ = legal.assess(legal.load(), legal.load_state())
    kinds = [] if legal.load_state()["kinds"] else ["the kind of business is not confirmed"]
    return kinds + legal.blockers(duties) + [f"{task['id']} is not settled for this exact business" for task in own_tasks(company)]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["read"]:
        return refresh_rules.main(argv)
    if argv[:1] == ["decide"]:
        return decide.main(argv[1:])
    if argv[:1] == ["legal"]:
        company = load()
        if company is None:
            return run(build_parser().parse_args([]), None)
        code = legal.main(argv[1:])
        sync(company)
        return code
    args = build_parser().parse_args(argv)
    try:
        return run(args, load())
    except (ValueError, KeyError, OSError) as error:
        print(f"Not done: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
