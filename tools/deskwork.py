"""The arithmetic and checks behind the desks. No model does any of this.

Each job takes typed tables, today's date and the founder's settings, and returns
(rows, problems). A rate, limit or target that belongs to the law or the founder
is an input. It is never written here.
"""
from collections import defaultdict
from datetime import timedelta
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
import math
import re

D0 = Decimal(0)
JOBS = {}


class Missing(ValueError):
    """The founder has not given a number that this job needs."""


def job(*tables, settings=(), optional=()):
    def keep(function):
        JOBS[function.__name__] = {"run": function, "tables": tables, "settings": settings, "optional": optional}
        return function
    return keep


def money(value):
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def pct(part, whole):
    return (Decimal(part) * 100 / Decimal(whole)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if whole else None


def total(rows, key):
    return sum((r[key] for r in rows if r[key] is not None), D0)


def group(rows, *keys):
    found = defaultdict(list)
    for row in rows:
        found[tuple(row[k] for k in keys) if len(keys) > 1 else row[keys[0]]].append(row)
    return found


def days(a, b):
    return (a - b).days


def tax_of(row):
    return row["cgst"] + row["sgst"] + row["igst"]


def tax_shape(row, label):
    """Net plus tax must be the total, and local and interstate tax never mix."""
    out = []
    if money(row["net"] + tax_of(row)) != row["gross"]:
        out.append(f"{label}: net {row['net']} plus tax {tax_of(row)} is not {row['gross']}")
    if row["igst"] and (row["cgst"] or row["sgst"]):
        out.append(f"{label}: has both IGST and CGST or SGST")
    if row["cgst"] != row["sgst"]:
        out.append(f"{label}: CGST and SGST differ")
    return out


# Finance

@job("invoices", "expenses", optional=("credit_notes",))
def ledger(t, today, s):
    problems, rows = [], []
    for r in t["invoices"]:
        problems += tax_shape(r, f"invoice {r['id']}")
        rows.append({"date": r["date"], "source": r["id"], "kind": "sale", "net": r["net"], "tax": tax_of(r), "gross": r["gross"]})
    for r in t["expenses"]:
        if money(r["net"] + r["tax"]) != r["gross"]:
            problems.append(f"expense {r['id']}: net plus tax is not the total")
        if r["personal"] == "unsure":
            problems.append(f"expense {r['id']}: ask the founder if this is personal")
        if r["personal"] == "no":
            rows.append({"date": r["date"], "source": r["id"], "kind": "expense", "net": -r["net"], "tax": -r["tax"], "gross": -r["gross"]})
    for r in t.get("credit_notes") or []:
        rows.append({"date": r["date"], "source": r["id"], "kind": "return", "net": -r["net"], "tax": -r["tax"], "gross": -r["gross"]})
    for key, same in group(t["expenses"], "date", "vendor", "gross").items():
        if len(same) > 1:
            problems.append(f"possible duplicate expense {', '.join(r['id'] for r in same)}: check the proof before removing one")
    for r in rows:
        if r["date"] > today:
            problems.append(f"{r['source']}: dated in the future")
    return sorted(rows, key=lambda r: (r["date"], r["source"])), problems


@job("bank", "receipts", optional=("bills", "expenses", "settlements"), settings=("match_days",))
def reconcile(t, today, s):
    """Match each bank line to 1 record: reference first, then amount and a near date. Ties are left open."""
    window = int(s["match_days"])
    records = [{"id": r["id"], "date": r["date"], "amount": r["amount"], "ref": r["ref"]} for r in t["receipts"] if r["mode"] in ("bank", "upi")]
    records += [{"id": r["id"], "date": r["date"], "amount": r["net"], "ref": r["bank_ref"]} for r in t.get("settlements") or []]
    records += [{"id": r["id"], "date": r["date"], "amount": -r["gross"], "ref": None} for r in t.get("expenses") or []]
    records += [{"id": r["id"], "date": r["due"], "amount": -(r["paid"] or D0), "ref": None} for r in t.get("bills") or [] if r["paid"]]
    left, rows, problems = list(records), [], []
    for by_ref in (True, False):
        for line in t["bank"]:
            if any(r["bank"] == line["id"] for r in rows):
                continue
            fits = [r for r in left if r["amount"] == line["amount"] and
                    ((r["ref"] and r["ref"] == line["ref"]) if by_ref else abs(days(r["date"], line["date"])) <= window)]
            if len(fits) == 1:
                left.remove(fits[0])
                rows.append({"bank": line["id"], "record": fits[0]["id"], "amount": line["amount"], "by": "reference" if by_ref else "amount and date"})
            elif len(fits) > 1 and not by_ref:
                problems.append(f"bank {line['id']}: {len(fits)} records fit ({', '.join(f['id'] for f in fits)}). Choose by proof")
    matched = {r["bank"] for r in rows}
    problems += [f"bank {b['id']}: {b['amount']} on {b['date']} has no record" for b in t["bank"] if b["id"] not in matched]
    problems += [f"record {r['id']}: {r['amount']} is not in the bank" for r in left]
    for account, lines in group(t["bank"], "account").items():
        previous = None
        for line in lines:
            if previous is not None and line["balance"] is not None and previous + line["amount"] != line["balance"]:
                problems.append(f"account {account}, line {line['id']}: balance does not follow. A line may be missing")
            previous = line["balance"]
    return rows, problems


@job("invoices", "invoice_lines", "products")
def invoice_check(t, today, s):
    problems, lines, rows = [], group(t["invoice_lines"], "invoice"), []
    for r in t["invoices"]:
        mine, label = lines.get(r["id"], []), f"invoice {r['id']}"
        problems += tax_shape(r, label)
        if not mine:
            problems.append(f"{label}: has no lines")
        for line in mine:
            if money(line["qty"] * line["price"] - (line["discount"] or D0)) != line["net"]:
                problems.append(f"{label}: line for {line['product']} does not multiply out")
        if mine and money(total(mine, "net")) != r["net"]:
            problems.append(f"{label}: lines add to {total(mine, 'net')}, not {r['net']}")
        if r["due"] < r["date"]:
            problems.append(f"{label}: due before it was raised")
        if len(r["id"]) > 16:
            problems.append(f"{label}: number is longer than 16 characters")
        rows.append({"invoice": r["id"], "net": r["net"], "tax": tax_of(r), "gross": r["gross"], "due": r["due"]})
    series = group([dict(r, prefix=re.sub(r"\d+$", "", r["id"]), n=int(re.search(r"(\d+)$", r["id"])[1])) for r in t["invoices"] if re.search(r"\d+$", r["id"])], "prefix")
    for prefix, same in series.items():
        numbers = {r["n"] for r in same}
        gaps = sorted(set(range(min(numbers), max(numbers) + 1)) - numbers)
        if gaps:
            problems.append(f"numbers missing in series {prefix or 'plain'}: {', '.join(map(str, gaps[:10]))}. Record each as cancelled or find it")
    return rows, problems


@job("bills", optional=("purchase_orders", "suppliers"))
def bill_check(t, today, s):
    problems, rows = [], []
    orders = {p["id"]: p for p in t.get("purchase_orders") or []}
    for key, same in group(t["bills"], "vendor", "number").items():
        if len(same) > 1:
            problems.append(f"bill {key[1]} from {key[0]} is entered {len(same)} times: {', '.join(r['id'] for r in same)}")
    for r in t["bills"]:
        found = tax_shape(r, f"bill {r['id']}")
        if tax_of(r) and not r["vendor_gstin"]:
            found.append(f"bill {r['id']}: charges GST with no GST number")
        if not r["received"]:
            found.append(f"bill {r['id']}: goods or work not received")
        order = orders.get(r["po"]) if r["po"] else None
        if orders and not order:
            found.append(f"bill {r['id']}: no matching purchase order")
        if order:
            if not order["approved"]:
                found.append(f"bill {r['id']}: order {order['id']} was never approved")
            if r["net"] > money((order["received_qty"] or D0) * order["unit_price"]):
                found.append(f"bill {r['id']}: is for more than was received on {order['id']}")
        problems += found
        rows.append({"bill": r["id"], "vendor": r["vendor"], "gross": r["gross"], "ok_to_schedule": not found})
    return rows, problems


@job("expenses")
def personal_spend(t, today, s):
    rows = [{"expense": r["id"], "date": r["date"], "vendor": r["vendor"], "amount": r["gross"], "mark": r["personal"]}
            for r in t["expenses"] if r["personal"] != "no"]
    return rows, [f"{r['expense']}: founder must say business or personal" for r in rows if r["mark"] == "unsure"]


@job("cash_plan", settings=("opening_cash", "minimum_cash"))
def cash_forecast(t, today, s):
    cash, floor, rows, problems = Decimal(str(s["opening_cash"])), Decimal(str(s["minimum_cash"])), [], []
    weeks = group(t["cash_plan"], "week_start")
    empty, short = [], []
    start = today - timedelta(days=today.weekday())
    for n in range(13):
        week = start + timedelta(weeks=n)
        lines = weeks.pop(week, [])
        if not lines:
            empty.append(week)
        low = cash + sum((x["inflow"] for x in lines if x["certain"]), D0) - total(lines, "outflow")
        cash += total(lines, "inflow") - total(lines, "outflow")
        rows.append({"week": week, "in": total(lines, "inflow"), "out": total(lines, "outflow"), "closing": cash, "closing_if_unsure_money_fails": low})
        if low < floor:
            short.append((week, low))
    if short:
        worst = min(short, key=lambda x: x[1])
        problems.append(f"week of {short[0][0]}: cash could fall to {short[0][1]}, below {floor}. {len(short)} of 13 weeks are short. Worst: {worst[1]} in the week of {worst[0]}")
    if empty:
        problems.append(f"week of {empty[0]}: nothing planned. Confirm these weeks are really empty: " + ", ".join(map(str, empty)))
    problems += [f"week of {w}: outside the 13 weeks or not a Monday" for w in sorted(weeks) if w >= start]
    return rows, problems


def open_invoices(t):
    paid = defaultdict(lambda: D0)
    for r in t.get("receipts") or []:
        if r["invoice"]:
            paid[r["invoice"]] += r["amount"]
    for r in t.get("credit_notes") or []:
        paid[r["invoice"]] += r["gross"]
    return [(r, r["gross"] - paid[r["id"]]) for r in t["invoices"]]


@job("invoices", "receipts", optional=("credit_notes",))
def receivables(t, today, s):
    rows, problems, known = [], [], {r["id"] for r in t["invoices"]}
    for r, left in open_invoices(t):
        if left < 0:
            problems.append(f"invoice {r['id']}: overpaid by {-left}")
        if left > 0:
            late = max(0, days(today, r["due"]))
            stage = ("not due" if not late else "polite reminder" if late <= 7 else "firm reminder" if late <= 30
                     else "call and new date" if late <= 60 else "founder decides next step")
            rows.append({"invoice": r["id"], "customer": r["customer"], "left": left, "days_late": late, "next": stage})
            if late:
                problems.append(f"invoice {r['id']}: {r['customer']} owes {left}, {late} days late: {stage}")
    problems += [f"receipt {r['id']}: names invoice {r['invoice']}, which does not exist" for r in t["receipts"] if r["invoice"] and r["invoice"] not in known]
    problems += [f"receipt {r['id']}: not linked to an invoice" for r in t["receipts"] if not r["invoice"]]
    return sorted(rows, key=lambda r: (-r["days_late"], -r["left"])), problems


@job("bills", settings=("cash_available", "small_supplier_days"))
def payables(t, today, s):
    """Order: legal limit for small suppliers, then critical, then due date. Stops where the cash stops."""
    cash, rows, problems = Decimal(str(s["cash_available"])), [], []
    limit = int(s["small_supplier_days"])
    waiting = []
    for r in t["bills"]:
        left = r["gross"] - (r["paid"] or D0)
        if left <= 0:
            continue
        due = min(r["due"], r["date"] + timedelta(days=limit)) if r["small_supplier"] else r["due"]
        if not r["received"]:
            problems.append(f"bill {r['id']}: hold, not received")
            continue
        waiting.append((due, not r["critical"], r, left))
    for due, _, r, left in sorted(waiting, key=lambda x: (x[0], x[1], x[2]["id"])):
        fits = left <= cash
        cash -= left if fits else 0
        rows.append({"bill": r["id"], "vendor": r["vendor"], "left": left, "pay_by": due, "days": days(due, today), "covered_by_cash": fits})
        if not fits:
            problems.append(f"bill {r['id']}: {left} due {due} is not covered by the cash available")
    return rows, problems


@job("settlements", optional=("bank",))
def settlement_check(t, today, s):
    rows, problems = [], []
    credits = {b["ref"]: b["amount"] for b in t.get("bank") or [] if b["ref"]}
    for r in t["settlements"]:
        expected = r["gross"] - r["refunds"] - r["fees"] - r["tax_on_fees"] - (r["withheld"] or D0)
        if expected != r["net"]:
            problems.append(f"settlement {r['id']}: should be {expected}, report says {r['net']}")
        if t.get("bank") is not None and credits.get(r["bank_ref"]) != r["net"]:
            problems.append(f"settlement {r['id']}: bank shows {credits.get(r['bank_ref'], 'nothing')} for {r['net']}")
        rows.append({"settlement": r["id"], "gross": r["gross"], "net": r["net"], "fee_pct": pct(r["fees"], r["gross"])})
    return rows, problems


@job("actuals", optional=("balances",), settings=("report_month",))
def profit_and_loss(t, today, s):
    rows, problems = [], []
    lines = [r for r in t["actuals"] if r["month"] == s["report_month"]]
    if not lines:
        problems.append(f"no figures for {s['report_month']}")
    by = {k: total([r for r in lines if r["kind"] == k], "amount") for k in ("income", "direct_cost", "overhead")}
    gross = by["income"] - by["direct_cost"]
    for name, value in (("income", by["income"]), ("direct cost", by["direct_cost"]), ("gross profit", gross),
                        ("overhead", by["overhead"]), ("operating profit", gross - by["overhead"])):
        rows.append({"line": name, "amount": value, "pct_of_income": pct(value, by["income"])})
    for day, same in group(t.get("balances") or [], "date").items():
        side = {k: total([r for r in same if r["kind"] == k], "amount") for k in ("asset", "liability", "equity")}
        if side["asset"] != side["liability"] + side["equity"]:
            problems.append(f"balance sheet {day}: assets {side['asset']} do not equal liabilities and equity {side['liability'] + side['equity']}")
    return rows, problems


@job("budget", "actuals", settings=("report_month", "variance_pct"))
def variance(t, today, s):
    month, limit = s["report_month"], Decimal(str(s["variance_pct"]))
    plan = {k: total(v, "amount") for k, v in group([r for r in t["budget"] if r["month"] == month], "line").items()}
    real = {k: total(v, "amount") for k, v in group([r for r in t["actuals"] if r["month"] == month], "line").items()}
    rows, problems = [], []
    for line in sorted(set(plan) | set(real)):
        gap = real.get(line, D0) - plan.get(line, D0)
        share = pct(gap, plan.get(line))
        rows.append({"line": line, "budget": plan.get(line), "actual": real.get(line), "gap": gap, "gap_pct": share})
        if line not in plan or line not in real:
            problems.append(f"{line}: only in the {'actuals' if line not in plan else 'budget'}")
        elif share is None or abs(share) > limit:
            problems.append(f"{line}: {gap} from budget. Give the reason with proof")
    return rows, problems


def unit_costs(t, problems):
    costs = {k: total(v, "amount") for k, v in group(t["costs"], "product").items()}
    problems += [f"product {p['id']}: no cost recorded" for p in t["products"] if p["active"] and p["id"] not in costs]
    return costs


@job("invoice_lines", "products", "costs", optional=("invoices",))
def profitability(t, today, s):
    problems, rows = [], []
    costs = unit_costs(t, problems)
    where = {r["id"]: r["channel"] or "not recorded" for r in t.get("invoices") or []}
    for key, lines in sorted(group([dict(x, channel=where.get(x["invoice"], "not recorded")) for x in t["invoice_lines"]], "product", "channel").items()):
        if key[0] not in costs:
            continue
        sales, qty = total(lines, "net"), total(lines, "qty")
        earned = money(sales - qty * costs[key[0]])
        rows.append({"product": key[0], "channel": key[1], "qty": qty, "sales": sales, "contribution": earned, "contribution_pct": pct(earned, sales)})
        if earned < 0:
            problems.append(f"{key[0]} on {key[1]}: loses {-earned}")
    return sorted(rows, key=lambda r: -r["contribution"]), problems


@job("products", "costs", settings=("cost_max_age_days", "minimum_margin_pct"))
def unit_margin(t, today, s):
    problems, rows = [], []
    costs = unit_costs(t, problems)
    for r in t["costs"]:
        if days(today, r["checked"]) > int(s["cost_max_age_days"]):
            problems.append(f"cost of {r['item']} for {r['product']} was last checked {r['checked']}")
    for p in t["products"]:
        if p["active"] and p["id"] in costs:
            margin = p["price"] - costs[p["id"]]
            share = pct(margin, p["price"])
            rows.append({"product": p["id"], "price": p["price"], "cost": costs[p["id"]], "margin": margin, "margin_pct": share})
            if share is None or share < Decimal(str(s["minimum_margin_pct"])):
                problems.append(f"{p['id']}: margin {share}% is below your floor")
    return rows, problems


@job("products", "costs", settings=("discount_pct", "minimum_margin_pct", "cost_per_order"))
def offer_guard(t, today, s):
    """What an offer leaves after product cost and the cost of getting 1 order."""
    problems, rows = [], []
    costs, cut = unit_costs(t, problems), Decimal(str(s["discount_pct"]))
    floor, extra = Decimal(str(s["minimum_margin_pct"])), Decimal(str(s["cost_per_order"]))
    if not 0 <= cut < 100 or not 0 <= floor < 100:
        raise ValueError("discount and floor must be from 0 to 99")
    for p in t["products"]:
        if not p["active"] or p["id"] not in costs:
            continue
        price = money(p["price"] * (100 - cut) / 100)
        left = price - costs[p["id"]] - extra
        lowest = ((costs[p["id"]] + extra) * 100 / (100 - floor)).quantize(Decimal("0.01"), rounding=ROUND_CEILING)
        ok = left * 100 >= floor * price and (p["min_price"] is None or price >= p["min_price"])
        rows.append({"product": p["id"], "offer_price": price, "left_per_order": left, "left_pct": pct(left, price), "lowest_safe_price": max(lowest, p["min_price"] or D0), "ok": ok})
        if not ok:
            problems.append(f"{p['id']}: offer price {price} is below the safe price {rows[-1]['lowest_safe_price']}")
    return rows, problems


@job("actuals", settings=("cash_now", "runway_months_wanted"))
def runway(t, today, s):
    months = sorted({r["month"] for r in t["actuals"]})[-3:]
    problems = [] if len(months) == 3 else [f"only {len(months)} months of figures, 3 are needed for a fair average"]
    if not months:
        return [], problems
    lines = [r for r in t["actuals"] if r["month"] in months]
    burn = money((total([r for r in lines if r["kind"] != "income"], "amount") - total([r for r in lines if r["kind"] == "income"], "amount")) / len(months))
    cash, want = Decimal(str(s["cash_now"])), Decimal(str(s["runway_months_wanted"]))
    last = None if burn <= 0 else (cash / burn).quantize(Decimal("0.1"))
    need = max(D0, money(burn * want - cash)) if burn > 0 else D0
    if last is not None and last < want:
        problems.append(f"cash lasts {last} months, you want {want}")
    return [{"monthly_loss": max(burn, D0), "months_left": last if last is not None else "not losing cash", "money_needed": need}], problems


@job("loans", settings=("warn_days", "credit_use_limit_pct"))
def loan_dues(t, today, s):
    rows, problems = [], []
    for r in t["loans"]:
        left = days(r["due"], today)
        rows.append({"loan": r["id"], "lender": r["lender"], "due": r["due"], "days": left, "emi": r["emi"], "credit_used_pct": pct(r["used"], r["limit"]) if r["limit"] and r["used"] is not None else None})
        if left <= int(s["warn_days"]):
            problems.append(f"{r['id']}: {r['emi']} {'is ' + str(-left) + ' days late' if left < 0 else 'due in ' + str(left) + ' days'}")
        if rows[-1]["credit_used_pct"] and rows[-1]["credit_used_pct"] > Decimal(str(s["credit_use_limit_pct"])):
            problems.append(f"{r['id']}: {rows[-1]['credit_used_pct']}% of the limit is used")
    return sorted(rows, key=lambda r: r["due"]), problems


@job("insurance", settings=("warn_days", "cover_needed"))
def insurance_gaps(t, today, s):
    rows = [{"policy": r["id"], "kind": r["kind"], "ends": r["end"], "days": days(r["end"], today), "sum": r["insured_sum"]} for r in t["insurance"]]
    problems = [f"{r['policy']}: {'ended' if r['days'] < 0 else 'ends'} {r['ends']}" for r in rows if r["days"] <= int(s["warn_days"])]
    problems += [f"{r['id']}: does not match the real activity, a claim could fail" for r in t["insurance"] if not r["activity_matches"]]
    live = {r["kind"].casefold() for r in rows if r["days"] >= 0}
    problems += [f"no live cover for {k}" for k in s["cover_needed"] if k.casefold() not in live]
    return rows, problems


# Tax. Rates, limits and shares come from tables whose rule was checked that period.

@job("invoices", optional=("credit_notes",), settings=("report_month", "home_state"))
def gst_sales(t, today, s):
    month, home, problems = s["report_month"], s["home_state"].casefold(), []
    mine = [r for r in t["invoices"] if r["date"].isoformat()[:7] == month]
    for r in mine:
        label = f"invoice {r['id']}"
        problems += tax_shape(r, label)
        if not r["hsn"]:
            problems.append(f"{label}: HSN or SAC code missing")
        local = r["place_of_supply"].casefold() == home
        if local and r["igst"]:
            problems.append(f"{label}: supply inside {s['home_state']} but IGST is charged")
        if not local and (r["cgst"] or r["sgst"]):
            problems.append(f"{label}: supply to {r['place_of_supply']} but CGST and SGST are charged")
    rows = []
    for kind, test in (("to GST registered buyers", lambda r: r["buyer_gstin"]), ("to other buyers", lambda r: not r["buyer_gstin"])):
        for place, lines in sorted(group([r for r in mine if test(r)], "place_of_supply").items()):
            rows.append({"kind": kind, "place": place, "count": len(lines), **{k: total(lines, k) for k in ("net", "cgst", "sgst", "igst")}})
    notes = [r for r in t.get("credit_notes") or [] if r["date"].isoformat()[:7] == month]
    if notes:
        rows.append({"kind": "credit notes", "place": "all", "count": len(notes), "net": -total(notes, "net"), "tax": -total(notes, "tax")})
    if not mine:
        problems.append(f"no invoices in {month}. Confirm before preparing a nil return")
    return rows, problems


def gst_pairs(t):
    portal = {(r["vendor_gstin"], r["number"].casefold().strip()): r for r in t["gst_2b"]}
    for r in t["bills"]:
        if tax_of(r):
            yield r, portal.pop((r["vendor_gstin"], r["number"].casefold().strip()), None)
    for r in portal.values():
        yield None, r


@job("bills", "gst_2b")
def gst_match(t, today, s):
    rows, problems = [], []
    for bill, seen in gst_pairs(t):
        if bill is None:
            rows.append({"number": seen["number"], "vendor": seen["vendor_gstin"], "tax": tax_of(seen), "result": "on portal, not in books"})
        elif seen is None:
            rows.append({"number": bill["number"], "vendor": bill["vendor"], "tax": tax_of(bill), "result": "in books, not on portal"})
        elif any(bill[k] != seen[k] for k in ("net", "cgst", "sgst", "igst")):
            rows.append({"number": bill["number"], "vendor": bill["vendor"], "tax": tax_of(bill), "result": f"differs, portal tax {tax_of(seen)}"})
        else:
            rows.append({"number": bill["number"], "vendor": bill["vendor"], "tax": tax_of(bill), "result": "matched" if bill["received"] else "matched, goods not received"})
        if rows[-1]["result"] != "matched":
            problems.append(f"{rows[-1]['number']}: {rows[-1]['result']}. Do not claim this credit yet")
    return rows, problems


@job("invoices", "bills", "gst_2b", optional=("credit_notes",), settings=("report_month", "credit_cgst", "credit_sgst", "credit_igst"))
def gst_payable(t, today, s):
    """Output tax less matched credit. IGST credit goes first; CGST and SGST never pay each other."""
    month = s["report_month"]
    mine = [r for r in t["invoices"] if r["date"].isoformat()[:7] == month]
    due = {k: total(mine, k) for k in ("cgst", "sgst", "igst")}
    credit = {k: Decimal(str(s[f"credit_{k}"])) for k in due}
    problems, held = [], D0
    for bill, seen in gst_pairs(t):
        if bill is None or bill["date"].isoformat()[:7] != month:
            continue
        if seen and bill["received"] and all(bill[k] == seen[k] for k in ("net", "cgst", "sgst", "igst")):
            for k in credit:
                credit[k] += bill[k]
        else:
            held += tax_of(bill)
    if held:
        problems.append(f"credit of {held} is left out until it matches the portal and goods are received")
    if [r for r in t.get("credit_notes") or [] if r["date"].isoformat()[:7] == month]:
        problems.append("credit notes exist this month. Reduce the output tax by tax head before filing")
    left, used = dict(due), defaultdict(lambda: D0)
    for source, targets in (("igst", ("igst", "cgst", "sgst")), ("cgst", ("cgst", "igst")), ("sgst", ("sgst", "igst"))):
        for target in targets:
            take = min(credit[source], left[target])
            credit[source] -= take
            left[target] -= take
            used[target] += take
    problems.append("not covered here: reverse charge, exempt supplies, blocked credit and late fees. The accountant confirms these")
    return [{"tax": k, "on_sales": due[k], "credit_used": used[k], "pay_in_cash": left[k], "credit_left": credit[k]} for k in ("igst", "cgst", "sgst")], problems


@job("tds_payments", settings=("rule_max_age_days",))
def tds_due(t, today, s):
    rows, problems = [], []
    for r in t["tds_payments"]:
        year = r["year_total_before"] + r["amount"]
        crossed = (r["single_limit"] is not None and r["amount"] > r["single_limit"]) or (r["year_limit"] is not None and year > r["year_limit"])
        if r["single_limit"] is None and r["year_limit"] is None:
            problems.append(f"{r['id']}: no limit recorded for section {r['section']}")
        expected = money(r["amount"] * r["rate_pct"] / 100) if crossed else D0
        rows.append({"payment": r["id"], "payee": r["payee"], "limit_crossed": crossed, "should_deduct": expected, "deducted": r["deducted"], "short": expected - r["deducted"]})
        if expected != r["deducted"]:
            problems.append(f"{r['id']}: deduct {expected}, recorded {r['deducted']}. If the year limit was crossed now, check tax on earlier payments")
        if crossed and not r["pan_ok"]:
            problems.append(f"{r['id']}: PAN not verified, a higher rate may apply")
        if r["deducted"] and not r["deposited"]:
            problems.append(f"{r['id']}: {r['deducted']} deducted but not deposited")
        if days(today, r["rule_checked"]) > int(s["rule_max_age_days"]):
            problems.append(f"{r['id']}: rate last checked {r['rule_checked']}. Read the rule again")
    return rows, problems


@job("tax_estimate", settings=("rule_max_age_days",))
def advance_tax(t, today, s):
    rows, problems = [], []
    for r in sorted(t["tax_estimate"], key=lambda r: r["quarter_due"]):
        profit = max(D0, r["income"] - r["cost"])
        year = max(D0, money(profit * r["tax_rate_pct"] / 100) - r["credits"])
        by_now = money(year * r["due_share_pct"] / 100)
        pay = max(D0, by_now - r["paid"])
        rows.append({"due": r["quarter_due"], "profit": profit, "tax_for_year": year, "due_by_then": by_now, "already_paid": r["paid"], "pay": pay})
        if days(today, r["rule_checked"]) > int(s["rule_max_age_days"]):
            problems.append(f"{r['quarter_due']}: rate and share last checked {r['rule_checked']}")
        if pay and days(r["quarter_due"], today) < 0:
            problems.append(f"{r['quarter_due']}: {pay} is late, interest may apply")
    problems.append("the rate used is your estimate. The accountant confirms slabs, surcharge, cess and scheme")
    return rows, problems


@job("tax_statement")
def tax_match(t, today, s):
    rows = [{"entry": r["id"], "payer": r["payer"], "amount_gap": r["amount"] - r["in_books_amount"], "tax_gap": r["tax"] - r["in_books_tax"]} for r in t["tax_statement"]]
    return rows, [f"{r['entry']} ({r['payer']}): amount differs by {r['amount_gap']}, tax by {r['tax_gap']}" for r in rows if r["amount_gap"] or r["tax_gap"]]


def dated(rows, key, today, warn, name, extra=lambda r: {}):
    out, problems = [], []
    for r in rows:
        if r[key] is None:
            continue
        left = days(r[key], today)
        out.append({"item": r[name], "date": r[key], "days": left, **extra(r)})
        if left <= (warn(r) if callable(warn) else int(warn)):
            problems.append(f"{r[name]}: {'passed ' + str(-left) + ' days ago' if left < 0 else 'in ' + str(left) + ' days'} ({r[key]})")
    return sorted(out, key=lambda r: r["date"]), problems


@job("licences", settings=("warn_days",))
def renewals(t, today, s):
    rows, problems = dated(t["licences"], "end", today, lambda r: r["renew_days"] or int(s["warn_days"]), "name", lambda r: {"authority": r["authority"], "proof": r["proof"]})
    return rows, problems + [f"{r['name']}: no end date. Confirm it does not expire" for r in t["licences"] if r["end"] is None]


@job("deadlines", settings=("rule_max_age_days",))
def due_soon(t, today, s):
    waiting = [r for r in t["deadlines"] if not r["done"]]
    rows, problems = dated(waiting, "due", today, 7, "what", lambda r: {"owner": r["owner"], "alert": "today" if days(r["due"], today) <= 1 else "this week" if days(r["due"], today) <= 7 else "later"})
    return rows, problems + [f"{r['what']}: date last checked {r['checked']}. Check for an extension or change" for r in waiting if days(today, r["checked"]) > int(s["rule_max_age_days"])]


@job("notices", settings=("warn_days",))
def notice_dates(t, today, s):
    rows, problems = dated(t["notices"], "last_date", today, s["warn_days"], "number", lambda r: {"from": r["from_whom"], "professional": r["professional"]})
    return rows, problems + [f"{r['number']}: no professional named" for r in t["notices"] if not r["professional"]]


# Strategy

@job("goals")
def goal_gap(t, today, s):
    rows = [{"goal": r["goal"], "metric": r["metric"], "reached_pct": pct(r["actual"], r["target"]), "gap": r["target"] - r["actual"], "days_left": days(r["due"], today)} for r in t["goals"]]
    return rows, [f"{r['goal']}: past its date at {r['reached_pct']}%" for r in rows if r["days_left"] < 0 and r["gap"] > 0]


@job("scenarios", settings=("cash_now",))
def scenario_cash(t, today, s):
    rows, problems = [], []
    if {r["name"] for r in t["scenarios"]} != {"best", "base", "worst"}:
        problems.append("best, base and worst are all needed")
    if len({len(v) for v in group(t["scenarios"], "name").values()}) > 1:
        problems.append("each case must cover the same months")
    for name, lines in group(t["scenarios"], "name").items():
        cash = low = Decimal(str(s["cash_now"]))
        for r in sorted(lines, key=lambda r: r["month"]):
            cash += r["sales"] - r["direct_cost"] - r["overhead"]
            low = min(low, cash)
        rows.append({"case": name, "months": len(lines), "cash_at_end": cash, "lowest_cash": low})
        if low < 0:
            problems.append(f"{name}: cash runs out, lowest point {low}")
    return rows, problems


@job("ideas")
def idea_rank(t, today, s):
    problems = [f"{r['id']}: fit and effort must be 1 to 5" for r in t["ideas"] if not (1 <= r["fit"] <= 5 and 1 <= r["effort"] <= 5)]
    rows = [{"idea": r["idea"], "score": r["fit"] * 2 - r["effort"], "evidence": r["evidence"]} for r in t["ideas"]]
    return sorted(rows, key=lambda r: -r["score"]), problems


@job("competitors", settings=("look_back_days",))
def rival_moves(t, today, s):
    recent = [r for r in t["competitors"] if 0 <= days(today, r["date"]) <= int(s["look_back_days"])]
    rows = []
    for (name, what), same in sorted(group(recent, "name", "what").items()):
        same.sort(key=lambda r: r["date"])
        first, last = same[0]["price"], same[-1]["price"]
        rows.append({"competitor": name, "what": what, "count": len(same), "latest": same[-1]["detail"], "price_change": last - first if first is not None and last is not None and len(same) > 1 else None, "link": same[-1]["link"]})
    return rows, [] if recent else ["nothing recorded in this period"]


@job("voice")
def voice_themes(t, today, s):
    rows = [{"theme": theme, "count": len(v), "bad": sum(r["mood"] == "bad" for r in v), "sources": len({r["source"] for r in v}), "example": v[0]["text"][:120]} for theme, v in group(t["voice"], "theme").items()]
    return sorted(rows, key=lambda r: (-r["bad"], -r["count"])), [f"{r['theme']}: only 1 mention, a lead and not a finding" for r in rows if r["count"] == 1]


@job("grants")
def grant_fit(t, today, s):
    rows, problems = [], []
    for name, rules in group(t["grants"], "name").items():
        have = [r["have"] for r in rules]
        fit = "no" if "no" in have else "check" if "unknown" in have else "yes"
        last = rules[0]["last_date"]
        rows.append({"scheme": name, "fits": fit, "last_date": last, "missing": "; ".join(r["must_have"] for r in rules if r["have"] != "yes"), "source": rules[0]["source"]})
        if fit != "no" and last and 0 <= days(last, today) <= 14:
            problems.append(f"{name}: closes on {last}")
    return rows, problems


# Marketing and content

@job("ads", settings=("max_cost_per_result", "max_spend_per_day", "minimum_results"))
def ad_watch(t, today, s):
    most, cap, enough = Decimal(str(s["max_cost_per_result"])), Decimal(str(s["max_spend_per_day"])), int(s["minimum_results"])
    rows, problems = [], []
    for name, lines in sorted(group(t["ads"], "campaign").items()):
        spend, results = total(lines, "spend"), sum(r["results"] for r in lines)
        cost = money(spend / results) if results else None
        # Stop only when the evidence is enough: many results that cost too much, or money spent that should have bought several.
        stop = (cost is not None and results >= enough and cost > most) or (results < enough and spend > most * enough)
        rows.append({"campaign": name, "spend": spend, "results": results, "cost_per_result": cost, "return": (total(lines, "revenue") / spend).quantize(Decimal("0.01")) if spend else None, "advice": "pause" if stop else "keep" if results >= enough else "wait for more results"})
        if stop:
            problems.append(f"{name}: pause. {spend} spent for {results} results")
    for day, lines in group(t["ads"], "date").items():
        if total(lines, "spend") > cap:
            problems.append(f"{day}: spend {total(lines, 'spend')} is over your daily cap {cap}")
    for r in t["ads"]:
        if r["clicks"] > r["impressions"] or r["results"] > r["clicks"]:
            problems.append(f"{r['campaign']} {r['date']}: more clicks than views or more results than clicks. Check the export")
    return rows, problems


@job("ads", settings=("fatigue_drop_pct", "minimum_views"))
def ad_fatigue(t, today, s):
    rows, problems, enough = [], [], int(s["minimum_views"])
    for name, lines in sorted(group(t["ads"], "creative").items()):
        lines.sort(key=lambda r: r["date"])
        half = len(lines) // 2
        a, b = lines[:half], lines[half:]
        views = [sum(r["impressions"] for r in x) for x in (a, b)]
        if not half or min(views) < enough:
            rows.append({"creative": name, "advice": "not enough views"})
            continue
        before, after = (Decimal(sum(r["clicks"] for r in x)) * 100 / v for x, v in zip((a, b), views))
        drop = pct(before - after, before) if before else D0
        tired = drop >= Decimal(str(s["fatigue_drop_pct"]))
        rows.append({"creative": name, "click_rate_before": before.quantize(Decimal("0.01")), "click_rate_now": after.quantize(Decimal("0.01")), "drop_pct": drop, "advice": "refresh" if tired else "keep"})
        if tired:
            problems.append(f"{name}: click rate fell {drop}%")
    return rows, problems


@job("channels")
def channel_cost(t, today, s):
    rows, problems = [], []
    for name, lines in sorted(group(t["channels"], "channel").items()):
        spend, new = total(lines, "spend"), sum(r["new_customers"] for r in lines)
        margin = total(lines, "margin")
        cost = money(spend / new) if new else None
        each = money(margin / new) if new else None
        rows.append({"channel": name, "spend": spend, "new_customers": new, "cost_per_customer": cost, "margin_per_customer": each, "months": len({r["month"] for r in lines}), "earned_back": None if cost is None else each >= cost})
        if spend and not new:
            problems.append(f"{name}: spent {spend} and brought no customer")
        elif cost is not None and each < cost:
            problems.append(f"{name}: each customer costs {cost} and has returned {each} so far")
    return rows, problems


@job("experiments", settings=("sure_enough_pct",))
def experiment_result(t, today, s):
    """Two rates compared with a standard two-sided test. Small groups stay undecided."""
    rows, problems, want = [], [], Decimal(str(s["sure_enough_pct"]))
    for r in t["experiments"]:
        a, b = r["a_people"], r["b_people"]
        if min(a, b) <= 0 or r["a_wins"] > a or r["b_wins"] > b:
            problems.append(f"{r['id']}: counts are not possible")
            continue
        pa, pb, pool = r["a_wins"] / a, r["b_wins"] / b, (r["a_wins"] + r["b_wins"]) / (a + b)
        small = min(a * pool, b * pool, a * (1 - pool), b * (1 - pool)) < 5
        spread = math.sqrt(pool * (1 - pool) * (1 / a + 1 / b))
        sure = Decimal(str(100 * math.erf(abs(pb - pa) / spread / math.sqrt(2)))).quantize(Decimal("0.1")) if spread else D0
        verdict = "too few people" if small else ("B" if pb > pa else "A") if sure >= want else "no clear winner"
        rows.append({"experiment": r["id"], "a_pct": round(100 * pa, 2), "b_pct": round(100 * pb, 2), "sure_pct": sure, "verdict": verdict})
        if r["decision"] and verdict in ("too few people", "no clear winner"):
            problems.append(f"{r['id']}: a decision is recorded but the result does not support one")
    return rows, problems


@job("posts", settings=("minimum_reach",))
def post_rates(t, today, s):
    rows, problems = [], []
    for r in t["posts"]:
        if r["reach"] < int(s["minimum_reach"]):
            problems.append(f"{r['id']}: reach {r['reach']} is too small to judge")
            continue
        rows.append({"post": r["id"], "format": r["format"], "topic": r["topic"], "weekday": r["date"].strftime("%A"), "reach": r["reach"], "save_pct": pct(r["saves"], r["reach"]), "share_pct": pct(r["shares"], r["reach"]), "follow_pct": pct(r["follows"], r["reach"])})
    return sorted(rows, key=lambda r: -(r["save_pct"] + r["share_pct"] * 2 + r["follow_pct"] * 3)), problems


@job("posts", settings=("minimum_posts",))
def best_days(t, today, s):
    rows, problems = [], []
    for (platform, day), v in group([dict(r, day=r["date"].strftime("%A")) for r in t["posts"]], "platform", "day").items():
        reach = sorted(r["reach"] for r in v)
        rows.append({"platform": platform, "day": day, "posts": len(v), "middle_reach": reach[len(reach) // 2], "enough": len(v) >= int(s["minimum_posts"])})
    if not any(r["enough"] for r in rows):
        problems.append("no day has enough posts yet. Keep the current times")
    return sorted(rows, key=lambda r: (not r["enough"], -r["middle_reach"])), problems


@job("calendar")
def calendar_check(t, today, s):
    rows, problems = [], []
    for r in sorted(t["calendar"], key=lambda r: r["date"]):
        ready = r["claim_checked"] and r["rights_checked"]
        if r["status"] in ("scheduled", "approved") and not ready:
            problems.append(f"{r['id']}: {r['status']} but claims or rights are not checked")
        if r["date"] < today and r["status"] not in ("posted",):
            problems.append(f"{r['id']}: its date passed and it is still {r['status']}")
        if r["status"] == "posted" and not r["link"]:
            problems.append(f"{r['id']}: posted with no link as proof")
        if 0 <= days(r["date"], today) < 14:
            rows.append({"post": r["id"], "date": r["date"], "platform": r["platform"], "topic": r["topic"], "status": r["status"], "ready": ready})
    planned = {r["date"] for r in rows}
    empty = [today + timedelta(days=n) for n in range(14) if today + timedelta(days=n) not in planned]
    if len(empty) > 10:
        problems.append(f"{len(empty)} of the next 14 days have nothing planned")
    return rows, problems


@job("contacts")
def list_clean(t, today, s):
    rows, problems = [], []
    for key, same in group([dict(r, key=r["contact"].casefold().strip()) for r in t["contacts"]], "key", "channel").items():
        opted_out = any(r["opted_out"] for r in same)
        consent = all(r["consent"] and r["consent_date"] and r["consent_proof"] for r in same)
        rows.append({"contact": same[0]["id"], "channel": key[1], "may_send": consent and not opted_out, "reason": "opted out" if opted_out else "" if consent else "no recorded consent"})
        if len(same) > 1:
            problems.append(f"{', '.join(r['id'] for r in same)}: same contact on {key[1]}")
        if any(r["opted_out"] and r["last_sent"] and r["last_sent"] >= today - timedelta(days=1) for r in same):
            problems.append(f"{same[0]['id']}: was sent a message after opting out. Check now")
    return rows, problems


@job("keywords")
def keyword_gaps(t, today, s):
    rows, problems = [], []
    for word, same in group([dict(r, k=r["keyword"].casefold().strip()) for r in t["keywords"]], "k").items():
        pages = {r["page"] for r in same}
        if len(pages) > 1:
            problems.append(f"{word}: {len(pages)} pages compete for it")
        best = min((r["position"] for r in same if r["position"] is not None), default=None)
        rows.append({"keyword": word, "position": best, "searches": max((r["searches"] or 0) for r in same), "chance": best is not None and 4 <= best <= 20})
    return sorted(rows, key=lambda r: (not r["chance"], -r["searches"])), problems


@job("listings", settings=("minimum_photos",))
def listing_health(t, today, s):
    rows, problems = [], []
    for r in t["listings"]:
        bad = [text for test, text in ((not r["title_ok"], "title"), (r["photos"] < int(s["minimum_photos"]), "photos"), (r["price"] != r["book_price"], f"price {r['price']} but books say {r['book_price']}"), (not r["in_stock"], "out of stock"), (bool(r["problems"]), r["problems"])) if test]
        rows.append({"listing": r["id"], "place": r["place"], "ok": not bad, "fix": "; ".join(bad)})
        problems += [f"{r['id']} on {r['place']}: {'; '.join(bad)}"] if bad else []
    return rows, problems


@job("partners")
def partner_rank(t, today, s):
    rows = [{"partner": r["name"], "kind": r["kind"], "fit": r["fit"], "cost": r["cost"], "status": r["status"], "next": {"new": "check and write", "contacted": "follow up once" if r["last"] and days(today, r["last"]) >= 7 else "wait", "talking": "agree terms in writing", "agreed": "deliver and measure", "no": "leave"}[r["status"]]} for r in t["partners"]]
    return sorted(rows, key=lambda r: -r["fit"]), [f"{r['name']}: no contact recorded" for r in t["partners"] if not r["contact"]]


# Sales and customers

@job("leads")
def lead_rank(t, today, s):
    rows, problems = [], []
    for r in t["leads"]:
        if r["status"] in ("won", "lost"):
            continue
        score = 3 * (r["budget"] == "yes") + 3 * (r["decision"] == "yes") + (2 if r["when_days"] is not None and r["when_days"] <= 30 else 0) + bool(r["contact"]) - 3 * (r["budget"] == "no")
        quiet = days(today, r["last_touch"])
        ask = [q for q, known in (("budget", r["budget"] != "unknown"), ("who decides", r["decision"] != "unknown"), ("when", r["when_days"] is not None), ("contact", bool(r["contact"]))) if not known]
        rows.append({"lead": r["id"], "name": r["name"], "score": score, "quiet_days": quiet, "next_step": r["next_step"], "still_ask": ", ".join(ask)})
        if r["next_step"] is None:
            problems.append(f"{r['id']}: no next step")
        elif r["next_step"] < today:
            problems.append(f"{r['id']}: next step was due {r['next_step']}")
    for key, same in group([dict(r, c=(r["contact"] or "").casefold()) for r in t["leads"] if r["contact"]], "c").items():
        if len(same) > 1:
            problems.append(f"{', '.join(r['id'] for r in same)}: same contact")
    return sorted(rows, key=lambda r: (-r["score"], -r["quiet_days"])), problems


@job("leads")
def lost_reasons(t, today, s):
    closed = [r for r in t["leads"] if r["status"] in ("won", "lost")]
    won = sum(r["status"] == "won" for r in closed)
    lost = [dict(r, reason=r["reason"] or "not recorded") for r in closed if r["status"] == "lost"]
    rows = [{"reason": k, "count": len(v), "value": total(v, "value")} for k, v in group(lost, "reason").items()]
    problems = [f"{r['id']}: lost with no reason" for r in lost if r["reason"] == "not recorded"]
    rows.append({"reason": "won rate", "count": len(closed), "value": pct(won, len(closed))})
    return sorted(rows, key=lambda r: -r["count"]), problems


@job("orders", settings=("cod_limit",))
def order_check(t, today, s):
    rows, problems = [], []
    for r in t["orders"]:
        if r["status"] in ("delivered", "cancelled", "returned"):
            continue
        risk = [text for test, text in ((not r["address_ok"], "address"), (not r["phone_ok"], "phone"), ((r["past_returns"] or 0) >= 2, "past returns"), (r["mode"] == "cod" and r["total"] > Decimal(str(s["cod_limit"])), "cash order above your limit"), (r["mode"] == "prepaid" and r["paid"] < r["total"], f"unpaid {r['total'] - r['paid']}")) if test]
        rows.append({"order": r["id"], "customer": r["customer"], "status": r["status"], "ship": not risk, "check": ", ".join(risk)})
        problems += [f"{r['id']}: hold, {', '.join(risk)}"] if risk else []
        if r["paid"] > r["total"]:
            problems.append(f"{r['id']}: paid more than the total")
        if r["promised"] and r["promised"] < today:
            problems.append(f"{r['id']}: promised by {r['promised']} and still {r['status']}")
    return rows, problems


@job("orders")
def collections(t, today, s):
    rows = [{"order": r["id"], "customer": r["customer"], "left": r["total"] - r["paid"], "mode": r["mode"], "days": days(today, r["date"])} for r in t["orders"] if r["paid"] < r["total"] and r["status"] not in ("cancelled", "returned")]
    return sorted(rows, key=lambda r: -r["left"]), [f"{r['order']}: delivered but {r['left']} not collected" for r in rows if next(o for o in t["orders"] if o["id"] == r["order"])["status"] == "delivered"]


@job("tickets", settings=("acknowledge_hours", "resolve_days", "high_value"))
def ticket_queue(t, today, s):
    rows, problems = [], []
    for r in t["tickets"]:
        if r["closed"]:
            continue
        age = days(today, r["opened"])
        up = r["kind"] in ("safety", "legal") or r["angry"] or (r["value"] or D0) >= Decimal(str(s["high_value"]))
        rows.append({"ticket": r["id"], "kind": r["kind"], "age_days": age, "to_founder": up, "answer_by": r["opened"] + timedelta(days=int(s["resolve_days"]))})
        if r["kind"] == "safety":
            problems.append(f"{r['id']}: safety. Stop selling that batch until it is checked")
        if not r["acknowledged"] and age * 24 >= int(s["acknowledge_hours"]):
            problems.append(f"{r['id']}: not acknowledged after {age} days")
        if age > int(s["resolve_days"]):
            problems.append(f"{r['id']}: open {age} days, over your limit")
    return sorted(rows, key=lambda r: (not r["to_founder"], -r["age_days"])), problems


@job("tickets")
def faq_gaps(t, today, s):
    asked = [r for r in t["tickets"] if r["kind"] == "question"]
    rows = [{"question": k, "times": len(v), "answered": sum(bool(r["answer"]) for r in v), "different_answers": len({r["answer"].casefold().strip() for r in v if r["answer"]})} for k, v in group([dict(r, q=r["question"].casefold().strip(" ?")) for r in asked], "q").items()]
    return sorted(rows, key=lambda r: -r["times"]), [f"{r['question']}: {'answered in ' + str(r['different_answers']) + ' different ways' if r['different_answers'] > 1 else 'asked ' + str(r['times']) + ' times, no answer kept'}" for r in rows if r["different_answers"] > 1 or (r["times"] > 1 and not r["answered"])]


@job("orders", "tickets", optional=("reviews",), settings=("ask_after_days",))
def review_asks(t, today, s):
    """Ask everyone the same way. Skip only open problems and people who already wrote."""
    troubled = {r["customer"] for r in t["tickets"] if not r["closed"]}
    wrote = {r["customer"] for r in t.get("reviews") or [] if r["customer"]}
    rows = [{"order": r["id"], "customer": r["customer"]} for r in t["orders"] if r["status"] == "delivered" and r["customer"] not in troubled | wrote and days(today, r["promised"] or r["date"]) >= int(s["ask_after_days"])]
    return rows, [f"{c}: fix the open problem first" for c in sorted(troubled)]


@job("reviews")
def review_replies(t, today, s):
    rows = [{"review": r["id"], "stars": r["stars"], "days": days(today, r["date"]), "text": r["text"][:160]} for r in t["reviews"] if not r["replied"]]
    return sorted(rows, key=lambda r: (r["stars"], -r["days"])), [f"{r['review']}: {r['stars']} stars, waiting {r['days']} days" for r in rows if r["stars"] <= 2]


@job("customers", settings=("repeat_days",))
def customer_groups(t, today, s):
    rows, gap = [], int(s["repeat_days"])
    for r in t["customers"]:
        quiet = days(today, r["last"])
        kind = "new" if r["orders"] == 1 and quiet <= gap else "one time" if r["orders"] == 1 else "active" if quiet <= gap else "slipping" if quiet <= gap * 2 else "lost"
        value = money(r["spent"] * r["margin_pct"] / 100) if r["margin_pct"] is not None else None
        rows.append({"customer": r["id"], "group": kind, "orders": r["orders"], "spent": r["spent"], "earned": value, "quiet_days": quiet, "may_message": r["consent"] and not r["unhappy"]})
    problems = [f"{r['id']}: last order is before the first" for r in t["customers"] if r["last"] < r["first"]]
    return sorted(rows, key=lambda r: -r["spent"]), problems


# Operations

@job("suppliers", settings=("warn_days",))
def supplier_score(t, today, s):
    rows, problems = [], []
    for item, same in group(t["suppliers"], "item").items():
        cheapest, fastest = min(r["price"] for r in same), min(r["lead_days"] for r in same)
        for r in same:
            score = 40 * (100 - r["reject_pct"]) / 100 + 30 * r["on_time_pct"] / 100 + (20 * cheapest / r["price"] if r["price"] else 0) + (10 * fastest / r["lead_days"] if r["lead_days"] else 10)
            rows.append({"item": item, "supplier": r["name"], "score": Decimal(score).quantize(Decimal("0.1")), "price": r["price"], "lead_days": r["lead_days"]})
            if r["licence_end"] and days(r["licence_end"], today) <= int(s["warn_days"]):
                problems.append(f"{r['name']}: licence ends {r['licence_end']}")
            if not r["bank_verified"]:
                problems.append(f"{r['name']}: bank details not verified by a call to a known number")
        if len({r["name"] for r in same}) == 1 and same[0]["critical"]:
            problems.append(f"{item}: critical and only 1 supplier")
    return sorted(rows, key=lambda r: (r["item"], -r["score"])), problems


@job("quotes", settings=("quantity_needed", "needed_within_days"))
def quote_compare(t, today, s):
    rows, problems, need = [], [], Decimal(str(s["quantity_needed"]))
    for r in t["quotes"]:
        qty = max(need, r["min_qty"])
        scale = qty / r["qty"] if r["qty"] else D0
        landed = money(qty * r["unit_price"] + r["tax"] * scale + r["freight"])
        out = [text for test, text in ((not r["meets_spec"], "wrong specification"), (r["valid_until"] < today, "quote expired"), (r["lead_days"] > Decimal(str(s["needed_within_days"])), "too slow"), (not r["qty"], "no quantity")) if test]
        rows.append({"quote": r["id"], "supplier": r["supplier"], "buy_qty": qty, "landed_total": landed, "per_needed_unit": money(landed / need), "usable": not out, "why_not": ", ".join(out)})
    good = [r for r in rows if r["usable"]]
    if len(good) < 3:
        problems.append(f"{len(good)} usable quotes, 3 are better for a fair choice")
    return sorted(rows, key=lambda r: (not r["usable"], r["landed_total"])), problems


@job("purchase_orders", optional=("bills",))
def order_book(t, today, s):
    rows, problems = [], []
    for r in t["purchase_orders"]:
        got = r["received_qty"] or D0
        if money(r["qty"] * r["unit_price"]) != r["total"]:
            problems.append(f"{r['id']}: quantity times price is not {r['total']}")
        if not r["approved"] and got:
            problems.append(f"{r['id']}: goods came in without approval")
        if got > r["qty"]:
            problems.append(f"{r['id']}: received {got} of {r['qty']}")
        if got < r["qty"]:
            rows.append({"order": r["id"], "supplier": r["supplier"], "item": r["item"], "waiting_for": r["qty"] - got, "due": r["due"], "days": days(r["due"], today)})
            if r["due"] < today:
                problems.append(f"{r['id']}: {r['qty'] - got} late since {r['due']}")
    return sorted(rows, key=lambda r: r["due"]), problems


@job("supplier_bank_changes", optional=("bills",))
def bank_change_guard(t, today, s):
    rows = [{"supplier": r["supplier"], "from": r["old_last4"], "to": r["new_last4"], "pay_new_account": r["confirmed_by_known_phone"]} for r in t["supplier_bank_changes"]]
    return rows, [f"{r['supplier']}: do not pay account {r['to']}. Call the number you already had" for r in rows if not r["pay_new_account"]]


@job("suppliers")
def backup_needs(t, today, s):
    rows = [{"item": item, "suppliers": len({r["name"] for r in v}), "need_backup": any(r["critical"] for r in v) and len({r["name"] for r in v}) < 2} for item, v in group(t["suppliers"], "item").items()]
    return rows, [f"{r['item']}: find a second supplier" for r in rows if r["need_backup"]]


@job("stock")
def reorder(t, today, s):
    rows, problems = [], []
    for r in t["stock"]:
        free = r["on_hand"] - r["reserved"]
        if free < 0:
            problems.append(f"{r['product']}: {r['reserved']} promised but only {r['on_hand']} in hand")
        point = r["daily_use"] * r["lead_days"] + r["safety"]
        lack = point + r["daily_use"] * r["lead_days"] - free - r["on_order"]
        size = r["pack_size"] or Decimal(1)
        buy = (lack / size).to_integral_value(rounding=ROUND_CEILING) * size if free + r["on_order"] <= point and lack > 0 else D0
        cover = (free / r["daily_use"]).quantize(Decimal("0.1")) if r["daily_use"] else None
        rows.append({"product": r["product"], "free": free, "days_left": cover, "reorder_at": point, "buy": buy, "cost": money(buy * r["unit_cost"])})
        if cover is not None and cover < r["lead_days"] and free + r["on_order"] <= point:
            problems.append(f"{r['product']}: runs out in {cover} days, new stock takes {r['lead_days']}")
    return sorted(rows, key=lambda r: (r["days_left"] is None, r["days_left"] or 0)), problems


@job("plan", "recipes", "materials")
def make_plan(t, today, s):
    need, rows, problems = defaultdict(lambda: D0), [], []
    recipes = group(t["recipes"], "product")
    for r in t["plan"]:
        if r["product"] not in recipes:
            problems.append(f"{r['product']}: no recipe")
        for part in recipes.get(r["product"], []):
            if part["waste_pct"] >= 100:
                raise ValueError(f"{part['material']}: waste must be under 100%")
            need[part["material"]] += r["make_qty"] * part["per_unit"] * 100 / (100 - part["waste_pct"])
    have = {m["id"]: m for m in t["materials"]}
    last = max((r["by"] for r in t["plan"]), default=today)
    for name, qty in sorted(need.items()):
        m = have.get(name)
        usable = m["on_hand"] if m and not (m["expires"] and m["expires"] < last) else D0
        qty = qty.quantize(Decimal("0.001"), rounding=ROUND_CEILING)
        rows.append({"material": name, "need": qty, "usable": usable, "short": max(D0, qty - usable), "cost_to_buy": money(max(D0, qty - usable) * m["unit_cost"]) if m else None})
        if m is None:
            problems.append(f"{name}: not in the material list")
        elif m["on_hand"] and not usable:
            problems.append(f"{name}: expires {m['expires']}, before the plan ends")
        elif qty > usable:
            problems.append(f"{name}: short by {qty - usable} {m['unit']}")
    return rows, problems


@job("batches", settings=("warn_days",))
def expiry_watch(t, today, s):
    waiting = [r for r in t["batches"] if r["qty_left"] > 0]
    rows, problems = dated(waiting, "expires", today, s["warn_days"], "id", lambda r: {"product": r["product"], "left": r["qty_left"], "do": "block and separate" if days(r["expires"], today) < 0 else "sell first"})
    return rows, problems


@job("stock_counts", settings=("shrink_limit_pct",))
def shrinkage(t, today, s):
    rows = [{"product": r["product"], "gap": r["counted"] - r["book"], "gap_pct": pct(r["counted"] - r["book"], r["book"]), "value": money((r["counted"] - r["book"]) * r["unit_cost"])} for r in t["stock_counts"]]
    return sorted(rows, key=lambda r: r["value"]), [f"{r['product']}: {r['gap']} units ({r['gap_pct']}%). Count again, then find the cause" for r in rows if r["gap"] and (r["gap_pct"] is None or abs(r["gap_pct"]) > Decimal(str(s["shrink_limit_pct"])))]


@job("batches")
def batch_check(t, today, s):
    rows, problems = [], []
    for r in t["batches"]:
        bad = [text for test, text in ((r["qty_good"] > r["qty_made"], "more good units than made"), (r["qty_left"] > r["qty_good"], "more left than good"), (not r["qc_pass"], "quality check failed"), (not r["label_ok"], "label not checked"), (not r["released_by"], "nobody released it"), (r["expires"] and r["expires"] <= r["made"], "expires before it was made")) if test]
        rows.append({"batch": r["id"], "yield_pct": pct(r["qty_good"], r["qty_made"]), "may_sell": not bad, "why_not": "; ".join(bad)})
        problems += [f"batch {r['id']}: do not sell, {'; '.join(bad)}"] if bad else []
        if bad and r["qty_left"] < r["qty_good"]:
            problems.append(f"batch {r['id']}: {r['qty_good'] - r['qty_left']} units already left. Trace them")
    return rows, problems


@job("shipments", settings=("quiet_days",))
def late_shipments(t, today, s):
    rows = []
    for r in t["shipments"]:
        if r["delivered"]:
            continue
        late, quiet = days(today, r["promised"]), days(today, r["last_scan"] or r["shipped"])
        if late > 0 or quiet >= int(s["quiet_days"]):
            rows.append({"shipment": r["id"], "order": r["order"], "courier": r["courier"], "days_late": max(0, late), "no_scan_days": quiet, "do": "tell the customer and open a claim" if late > 3 else "ask the courier and tell the customer"})
    return sorted(rows, key=lambda r: -r["days_late"]), [f"{r['shipment']}: {r['days_late']} days late, no scan for {r['no_scan_days']}" for r in rows]


@job("shipments")
def courier_bills(t, today, s):
    rows, problems = [], []
    for r in t["shipments"]:
        if r["billed"] is None:
            continue
        extra = r["billed"] - r["charge"]
        heavier = r["weight"] is not None and r["billed_weight"] is not None and r["billed_weight"] > r["weight"]
        if extra > 0 or heavier:
            rows.append({"shipment": r["id"], "courier": r["courier"], "over_billed": extra, "weight": r["weight"], "billed_weight": r["billed_weight"]})
            problems.append(f"{r['id']}: billed {extra} more" + (f", weight {r['billed_weight']} against {r['weight']}" if heavier else ""))
    return rows, problems


@job("courier_rates", settings=("parcel_kg", "zone", "cash_on_delivery"))
def courier_compare(t, today, s):
    weight, rows = Decimal(str(s["parcel_kg"])), []
    problems = [f"{r['courier']}: weight slab is 0, fix the rate card" for r in t["courier_rates"] if r["slab_kg"] <= 0]
    for r in t["courier_rates"]:
        if r["zone"].casefold() != str(s["zone"]).casefold() or r["slab_kg"] <= 0:
            continue
        slabs = (weight / r["slab_kg"]).to_integral_value(rounding=ROUND_CEILING)
        rows.append({"courier": r["courier"], "cost": money(slabs * r["price"] + (r["cod_fee"] or D0 if s["cash_on_delivery"] else D0)), "days": r["days"], "late_pct": r["late_pct"]})
    return sorted(rows, key=lambda r: r["cost"]), problems + ([] if rows else [f"no rate for zone {s['zone']}"])


@job("returns", settings=("refund_days",))
def return_queue(t, today, s):
    rows, problems = [], []
    for r in t["returns"]:
        if r["refund"] is None:
            by = (r["received"] or r["date"]) + timedelta(days=int(s["refund_days"]))
            rows.append({"return": r["id"], "order": r["order"], "within_policy": r["within_policy"], "received": r["received"], "refund_by": by})
            if by < today:
                problems.append(f"{r['id']}: refund decision was due {by}")
            if not r["within_policy"]:
                problems.append(f"{r['id']}: outside your policy. Check legal rights for faulty goods before refusing")
        if r["claim_last_date"] and 0 <= days(r["claim_last_date"], today) <= 3:
            problems.append(f"{r['id']}: courier claim closes {r['claim_last_date']}")
    return sorted(rows, key=lambda r: r["refund_by"]), problems


@job("projects", "milestones")
def project_health(t, today, s):
    rows, problems, steps = [], [], group(t["milestones"], "project")
    for r in t["projects"]:
        mine = steps.get(r["id"], [])
        accepted = total([m for m in mine if m["accepted"]], "value")
        if total(mine, "value") != r["price"]:
            problems.append(f"{r['id']}: milestones add to {total(mine, 'value')}, price is {r['price']}")
        if accepted > r["billed"]:
            problems.append(f"{r['id']}: {accepted - r['billed']} accepted but not billed")
        problems += [f"{r['id']}: {m['milestone']} was due {m['due']}" for m in mine if not m["done"] and m["due"] < today]
        problems += [f"{r['id']}: {m['milestone']} is done but the client has not accepted it" for m in mine if m["done"] and not m["accepted"]]
        rows.append({"project": r["id"], "client": r["client"], "accepted": accepted, "billed": r["billed"], "margin": r["price"] - r["cost"], "margin_pct": pct(r["price"] - r["cost"], r["price"])})
    return rows, problems


@job("bookings", settings=("gap_minutes",))
def booking_clash(t, today, s):
    rows, problems, gap = [], [], timedelta(minutes=int(s["gap_minutes"]))
    for resource, v in group([r for r in t["bookings"] if r["status"] in ("held", "confirmed")], "resource").items():
        busy = None
        for r in sorted(v, key=lambda r: r["start"]):
            if r["end"] <= r["start"]:
                problems.append(f"{r['id']}: ends before it starts")
            if busy and r["start"] < busy["end"] + gap:
                problems.append(f"{resource}: {busy['id']} and {r['id']} clash or leave too little gap")
            if busy is None or r["end"] > busy["end"]:
                busy = r
            rows.append({"booking": r["id"], "resource": resource, "start": r["start"], "end": r["end"], "status": r["status"]})
    return rows, problems


@job("procedures", settings=("review_days",))
def procedure_review(t, today, s):
    rows = [{"procedure": r["name"], "owner": r["owner"], "age_days": days(today, r["last_updated"]), "problems": r["problems"] or 0} for r in t["procedures"]]
    return sorted(rows, key=lambda r: (-r["problems"], -r["age_days"])), [f"{r['procedure']}: {'had ' + str(r['problems']) + ' problems' if r['problems'] else 'not reviewed for ' + str(r['age_days']) + ' days'}" for r in rows if r["problems"] or r["age_days"] > int(s["review_days"])]


@job("timelog", settings=("hour_value",))
def time_split(t, today, s):
    hours = total(t["timelog"], "hours")
    rows = [{"kind": k, "hours": total(v, "hours"), "share_pct": pct(total(v, "hours"), hours)} for k, v in group(t["timelog"], "kind").items()]
    hand = [r for r in t["timelog"] if r["could_hand_over"]]
    rows += [{"kind": f"could hand over: {k}", "hours": total(v, "hours"), "worth": money(total(v, "hours") * Decimal(str(s["hour_value"])))} for k, v in group(hand, "activity").items()]
    over = [f"{d} {p}: {total(v, 'hours')} hours in 1 day" for (d, p), v in group(t["timelog"], "date", "person").items() if total(v, "hours") > 24]
    return sorted(rows, key=lambda r: -r["hours"]), over


# Digital, people, office

@job("site_checks", settings=("slow_seconds",))
def site_health(t, today, s):
    rows, problems = [], []
    for page, v in group(t["site_checks"], "page").items():
        last = max(v, key=lambda r: r["at"])
        bad = [text for test, text in ((not 200 <= last["status"] < 400, f"error {last['status']}"), (last["seconds"] > Decimal(str(s["slow_seconds"])), f"slow, {last['seconds']} s"), (last["checkout_ok"] is False, "checkout fails"), (bool(last["broken_links"]), f"{last['broken_links']} broken links")) if test]
        rows.append({"page": page, "checked": last["at"], "ok": not bad, "fix": "; ".join(bad)})
        problems += [f"{page}: {'; '.join(bad)}"] if bad else []
    return rows, problems


@job("domains", settings=("warn_days",))
def domain_dates(t, today, s):
    rows, problems = dated(t["domains"], "ends", today, s["warn_days"], "name", lambda r: {"kind": r["kind"], "auto_renew": r["auto_renew"]})
    return rows, problems + [f"{r['name']}: not in the founder's own account" for r in t["domains"] if not r["owner_is_founder"]]


@job("tools", settings=("unused_days",))
def tool_review(t, today, s):
    rows, problems = [], []
    for r in t["tools"]:
        idle = days(today, r["last_used"])
        rows.append({"tool": r["name"], "purpose": r["purpose"], "monthly_cost": r["monthly_cost"], "idle_days": idle})
        if idle > int(s["unused_days"]) and r["monthly_cost"]:
            problems.append(f"{r['name']}: unused for {idle} days, costs {r['monthly_cost'] * 12} a year")
        if not r["two_factor"]:
            problems.append(f"{r['name']}: second sign-in step is off")
    for purpose, v in group([dict(r, p=r["purpose"].casefold()) for r in t["tools"]], "p").items():
        if len(v) > 1:
            problems.append(f"{purpose}: {len(v)} tools do this ({', '.join(r['name'] for r in v)})")
    return sorted(rows, key=lambda r: -r["monthly_cost"]), problems


@job("backups", settings=("backup_days", "restore_test_days"))
def backup_health(t, today, s):
    rows, problems = [], []
    for r in t["backups"]:
        age = days(today, r["last_backup"])
        tested = days(today, r["last_restore_test"]) if r["last_restore_test"] else None
        rows.append({"system": r["system"], "backup_age": age, "restore_tested_days_ago": tested, "off_site": r["off_site"]})
        if age > int(s["backup_days"]):
            problems.append(f"{r['system']}: last backup {age} days ago")
        if tested is None or tested > int(s["restore_test_days"]):
            problems.append(f"{r['system']}: restore {'never tested' if tested is None else 'last tested ' + str(tested) + ' days ago'}")
        if not r["off_site"]:
            problems.append(f"{r['system']}: no copy kept somewhere else")
    return rows, problems


@job("records")
def duplicates(t, today, s):
    clean = lambda r: (r["kind"], re.sub(r"\W+", "", (r["contact"] or r["name"]).casefold()))
    rows = [{"keep": max(v, key=lambda r: r["updated"])["id"], "review": ", ".join(sorted(r["id"] for r in v)), "why": "same contact" if v[0]["contact"] else "same name"} for v in group([dict(r, key=clean(r)) for r in t["records"]], "key").values() if len(v) > 1]
    return rows, [f"{r['review']}: {r['why']}. Compare before joining, nothing is deleted" for r in rows]


@job("access", settings=("review_days",))
def access_review(t, today, s):
    rows, problems = [], []
    for r in t["access"]:
        if not r["active"]:
            continue
        age = days(today, r["last_review"]) if r["last_review"] else None
        rows.append({"person": r["person"], "tool": r["tool"], "level": r["level"], "remove": not r["still_needed"], "reviewed_days_ago": age})
        if not r["still_needed"]:
            problems.append(f"{r['person']}: still has {r['level']} access to {r['tool']}")
        elif age is None or age > int(s["review_days"]):
            problems.append(f"{r['person']} on {r['tool']}: access not reviewed in time")
    for tool, v in group(t["access"], "tool").items():
        if not any(r["active"] and r["level"] == "owner" for r in v):
            problems.append(f"{tool}: no owner recorded")
    return rows, problems


@job("messages", settings=("trusted_domains",))
def scam_check(t, today, s):
    rows, trusted = [], [d.casefold() for d in s["trusted_domains"]]
    for r in t["messages"]:
        host = re.sub(r"^https?://([^/:]+).*$", r"\1", r["link"] or "").casefold()
        odd = bool(host) and not any(host == d or host.endswith("." + d) for d in trusted)
        near = odd and any(d.split(".")[0] in host for d in trusted)
        hurry = bool(re.search(r"\b(urgent|immediately|blocked|suspend|kyc|last chance|within \d+ hours?)\b", r["text"], re.I))
        score = 3 * r["asks_for_code"] + 2 * r["asks_for_money"] + 2 * near + odd + hurry + r["new_sender"]
        rows.append({"message": r["id"], "from": r["from_whom"], "risk": "high" if score >= 4 else "medium" if score >= 2 else "low", "why": ", ".join(text for test, text in ((r["asks_for_code"], "asks for a code"), (r["asks_for_money"], "asks for money"), (near, "copies a trusted address"), (odd and not near, "unknown link"), (hurry, "creates hurry"), (r["new_sender"], "new sender")) if test)})
    return sorted(rows, key=lambda r: ("high", "medium", "low").index(r["risk"])), [f"{r['message']}: do not click, pay or reply ({r['why']})" for r in rows if r["risk"] == "high"]


@job("staff", "attendance", optional=("pay_items",), settings=("pay_month", "paid_days_in_month", "overtime_rate_times", "normal_hours_per_day", "wage_check_days"))
def payroll(t, today, s):
    """Pay from attendance. Statutory lines come in as pay_items with their basis; code adds none by itself."""
    rows, problems, month = [], [], s["pay_month"]
    base, times, hours = (Decimal(str(s[k])) for k in ("paid_days_in_month", "overtime_rate_times", "normal_hours_per_day"))
    seen = group([r for r in t["attendance"] if r["date"].isoformat()[:7] == month], "staff")
    items = group([r for r in t.get("pay_items") or [] if r["month"] == month], "staff")
    for r in t["staff"]:
        if r["joined"].isoformat()[:7] > month or (r["left"] and r["left"].isoformat()[:7] < month):
            continue
        marks = seen.get(r["id"], [])
        if len({m["date"] for m in marks}) != len(marks):
            problems.append(f"{r['name']}: 2 marks on 1 day")
        if not marks:
            problems.append(f"{r['name']}: no attendance for {month}")
            continue
        count = lambda *k: sum(m["status"] in k for m in marks)
        off = count("absent") + Decimal(count("half")) / 2
        wage = r["monthly_wage"] if r["wage_basis"] == "month" else r["daily_wage"]
        if wage is None:
            problems.append(f"{r['name']}: wage missing")
            continue
        day = wage / base if r["wage_basis"] == "month" else wage
        if r["wage_basis"] == "month":
            full = r["joined"].isoformat()[:7] < month and not (r["left"] and r["left"].isoformat()[:7] == month)
            # With 26 paid days the weekly offs are not paid days, so a part month leaves them out.
            paid = len(marks) - (count("off") if base < 28 else 0) - off
            basic = wage - day * off if full else day * paid
            floor = r["min_wage"]
        else:
            basic = day * (count("present", "leave", "holiday") + Decimal(count("half")) / 2)
            floor = r["min_wage"]
        overtime = sum((m["overtime_hours"] or D0 for m in marks), D0) * day / hours * times
        add = total([i for i in items.get(r["id"], []) if i["kind"] == "add"], "amount")
        cut = total([i for i in items.get(r["id"], []) if i["kind"] == "deduct"], "amount")
        basic, overtime = money(max(D0, basic)), money(overtime)
        rows.append({"staff": r["id"], "name": r["name"], "days_off_without_pay": off, "basic": basic, "overtime": overtime, "add": add, "gross": basic + overtime + add, "deduct": cut, "net": basic + overtime + add - cut})
        if wage < floor:
            problems.append(f"{r['name']}: wage {wage} is below the minimum {floor}")
        if days(today, r["min_wage_checked"]) > int(s["wage_check_days"]):
            problems.append(f"{r['name']}: minimum wage last checked {r['min_wage_checked']}")
        if rows[-1]["net"] < 0:
            problems.append(f"{r['name']}: deductions are more than pay")
        if not r["bank_ok"] or not r["letter"]:
            problems.append(f"{r['name']}: {'bank details' if not r['bank_ok'] else 'appointment letter'} missing")
        if not items.get(r["id"]):
            problems.append(f"{r['name']}: no statutory lines given. Confirm provident fund, state insurance and tax")
    return rows, problems


@job("staff", "attendance", settings=("pay_month",))
def attendance_sum(t, today, s):
    rows, problems = [], []
    for r in t["staff"]:
        marks = [m for m in t["attendance"] if m["staff"] == r["id"] and m["date"].isoformat()[:7] == s["pay_month"]]
        rows.append({"staff": r["name"], **{k: sum(m["status"] == k for m in marks) for k in ("present", "half", "leave", "absent", "holiday", "off")}, "overtime": sum((m["overtime_hours"] or D0 for m in marks), D0)})
        after = [m for m in marks if (r["left"] and m["date"] > r["left"]) or m["date"] < r["joined"]]
        if after:
            problems.append(f"{r['name']}: marked on a day outside employment")
    return rows, problems


@job("freelancers")
def freelancer_due(t, today, s):
    rows, problems = [], []
    for r in t["freelancers"]:
        left = r["fee"] - (r["paid"] or D0)
        rows.append({"job": r["id"], "name": r["name"], "due": r["due"], "accepted": r["accepted"], "left_to_pay": left, "pay_now": r["accepted"] and r["agreement"] and left > 0})
        problems += [f"{r['id']}: {text}" for test, text in ((not r["agreement"], "no signed agreement"), (not r["delivered"] and r["due"] < today, f"work was due {r['due']}"), ((r["paid"] or D0) > r["fee"], "paid more than the fee"), ((r["paid"] or D0) > 0 and not r["accepted"], "paid before the work was accepted")) if test]
    return rows, problems


@job("staff", "checkins", settings=("checkin_days",))
def checkin_due(t, today, s):
    last = {k: max(r["date"] for r in v) for k, v in group(t["checkins"], "staff").items()}
    rows = [{"staff": r["name"], "last": last.get(r["id"]), "days": days(today, last.get(r["id"], r["joined"]))} for r in t["staff"] if not r["left"]]
    return rows, [f"{r['staff']}: no check-in for {r['days']} days" for r in rows if r["days"] > int(s["checkin_days"])]


@job("decisions")
def approval_queue(t, today, s):
    rows = [{"id": r["id"], "desk": r["desk"], "decide": r["decision"], "amount": r["amount"], "by": r["last_date"], "waiting_days": days(today, r["asked"])} for r in t["decisions"] if r["status"] == "pending"]
    return sorted(rows, key=lambda r: (r["by"] is None, r["by"] or today, -r["waiting_days"])), [f"{r['id']}: needed by {r['by']}" for r in rows if r["by"] and days(r["by"], today) <= 1]


@job("promises")
def promise_check(t, today, s):
    rows, problems = dated([r for r in t["promises"] if not r["done"]], "due", today, 1, "what", lambda r: {"to_or_from": r["who"]})
    return rows, problems


@job("meetings", optional=("promises",))
def meeting_check(t, today, s):
    rows, problems, last = [], [], None
    for r in sorted((m for m in t["meetings"] if m["start"].date() >= today), key=lambda m: m["start"]):
        owed = [p["what"] for p in t.get("promises") or [] if p["who"] == r["who"] and not p["done"]]
        rows.append({"meeting": r["id"], "start": r["start"], "who": r["who"], "purpose": r["purpose"], "open_promises": "; ".join(owed)})
        if last and r["start"] < last["end"]:
            problems.append(f"{last['id']} and {r['id']} overlap")
        if days(r["start"].date(), today) <= 1 and not r["brief_ready"]:
            problems.append(f"{r['id']}: no brief yet")
        last = r if last is None or r["end"] > last["end"] else last
    return rows, problems


@job("contracts", settings=("warn_days",))
def contract_dates(t, today, s):
    rows, problems = [], []
    for r in t["contracts"]:
        if not r["signed"]:
            problems.append(f"{r['id']}: not signed")
        if r["end"]:
            act = r["end"] - timedelta(days=r["notice_days"] or 0)
            rows.append({"contract": r["id"], "party": r["party"], "ends": r["end"], "act_by": act, "renews_itself": r["auto_renews"]})
            if 0 <= days(act, today) <= int(s["warn_days"]) or (days(act, today) < 0 <= days(r["end"], today)):
                problems.append(f"{r['id']} with {r['party']}: {'notice date ' + str(act) + ' has passed' if act < today else 'decide by ' + str(act)}")
            elif r["end"] < today and not r["auto_renews"]:
                problems.append(f"{r['id']} with {r['party']}: ended {r['end']}. Stop or renew in writing")
    return sorted(rows, key=lambda r: r["act_by"]), problems


@job("risks")
def risk_rank(t, today, s):
    problems = [f"{r['id']}: chance and impact must be 1 to 5" for r in t["risks"] if not (1 <= r["chance"] <= 5 and 1 <= r["impact"] <= 5)]
    rows = [{"risk": r["risk"], "score": r["chance"] * r["impact"], "early_sign": r["early_sign"], "action": r["action"], "owner": r["owner"], "review": r["review"]} for r in t["risks"]]
    return sorted(rows, key=lambda r: -r["score"]), problems + [f"{r['risk']}: review was due {r['review']}" for r in rows if r["review"] < today]


@job("trademarks", settings=("warn_days",))
def mark_dates(t, today, s):
    rows, problems = dated(t["trademarks"], "next_date", today, s["warn_days"], "mark", lambda r: {"class": r["class"], "status": r["status"]})
    return rows, problems + [f"{r['mark']}: not filed" for r in t["trademarks"] if not r["filed"]]


# Governance

@job("model_costs")
def cost_watch(t, today, s):
    rows, problems = [], []
    for desk, v in group(t["model_costs"], "desk").items():
        spent, budget = total(v, "cost"), total(v, "budget")
        rows.append({"desk": desk, "cost": spent, "budget": budget, "used_pct": pct(spent, budget), "tokens": sum(r["tokens_in"] + r["tokens_out"] for r in v)})
        if spent > budget:
            problems.append(f"{desk}: {spent} spent against {budget}")
    return sorted(rows, key=lambda r: -r["cost"]), problems


@job("model_tests")
def cheapest_model(t, today, s):
    rows, problems = [], []
    for desk, v in group(t["model_tests"], "desk").items():
        full = [r for r in v if r["total"] and r["passed"] == r["total"]]
        best = min(full, key=lambda r: r["cost_per_job"], default=None)
        rows.append({"desk": desk, "use": best["model"] if best else "none passed", "cost_per_job": best["cost_per_job"] if best else None})
        if best is None:
            problems.append(f"{desk}: no model passes every test. Keep a person in charge")
    return rows, problems


@job("desk_rules", settings=("unused_days",))
def rule_review(t, today, s):
    rows = [{"rule": r["rule"], "desk": r["desk"], "right": r["times_right"], "wrong": r["times_wrong"], "advice": "retire" if r["times_wrong"] > r["times_right"] else "review" if days(today, r["last_helped"] or r["added"]) > int(s["unused_days"]) else "keep"} for r in t["desk_rules"]]
    return rows, [f"{r['rule']}: {r['advice']}" for r in rows if r["advice"] != "keep"]


@job("errors")
def error_review(t, today, s):
    rows = [{"what": k, "count": len(v), "desks": ", ".join(sorted({r["desk"] for r in v})), "open": sum(not r["fixed"] for r in v), "cause_known": all(r["cause"] for r in v)} for k, v in group([dict(r, w=r["what"].casefold()) for r in t["errors"]], "w").items()]
    return sorted(rows, key=lambda r: (-r["open"], -r["count"])), [f"{r['what']}: {'cause not found' if not r['cause_known'] else 'came back ' + str(r['count']) + ' times'}" for r in rows if r["open"] and (not r["cause_known"] or r["count"] > 1)]


@job("incidents")
def odd_actions(t, today, s):
    bad = [r for r in t["incidents"] if not r["allowed"]]
    rows = [{"agent": k, "blocked": len(v), "latest": max(r["date"] for r in v), "actions": ", ".join(sorted({r["action"] for r in v}))} for k, v in group(bad, "agent").items()]
    return sorted(rows, key=lambda r: -r["blocked"]), [f"{r['agent']}: tried {r['actions']}" for r in rows]


def run(name, tables, today, settings):
    """Check the settings, then do the job. A missing number is named, never assumed."""
    spec = JOBS[name]
    lacking = [k for k in spec["settings"] if settings.get(k) in (None, "")]
    if lacking:
        raise Missing("the founder must give: " + ", ".join(lacking) + ". Put them in founder/settings.yaml")
    rows, problems = spec["run"](tables, today, settings)
    empty = [f"the {n} table is empty, so nothing in it was checked" for n in spec["tables"] if not tables[n]]
    return rows, empty + problems
