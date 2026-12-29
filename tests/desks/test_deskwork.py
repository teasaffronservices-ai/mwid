"""Desk arithmetic against answers worked out by hand, and against hostile data."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import desk  # noqa: E402
import deskwork  # noqa: E402
import tables  # noqa: E402

TODAY = date(2026, 12, 29)
SCHEMA = tables.schema()


def rows(name, *lines):
    """Build typed rows the same way a real CSV is read."""
    heads = [c["name"] for c in SCHEMA[name]]
    typed, problems = tables.check_rows([dict(zip(heads, line.split(","))) for line in lines], SCHEMA[name], name)
    assert not problems, problems
    return typed


def run(job, settings=None, **data):
    return deskwork.run(job, data, TODAY, settings or {})


def has(problems, text):
    return any(text in p for p in problems)


class Money(unittest.TestCase):
    def test_bank_lines_match_once_and_ties_stay_open(self):
        bank = rows("bank", "B1,Main,2026-12-01,x,500,500,U1", "B2,Main,2026-12-02,x,300,800,", "B3,Main,2026-12-03,x,300,1100,", "B4,Main,2026-12-04,x,-90,1000,")
        receipts = rows("receipts", "R1,2026-12-05,I1,500,upi,U1", "R2,2026-12-02,I2,300,upi,", "R3,2026-12-02,I3,300,bank,")
        found, problems = run("reconcile", {"match_days": 3}, bank=bank, receipts=receipts)
        self.assertEqual([(r["bank"], r["record"]) for r in found], [("B1", "R1")])
        self.assertTrue(has(problems, "bank B2: 2 records fit"))
        late = rows("receipts", "R9,2026-12-09,I9,-90,bank,")
        self.assertEqual(run("reconcile", {"match_days": 3}, bank=bank[3:], receipts=late)[0], [])
        self.assertTrue(has(problems, "line B4: balance does not follow"))

    def test_invoice_lines_tax_and_number_gap(self):
        invoices = rows("invoices", "A-1,2026-12-01,X,,Bihar,200,18,18,0,236,2026-12-10,,", "A-3,2026-12-01,X,,Bihar,100,9,9,5,123,2026-12-10,,")
        lines = rows("invoice_lines", "A-1,P,2,100,0,200", "A-3,P,1,90,0,90")
        _, problems = run("invoice_check", invoices=invoices, invoice_lines=lines, products=rows("products", "P,Lamp,100,18,,,yes,"))
        self.assertTrue(has(problems, "numbers missing in series A-: 2"))
        self.assertTrue(has(problems, "A-3: has both IGST and CGST"))
        self.assertTrue(has(problems, "A-3: lines add to 90.00, not 100.00"))
        self.assertFalse(has(problems, "A-1"))

    def test_bill_against_order_and_receipt(self):
        orders = rows("purchase_orders", "PO1,2026-12-01,S1,Box,100,10,1000,2026-12-05,60,yes")
        bills = rows("bills", "L1,Sup,77,2026-12-06,2026-12-20,,1000,0,0,0,1000,PO1,yes,,no,no", "L2,Sup,77,2026-12-06,2026-12-20,,600,0,0,0,600,PO1,yes,,no,no")
        found, problems = run("bill_check", bills=bills, purchase_orders=orders)
        self.assertTrue(has(problems, "bill 77 from Sup is entered 2 times"))
        self.assertEqual([r["ok_to_schedule"] for r in found], [False, True])

    def test_cash_forecast_finds_the_week_that_fails(self):
        plan = rows("cash_plan", "2026-12-28,rent,0,30000,yes", "2027-01-04,big client,50000,0,no", "2027-01-11,salary,0,40000,yes")
        found, problems = run("cash_forecast", {"opening_cash": 50000, "minimum_cash": 10000}, cash_plan=plan)
        self.assertEqual(len(found), 13)
        self.assertEqual([found[i]["closing"] for i in range(3)], [20000, 70000, 30000])
        self.assertEqual(found[1]["closing_if_unsure_money_fails"], 20000)
        self.assertTrue(has(problems, "week of 2027-01-18: nothing planned"))

    def test_late_customers_part_payment_and_credit_note(self):
        invoices = rows("invoices", "I1,2026-11-01,A,,Goa,1000,0,0,0,1000,2026-11-19,,", "I2,2026-12-01,B,,Goa,500,0,0,0,500,2026-12-30,,")
        found, problems = run("receivables", invoices=invoices, receipts=rows("receipts", "R1,2026-11-20,I1,300,upi,"),
                              credit_notes=rows("credit_notes", "C1,2026-11-20,I1,damaged,200,0,200"))
        self.assertEqual((found[0]["left"], found[0]["days_late"], found[0]["next"]), (500, 40, "call and new date"))
        self.assertEqual((found[1]["next"], problems), ("not due", ["invoice I1: A owes 500.00, 40 days late: call and new date"]))

    def test_small_supplier_limit_comes_before_a_later_due_date(self):
        bills = rows("bills", "L1,Small,1,2026-12-01,2027-03-01,,700,0,0,0,700,,yes,,yes,no", "L2,Big,2,2026-12-01,2027-01-20,,500,0,0,0,500,,yes,,no,no")
        found, problems = run("payables", {"cash_available": 1000, "small_supplier_days": 45}, bills=bills)
        self.assertEqual([(r["bill"], r["pay_by"], r["covered_by_cash"]) for r in found], [("L1", date(2027, 1, 15), True), ("L2", date(2027, 1, 20), False)])
        self.assertTrue(has(problems, "L2"))

    def test_settlement_and_offer(self):
        found, problems = run("settlement_check", settlements=rows("settlements", "S1,2026-12-01,10000,1000,200,36,0,8764,U9", "S2,2026-12-02,1000,0,20,3.60,0,980,U8"),
                              bank=rows("bank", "B1,M,2026-12-02,x,8764,,U9"))
        self.assertEqual((found[0]["fee_pct"], len([p for p in problems if "S1" in p])), (Decimal("2.0"), 0))
        self.assertTrue(has(problems, "S2: should be 976.40"))
        held = rows("settlements", "S3,2026-12-01,1000,0,20,3.60,10,966.40,")
        self.assertEqual(run("settlement_check", settlements=held)[1], [])
        products, costs = rows("products", "P,Lamp,500,18,,,yes,"), rows("costs", "P,parts,200,bill,2026-12-01")
        found, problems = run("offer_guard", {"discount_pct": 20, "minimum_margin_pct": 25, "cost_per_order": 90}, products=products, costs=costs)
        self.assertEqual((found[0]["offer_price"], found[0]["left_per_order"], found[0]["left_pct"], found[0]["ok"]), (400, 110, Decimal("27.5"), True))
        self.assertEqual(found[0]["lowest_safe_price"], Decimal("386.67"))
        found, _ = run("offer_guard", {"discount_pct": 30, "minimum_margin_pct": 25, "cost_per_order": 90}, products=products, costs=costs)
        self.assertFalse(found[0]["ok"])

    def test_profit_balance_and_runway(self):
        actuals = rows("actuals", *(f"2026-{m},{l}" for m in ("09", "10", "11") for l in ("sales,100,income", "stock,60,direct_cost", "rent,70,overhead")))
        found, problems = run("profit_and_loss", {"report_month": "2026-11"}, actuals=actuals, balances=rows("balances", "2026-11-30,bank,asset,100", "2026-11-30,loan,liability,70", "2026-11-30,own,equity,20"))
        self.assertEqual([r["amount"] for r in found], [100, 60, 40, 70, -30])
        self.assertTrue(has(problems, "assets 100.00 do not equal"))
        found, problems = run("runway", {"cash_now": 90, "runway_months_wanted": 6}, actuals=actuals)
        self.assertEqual(found[0], {"monthly_loss": 30, "months_left": Decimal("3.0"), "money_needed": 90})


class Tax(unittest.TestCase):
    def test_place_of_supply_decides_the_tax(self):
        invoices = rows("invoices", "I1,2026-11-01,A,,Kerala,100,9,9,0,118,2026-11-19,8471,", "I2,2026-11-02,B,27AAPFU0939F1ZV,Goa,100,0,0,18,118,2026-11-19,,", "I3,2026-11-02,B,,Goa,100,9,9,0,118,2026-11-19,8471,")
        found, problems = run("gst_sales", {"report_month": "2026-11", "home_state": "Kerala"}, invoices=invoices)
        self.assertTrue(has(problems, "I2: HSN") and has(problems, "I3: supply to Goa but CGST"))
        self.assertFalse(has(problems, "I1"))
        self.assertEqual(sum(r["net"] for r in found), 300)

    def test_credit_order_and_unmatched_credit(self):
        g = "27AAPFU0939F1ZV"
        invoices = rows("invoices", "I1,2026-11-01,A,,Kerala,1000,90,90,0,1180,2026-11-19,1,", "I2,2026-11-02,B,,Goa,500,0,0,90,590,2026-11-19,1,")
        bills = rows("bills", f"L1,V,1,2026-11-03,2026-12-01,{g},600,0,0,108,708,,yes,,no,no", f"L2,V,2,2026-11-03,2026-12-01,{g},200,18,18,0,236,,yes,,no,no")
        found, problems = run("gst_payable", {"report_month": "2026-11", "credit_cgst": 10, "credit_sgst": 0, "credit_igst": 0}, invoices=invoices, bills=bills, gst_2b=rows("gst_2b", f"{g},1,2026-11-03,600,0,0,108"))
        by = {r["tax"]: r for r in found}
        # IGST credit 108 clears IGST 90, then 18 of CGST. CGST credit 10 clears 10 more. SGST stays whole.
        self.assertEqual((by["igst"]["pay_in_cash"], by["cgst"]["pay_in_cash"], by["sgst"]["pay_in_cash"]), (0, 62, 90))
        self.assertTrue(has(problems, "credit of 36.00 is left out"))

    def test_tds_only_past_the_limit_given(self):
        paid = rows("tds_payments", "T1,2026-12-01,A,yes,S,20000,0,30000,100000,1,0,,2026-12-20", "T2,2026-12-01,B,no,S,20000,90000,30000,100000,1,0,,2026-10-01")
        found, problems = run("tds_due", {"rule_max_age_days": 30}, tds_payments=paid)
        self.assertEqual([r["should_deduct"] for r in found], [0, 200])
        self.assertTrue(has(problems, "T2: PAN") and has(problems, "T2: rate last checked"))

    def test_advance_tax(self):
        found, _ = run("advance_tax", {"rule_max_age_days": 30}, tax_estimate=rows("tax_estimate", "2027-03-15,1000000,600000,20,5000,40000,75,2026-12-20"))
        self.assertEqual((found[0]["tax_for_year"], found[0]["pay"]), (75000, 16250))

    def test_gst_number_check_digit(self):
        self.assertTrue(tables.gstin_ok("27AAPFU0939F1ZV"))
        for bad in ("27AAPFU0939F1ZW", "27AAPFU0993F1ZV", "27AAPFU0939F1Z", ""):
            self.assertFalse(tables.gstin_ok(bad))


class Selling(unittest.TestCase):
    def test_ads_pause_only_on_enough_evidence(self):
        ads = rows("ads", "2026-12-01,A,x,3000,9000,90,12,4000,", "2026-12-01,B,y,300,900,9,1,0,", "2026-12-01,C,z,2500,9000,50,2,0,", "2026-12-01,D,w,1000,9000,50,20,9000,")
        found, problems = run("ad_watch", {"max_cost_per_result": 200, "max_spend_per_day": 5000, "minimum_results": 10}, ads=ads)
        self.assertEqual([r["advice"] for r in found], ["pause", "wait for more results", "pause", "keep"])
        self.assertTrue(has(problems, "over your daily cap"))
        self.assertEqual([p[0] for p in problems if "pause" in p], ["A", "C"])

    def test_experiment(self):
        tests = rows("experiments", "E1,2026-12-01,,g,m,1000,100,1000,140,B", "E2,2026-12-01,,g,m,20,2,20,4,B", "E3,2026-12-01,,g,m,1000,100,1000,105,B", "E4,2026-12-01,,g,m,10,12,10,1,")
        found, problems = run("experiment_result", {"sure_enough_pct": 95}, experiments=tests)
        self.assertEqual([r["verdict"] for r in found], ["B", "too few people", "no clear winner"])
        self.assertAlmostEqual(float(found[0]["sure_pct"]), 99.4, places=1)
        self.assertTrue(has(problems, "E2: a decision") and has(problems, "E4: counts"))

    def test_nobody_is_messaged_without_consent(self):
        contacts = rows("contacts", "1,a@x.in,email,yes,2026-01-01,form,no,", "2,A@x.in,email,yes,2026-01-01,form,yes,2026-12-29", "3,b@x.in,email,yes,,,no,")
        found, problems = run("list_clean", contacts=contacts)
        self.assertEqual([r["may_send"] for r in found], [False, False])
        self.assertTrue(has(problems, "after opting out"))

    def test_safety_ticket_and_risky_order(self):
        tickets = rows("tickets", "T1,2026-12-28,A,glass in jar,safety,,no,,,", "T2,2026-11-01,B,late,complaint,100,no,2026-11-02,,")
        found, problems = run("ticket_queue", {"acknowledge_hours": 48, "resolve_days": 30, "high_value": 5000}, tickets=tickets)
        self.assertEqual([(r["ticket"], r["to_founder"]) for r in found], [("T1", True), ("T2", False)])
        self.assertTrue(has(problems, "Stop selling") and has(problems, "T2: open 58 days"))
        orders = rows("orders", "O1,2026-12-28,A,web,900,0,cod,,yes,yes,0,new,2026-12-30", "O2,2026-12-20,B,web,900,500,prepaid,,no,yes,3,confirmed,2026-12-25")
        found, problems = run("order_check", {"cod_limit": 1000}, orders=orders)
        self.assertEqual([r["ship"] for r in found], [True, False])
        self.assertTrue(has(problems, "O2: promised by 2026-12-25"))


class Making(unittest.TestCase):
    def test_reorder(self):
        found, problems = run("reorder", stock=rows("stock", "A,50,10,0,10,5,20,12,30", "B,500,0,0,10,5,20,,30", "C,5,9,0,0,5,0,,30"))
        by = {r["product"]: r for r in found}
        # Free 40, reorder point 70, target 120: 80 short, in packs of 12 that is 84.
        self.assertEqual((by["A"]["reorder_at"], by["A"]["buy"], by["A"]["cost"], by["A"]["days_left"]), (70, 84, 2520, 4))
        self.assertEqual(by["B"]["buy"], 0)
        self.assertTrue(has(problems, "A: runs out in 4.0 days") and has(problems, "C: 9 promised but only 5"))

    def test_materials_with_waste_and_expiry(self):
        found, problems = run("make_plan", plan=rows("plan", "P,100,2027-01-10"), recipes=rows("recipes", "P,flour,0.9,10", "P,oil,0.1,0"),
                              materials=rows("materials", "flour,80,kg,50,", "oil,50,l,100,2027-01-01"))
        self.assertEqual([(r["material"], r["need"], r["short"]) for r in found], [("flour", 100, 20), ("oil", 10, 10)])
        self.assertTrue(has(problems, "oil: expires 2027-01-01"))

    def test_quotes_and_batches(self):
        quotes = rows("quotes", "Q1,A,Box,100,10,180,500,5,100,2027-01-30,yes", "Q2,B,Box,100,9,162,300,5,500,2027-01-30,yes", "Q3,C,Box,100,5,90,0,5,10,2026-12-01,yes")
        found, problems = run("quote_compare", {"quantity_needed": 200, "needed_within_days": 7}, quotes=quotes)
        # A: 2000 + 360 + 500. B must take 500: 4500 + 810 + 300.
        self.assertEqual([(r["quote"], r["landed_total"], r["usable"]) for r in found], [("Q1", 2860, True), ("Q2", 5610, True), ("Q3", 1180, False)])
        self.assertEqual(found[1]["per_needed_unit"], Decimal("28.05"))
        found, problems = run("batch_check", batches=rows("batches", "B1,P,2026-12-01,2027-06-01,100,95,95,v1,yes,Asha,yes", "B2,P,2026-12-01,,100,95,40,v1,no,,yes"))
        self.assertEqual([r["may_sell"] for r in found], [True, False])
        self.assertTrue(has(problems, "B2: 55 units already left"))

    def test_bookings_and_projects(self):
        book = rows("bookings", "1,Room,A,2027-01-01T10:00,2027-01-01T12:00,confirmed", "2,Room,B,2027-01-01T10:30,2027-01-01T11:00,held", "3,Room,C,2027-01-01T12:10,2027-01-01T13:00,confirmed", "4,Room,D,2027-01-01T10:00,2027-01-01T13:00,cancelled")
        _, problems = run("booking_clash", {"gap_minutes": 15}, bookings=book)
        self.assertEqual(len(problems), 2)
        _, problems = run("project_health", projects=rows("projects", "P1,X,site,2026-11-01,2027-01-30,1000,0,400"), milestones=rows("milestones", "P1,design,2026-11-20,2026-11-19,yes,400", "P1,build,2026-12-20,,no,500"))
        self.assertTrue(has(problems, "milestones add to 900.00") and has(problems, "400.00 accepted but not billed") and has(problems, "build was due"))


class People(unittest.TestCase):
    S = {"pay_month": "2026-11", "paid_days_in_month": 30, "overtime_rate_times": 2, "normal_hours_per_day": 8, "wage_check_days": 90}

    def test_month_wage_absence_and_overtime(self):
        staff = rows("staff", "S1,Asha,Packer,2026-01-01,,month,15000,,12000,2026-12-01,yes,yes")
        marks = rows("attendance", *(f"S1,2026-11-{d:02d},{'absent' if d == 5 else 'half' if d == 6 else 'off' if d % 7 == 1 else 'present'},{4 if d == 10 else ''}" for d in range(1, 31)))
        found, problems = run("payroll", self.S, staff=staff, attendance=marks, pay_items=rows("pay_items", "S1,2026-11,provident fund,deduct,1800,rule read 2026-12-20"))
        # 500 a day: 1.5 days off = 750. Overtime 4 h x 62.50 x 2 = 500.
        self.assertEqual((found[0]["basic"], found[0]["overtime"], found[0]["net"]), (14250, 500, 12950))
        self.assertEqual(problems, [])

    def test_part_month_and_low_wage(self):
        staff = rows("staff", "S1,Ravi,Helper,2026-11-21,,month,15000,,16000,2026-12-01,yes,no")
        marks = rows("attendance", *(f"S1,2026-11-{d},{'off' if d == 29 else 'present'}," for d in range(21, 31)))
        found, problems = run("payroll", self.S, staff=staff, attendance=marks)
        self.assertEqual(found[0]["basic"], 5000)
        found, _ = run("payroll", dict(self.S, paid_days_in_month=26), staff=staff, attendance=marks)
        self.assertEqual(found[0]["basic"], Decimal("5192.31"))
        for text in ("below the minimum", "appointment letter", "no statutory lines"):
            self.assertTrue(has(problems, text), text)

    def test_contract_notice_date(self):
        found, problems = run("contract_dates", {"warn_days": 30}, contracts=rows("contracts", "C1,Landlord,rent,2026-01-01,2027-03-31,90,yes,,yes,f", "C2,X,nda,2025-01-01,2026-01-01,,no,,yes,f"))
        self.assertEqual(found[1]["act_by"], date(2026, 12, 31))
        self.assertTrue(has(problems, "decide by 2026-12-31") and has(problems, "C2 with X: ended"))

    def test_scam(self):
        found, _ = run("scam_check", {"trusted_domains": ["mybank.in"]}, messages=rows("messages", "1,2026-12-29T10:00,Bank,sms,urgent kyc,https://mybank.in.verify.co/x,no,yes,yes", "2,2026-12-29T10:00,Bank,mail,statement,https://www.mybank.in/s,no,no,no"))
        self.assertEqual([r["risk"] for r in found], ["high", "low"])
        found, _ = run("scam_check", {"trusted_domains": ["mybank.in"]}, messages=rows("messages", "1,2026-12-29T10:00,X,sms,share the number you got,,no,yes,yes"))
        self.assertEqual(found[0]["risk"], "high")


class Hostile(unittest.TestCase):
    """Every job must survive odd but well-typed data, and never fail silently."""

    def value(self, spec, rng, ids):
        if spec["optional"] and rng.random() < 0.4:
            return None
        kind = spec["type"]
        if kind == "date":
            return TODAY + timedelta(days=rng.choice([-400, -31, -1, 0, 1, 14, 400]))
        if kind == "time":
            return datetime(2026, 12, 29, rng.randrange(24)) + timedelta(days=rng.randrange(-2, 3))
        if kind == "month":
            return rng.choice(["2026-10", "2026-11", "2026-12"])
        if kind in ("money", "num", "pct"):
            return Decimal(rng.choice(["0", "0.01", "1", "99.99", "50", "100000"])) if kind != "pct" else Decimal(rng.choice(["0", "5", "99"]))
        if kind == "int":
            return rng.choice([0, 1, 3, 5, 200, 5000])
        if kind == "yes":
            return rng.random() < 0.5
        if kind == "one":
            return rng.choice(spec["choices"])
        if kind == "id":
            return f"X{next(ids)}"
        if kind == "in":
            return f"X{rng.randrange(4)}"
        return {"gstin": "27AAPFU0939F1ZV", "url": "https://a.in/x"}.get(kind) or rng.choice(["a", "b", "Name 1", ""]) or "z"

    def test_random_tables(self):
        settings = desk.load_settings(TODAY, Path("no-such-file"))
        for name in desk.SETTING_LIST():
            settings.setdefault(name, 10)
        settings.update(cover_needed=["fire"], trusted_domains=["a.in"], home_state="Goa", zone="a", paid_days_in_month=30)
        rng = random.Random(7)
        for name, spec in deskwork.JOBS.items():
            for size in (0, 1, 6, 6, 6, 25):
                data = {}
                for table in spec["tables"] + tuple(spec["optional"]):
                    ids = iter(range(1000))
                    data[table] = [{c["name"]: self.value(c, rng, ids) for c in SCHEMA[table]} for _ in range(size)]
                with self.subTest(job=name, size=size):
                    found, problems = deskwork.run(name, data, TODAY, settings)
                    self.assertIsInstance(found, list)
                    self.assertTrue(all(isinstance(p, str) for p in problems))

    def test_a_missing_number_is_asked_for(self):
        for name, spec in deskwork.JOBS.items():
            if spec["settings"]:
                with self.assertRaises(deskwork.Missing):
                    deskwork.run(name, {}, TODAY, {})


if __name__ == "__main__":
    unittest.main()
