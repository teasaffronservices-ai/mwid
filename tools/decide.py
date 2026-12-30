"""Should I grow, borrow, hire, buy or raise money? Code does the sums and says stop when they say stop.

  python3 mwid.py decide                 write the form founder/decide.json and list what to fill
  python3 mwid.py decide --from FILE     work it out

It answers 5 questions: what 1 sale leaves, how long the cash lasts, what happens after the plan,
what is already owed, and what the money was promised for. A missing number is a question, never a guess.
"""
import argparse
from decimal import ROUND_CEILING, Decimal, InvalidOperation
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FORM = ROOT / "founder/decide.json"
ASK = {
    "question": "What do you want to decide?",
    "sales_per_active_month": "How many sales (orders, acres, nights, tickets) in 1 active month?",
    "price": "What does the customer pay you for 1 sale, or what commission do you keep?",
    "costs_per_sale": "Every cost that 1 more sale causes, by name: material, delivery, commission, discount, wages paid by the job",
    "other_profit_per_active_month": "What other products or services leave each active month after their own costs. 0 if none",
    "active_months": "In how many months of the year do you really sell? 12 if all",
    "fixed_per_month": "Costs that come every month even with no sale, with loan instalments you pay today",
    "cash": "How much money is in the bank and free to use today?",
    "owed_now": "Money already due, by name: wages, suppliers, tax, refunds. {} if none",
    "customers_paid_ahead": "Money customers paid for work not done yet. 0 if none",
}
PLAN = {
    "plan_extra_fixed": "What will the plan add to costs every month, instalment included? 0 if none",
    "plan_saves_per_sale": "How much will the plan save on each sale, for example less material? 0 if none",
    "plan_sales_times": "How many times today's sales do you expect after the plan? 1 if the same",
    "plan_sales_proof": "What proves that? A signed order, a test result, a waiting list. Empty if nothing yet",
}
PURPOSE = {
    "purpose_money": "Loan or grant received for a stated purpose. 0 if none",
    "purpose_spent": "How much of it was spent on that purpose",
    "purpose_units_planned": "How many units it was meant to buy. 0 if it does not apply",
    "purpose_units_bought": "How many were bought",
}
FIELDS = {**ASK, **PLAN, **PURPOSE}
TEXT = ("question", "plan_sales_proof")
MAPS = ("costs_per_sale", "owed_now")
PAGE = """
# Should I? The sums before growing, borrowing, hiring, buying or raising money

Use only the founder's numbers. A missing number is a question, never a guess. Show each sum.

1. **What 1 sale leaves** = price or commission kept, less every cost that sale causes. Include discounts you pay.
2. **If that is zero or less: STOP.** More sales make the loss bigger. Say which cost must fall, and to what.
3. **Year** = what 1 sale leaves x sales in an active month x active months, less fixed costs x 12. Count the months with no sales.
4. **Break-even** = fixed costs of the year / what 1 sale leaves. Compare it with today's sales.
5. **Cash life** = free cash after money already due / monthly loss. Do it for today and for the plan.
6. **The plan** = the same sums with its extra cost, what it saves on each sale and the expected sales, and once more with today's sales only. Without proof of the extra sales, the second one decides.
7. **Money already due** (wages, suppliers, tax, refunds) comes first. If it is more than the cash: STOP growth, discounts and new leases.
8. **Money customers paid ahead** is work or a refund you owe. It is not profit and not free cash.
9. **Money given for a purpose**: received, less spent on it, must still be in the bank. Work out cost per unit bought, units still missing, and money needed for them. Do not use it for losses or for another company you control without the lender's written consent.
10. **Money from the public with a promised return**: stop and check registration first ([legal pages](../../legal/pages/README.md)).
11. A loss alone does not mean close. If the core earns cash before interest and wear, find what caused the loss before selling the business.

Answer in this form: STOP, NOT YET or GO, the reasons with sums, what must change, the smallest test, and what would change the answer.
"""


def money(value):
    value = Decimal(str(value)).quantize(Decimal("0.01"))
    return f"{value:,.2f}".removesuffix(".00")


def read(form):
    """Return typed values and the questions still open."""
    values, open_questions = {}, []
    for name, ask in FIELDS.items():
        raw = form.get(name)
        if name in TEXT:
            values[name] = str(raw or "").strip()
            if name == "question" and not values[name]:
                open_questions.append(ask)
            continue
        if raw is None or raw == "":
            open_questions.append(ask)
            continue
        try:
            if name in MAPS:
                if not isinstance(raw, dict):
                    raise ValueError
                values[name] = {str(k): Decimal(str(v)) for k, v in raw.items()}
                numbers = values[name].values()
            else:
                values[name] = Decimal(str(raw))
                numbers = [values[name]]
        except (InvalidOperation, ValueError):
            raise ValueError(f"{name}: give {'names with numbers' if name in MAPS else 'a number'}")
        if any(not n.is_finite() or n < 0 for n in numbers):
            raise ValueError(f"{name}: a number cannot be below 0")
    if "active_months" in values and not 1 <= values["active_months"] <= 12:
        raise ValueError("active_months: from 1 to 12")
    unknown = sorted(set(form) - set(FIELDS))
    if unknown:
        raise ValueError("not part of this form: " + ", ".join(unknown))
    return values, open_questions


def work_out(v):
    """Return (answer, sums, reasons). STOP beats NOT YET beats GO."""
    side = v["other_profit_per_active_month"]
    left = v["price"] - sum(v["costs_per_sale"].values())
    sales, months = v["sales_per_active_month"], v["active_months"]
    fixed = v["fixed_per_month"]
    year = (left * sales + side) * months - fixed * 12
    due = sum(v["owed_now"].values())
    free = v["cash"] - due
    sums, stop, wait = [], [], []

    def needed(cost, each=None):
        return max((cost * 12 - side * months) / (each or left), Decimal(0)).to_integral_value(ROUND_CEILING)
    sums.append(("left from 1 sale", left))
    sums.append(("active month", left * sales + side - fixed))
    sums.append(("year, before tax", year))
    if left > 0:
        sums.append(("sales needed in a year to break even", needed(fixed)))
    else:
        stop.append(f"Each sale loses {money(-left)}. More sales make the loss bigger. The costs of 1 sale must fall by more than {money(-left)}.")
    sums.append(("cash after money already due", free))
    if due > v["cash"]:
        stop.append(f"Money already due is {money(due)} and the cash is {money(v['cash'])}: short by {money(due - v['cash'])}. Pay what is due before growth, discounts or new leases.")

    def life(name, result):
        if result < 0:
            sums.append((f"months the cash lasts, {name}", max(free, Decimal(0)) / (-result / 12)))
        return result
    life("today", year)
    after_fixed = fixed + v["plan_extra_fixed"]
    saves = v["plan_saves_per_sale"]
    then = left + saves
    same = life("plan with today's sales", (then * sales + side) * months - after_fixed * 12)
    grown = life("plan with the sales expected", (then * sales * v["plan_sales_times"] + side) * months - after_fixed * 12)
    changed = v["plan_extra_fixed"] or saves or v["plan_sales_times"] != 1
    if saves > sum(v["costs_per_sale"].values()):
        raise ValueError("plan_saves_per_sale: a plan cannot save more on a sale than the sale costs")
    if saves and sales:
        sums.append(("saved in an active month", saves * sales))
        sums.append(("sales in a year for the saving to pay the plan's extra cost", (v["plan_extra_fixed"] * 12 / saves).to_integral_value(ROUND_CEILING)))
    if changed:
        sums += [("year after the plan, today's sales", same), ("year after the plan, sales expected", grown)]
        if then > 0:
            sums.append(("sales needed in a year after the plan", needed(after_fixed, then)))
        if grown < 0:
            stop.append(f"Even with the sales you expect, the plan loses {money(-grown)} in a year.")
        elif same < 0 and not v["plan_sales_proof"]:
            wait.append(f"With today's sales the plan loses {money(-same)} in a year, and nothing yet proves the extra sales. Test first.")
        elif same < 0:
            wait.append(f"The plan pays only if the extra sales come. Without them it loses {money(-same)} in a year. Check the proof: {v['plan_sales_proof']}")
    elif year < 0 < left:
        stop.append(f"At this size the year loses {money(-year)}.")
    ahead = v["customers_paid_ahead"]
    if ahead:
        sums.append(("owed to customers in work or refund", ahead))
        sums.append(("cash less everything owed", free - ahead))
        if ahead > free:
            (stop if due > v["cash"] else wait).append(f"Customers have paid {money(ahead)} for work not done, and only {money(max(free, Decimal(0)))} is free. Do not collect more in advance to fill old gaps.")
    given = v["purpose_money"]
    if given:
        rest = given - v["purpose_spent"]
        sums.append(("purpose money that must still be there", rest))
        missing = v["purpose_units_planned"] - v["purpose_units_bought"]
        if missing > 0 and v["purpose_units_bought"] > 0:
            each = v["purpose_spent"] / v["purpose_units_bought"]
            need = each * missing
            sums += [("units still to buy", missing), ("paid for each unit so far", each), ("money needed for the rest", need)]
            if need > rest:
                stop.append(f"{money(missing)} units are still to be bought. They need {money(need)} and {money(rest)} is left: short by {money(need - rest)}. None of it is free for anything else.")
        if rest > 0:
            wait.append(f"{money(rest)} was given for a stated purpose. Use it for nothing else without the giver's written consent.")
        if rest > v["cash"]:
            stop.append(f"{money(rest)} should still be in the bank, but only {money(v['cash'])} is there. Find where it went.")
    return ("STOP" if stop else "NOT YET" if wait else "GO"), sums, stop + wait


REST = {"cash": Decimal(0), "owed_now": {}, "customers_paid_ahead": Decimal(0), "purpose_money": Decimal(0), "purpose_spent": Decimal(0),
        "purpose_units_planned": Decimal(0), "purpose_units_bought": Decimal(0)}


def so_far(v):
    """With answers still missing: the sums already possible, and every reason to stop that no missing answer can remove."""
    sums, stop = [], []
    if "cash" in v and "owed_now" in v:
        due = sum(v["owed_now"].values())
        sums.append(("cash after money already due", v["cash"] - due))
        if due > v["cash"]:
            stop.append(f"Money already due is {money(due)} and the cash is {money(v['cash'])}: short by {money(due - v['cash'])}. Pay what is due before growth, discounts or new leases.")
    if "price" in v and "costs_per_sale" in v:
        left = v["price"] - sum(v["costs_per_sale"].values())
        if left <= 0:
            stop.append(f"Each sale loses {money(-left)}. More sales make the loss bigger.")
    if all(name in v for name in FIELDS if name not in TEXT and name not in REST):
        _, all_sums, reasons = work_out({**REST, **{k: x for k, x in v.items() if k not in REST}})
        sums += [row for row in all_sums if "cash" not in row[0]]
        stop += [r for r in reasons if r.startswith(("Even with", "At this size"))]
    return sums, stop


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="form", type=Path)
    args = parser.parse_args(argv)
    path = args.form or FORM
    try:
        if not path.exists():
            if args.form:
                raise ValueError(f"no file {path}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({n: ({} if n in MAPS else "") for n in FIELDS}, indent=1) + "\n", encoding="utf-8")
            print("Fill founder/decide.json with the founder's own numbers, then run this again. Ask:")
            print("\n".join(f"  {name}: {ask}" for name, ask in FIELDS.items()))
            return 0
        values, missing = read(json.loads(path.read_text(encoding="utf-8")))
        if missing:
            sums, stop = so_far(values)
            print("STOP. No missing answer can change this:\n" + "\n".join(f"  - {r}" for r in stop) + "\n" if stop else "NOT YET.")
            if sums:
                print("Sums already possible:\n" + "\n".join(f"  {name}: {money(value)}" for name, value in sums) + "\n")
            print("Still to ask the founder, never to guess:\n" + "\n".join(f"  - {q}" for q in missing))
            return 1
        answer, sums, reasons = work_out(values)
    except (ValueError, OSError) as error:
        print(f"Not done: {error}", file=sys.stderr)
        return 1
    print(f"{values['question']}\n\n{answer}")
    print("\n".join(f"  - {r}" for r in reasons) or "  - The sums allow it. Check the law next: python3 mwid.py legal")
    print("\nSums:\n" + "\n".join(f"  {name}: {money(value)}" for name, value in sums))
    print("\nThis is arithmetic on the founder's numbers, not financial advice. Check the law: python3 mwid.py legal")
    return 0


if __name__ == "__main__":
    sys.exit(main())
