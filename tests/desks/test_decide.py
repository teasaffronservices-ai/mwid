"""Decisions checked against answers worked out by hand, 5 of them from businesses whose outcome is public."""
from decimal import Decimal
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import decide  # noqa: E402

BASE = {"question": "Should I?", "sales_per_active_month": 0, "price": 0, "costs_per_sale": {}, "other_profit_per_active_month": 0, "active_months": 12, "fixed_per_month": 0,
        "cash": 0, "owed_now": {}, "customers_paid_ahead": 0, "plan_extra_fixed": 0, "plan_saves_per_sale": 0, "plan_sales_times": 1, "plan_sales_proof": "",
        "purpose_money": 0, "purpose_spent": 0, "purpose_units_planned": 0, "purpose_units_bought": 0}


def run(**given):
    values, missing = decide.read({**BASE, **given})
    assert not missing, missing
    answer, sums, reasons = decide.work_out(values)
    return answer, {k: round(float(v), 2) for k, v in sums}, " ".join(reasons)


class Decide(unittest.TestCase):
    def early(self, **given):
        values, missing = decide.read(given)
        self.assertTrue(missing)
        sums, stop = decide.so_far(values)
        return {k: float(v) for k, v in sums}, " ".join(stop)

    def test_a_clear_stop_does_not_wait_for_other_answers(self):
        """Live test, 30 Dec 2026: pay due of 24 crore against 18 crore in the bank only said NOT YET."""
        sums, stop = self.early(question="New centres?", cash=180000000, owed_now={"teachers": 240000000})
        self.assertIn("short by 60,000,000", stop)
        self.assertEqual(sums["cash after money already due"], -60000000)

    def test_a_loan_that_loses_money_is_a_stop_before_the_bank_balance_is_known(self):
        """Live test, 30 Dec 2026: 23,200 a month and an instalment of 28,000."""
        plan = dict(question="Loan?", sales_per_active_month=22, price=3100, costs_per_sale={}, other_profit_per_active_month=33000, active_months=12,
                    fixed_per_month=78000, plan_saves_per_sale=0, plan_extra_fixed=28000, plan_sales_times=1)
        sums, stop = self.early(**plan)
        self.assertEqual(sums["active month"], 23200)
        self.assertIn("loses 57,600", stop)
        self.assertEqual(self.early(**{**plan, "plan_extra_fixed": 10000})[1], "")

    def test_a_machine_that_saves_less_than_its_instalment(self):
        """Live test, 30 Dec 2026: 5 saved on each of 4,000 pieces against an instalment of 26,000."""
        given = dict(sales_per_active_month=4000, price=200, costs_per_sale={"material": 70, "courier": 60, "fees": 40}, fixed_per_month=210000, cash=630000,
                     plan_extra_fixed=26000, plan_saves_per_sale=5)
        answer, sums, _ = run(**given)
        self.assertEqual((answer, sums["saved in an active month"], sums["year after the plan, today's sales"] / 12), ("STOP", 20000, -96000))
        self.assertEqual(sums["sales in a year for the saving to pay the plan's extra cost"] / 12, 5200)
        self.assertEqual(round(sums["months the cash lasts, plan with today's sales"], 2), 6.56)
        with self.assertRaisesRegex(ValueError, "cannot save more"):
            run(**{**given, "plan_saves_per_sale": 171})

    def test_half_the_answers_never_give_a_go(self):
        self.assertEqual(self.early(question="Grow?", price=100), ({}, ""))

    def test_growth_that_loses_on_every_order(self):
        """Real: a delivery app in 17 cities that later closed. Discount, fixed cost and cash are assumed."""
        answer, sums, why = run(sales_per_active_month=600000, price=80, costs_per_sale={"delivery": 68, "discount": 40},
                                fixed_per_month=25000000, cash=200000000, plan_sales_times=2)
        self.assertEqual((answer, sums["left from 1 sale"]), ("STOP", -28))
        self.assertEqual(sums["active month"], -41800000)
        self.assertEqual(sums["months the cash lasts, today"], 4.78)
        self.assertEqual(sums["months the cash lasts, plan with the sales expected"], 3.41)
        self.assertIn("More sales make the loss bigger", why)

    def test_a_season_hidden_in_a_good_month(self):
        answer, sums, _ = run(sales_per_active_month=240, price=450, costs_per_sale={"all": 195}, active_months=7, fixed_per_month=60000)
        self.assertEqual((answer, sums["active month"], sums["year, before tax"]), ("STOP", 1200, -291600))
        self.assertEqual(sums["sales needed in a year to break even"], 2824)

    def test_loan_money_and_missing_units(self):
        """Real: loans for 6,400 vehicles, 4,704 bought. Amounts in crore."""
        answer, sums, why = run(price=1, cash=95, purpose_money=663, purpose_spent=568, purpose_units_planned=6400, purpose_units_bought=4704)
        self.assertEqual((answer, sums["units still to buy"], sums["purpose money that must still be there"]), ("STOP", 1696, 95))
        self.assertEqual(sums["money needed for the rest"], 204.79)
        self.assertIn("109.79", why)

    def test_purpose_money_that_is_gone(self):
        answer, _, why = run(price=1, cash=10, purpose_money=663, purpose_spent=568)
        self.assertEqual(answer, "STOP")
        self.assertIn("Find where it went", why)

    def test_fees_in_advance_and_unpaid_wages(self):
        """Real: fees of 250.2 crore from 14,411 students. Cash and wages due are assumed."""
        answer, sums, why = run(price=1, cash=18, owed_now={"wages": 24}, customers_paid_ahead="250.2")
        self.assertEqual((answer, sums["cash after money already due"], sums["cash less everything owed"]), ("STOP", -6, -256.2))
        self.assertIn("Do not collect more in advance", why)

    def test_a_loan_that_needs_sales_nobody_has_proved(self):
        plan = dict(sales_per_active_month=22, price=4500, costs_per_sale={"gas": 900, "pickup": 500}, other_profit_per_active_month=33000, fixed_per_month=78000, cash=100000, plan_extra_fixed=28000)
        answer, sums, _ = run(**plan)
        self.assertEqual((answer, sums["year after the plan, today's sales"]), ("STOP", -57600))
        self.assertEqual((sums["active month"], sums["sales needed in a year after the plan"]), (23200, 283))
        answer, _, why = run(**plan, plan_sales_times="1.2")
        self.assertEqual(answer, "NOT YET")
        self.assertIn("nothing yet proves", why)
        self.assertEqual(run(**{**plan, "sales_per_active_month": 40})[0], "GO")

    def test_a_missing_number_is_a_question(self):
        _, missing = decide.read({"question": "Should I?"})
        self.assertEqual(len(missing), len(decide.FIELDS) - 2)
        for bad in ({"price": -1}, {"price": "NaN"}, {"active_months": 13}, {"costs_per_sale": 5}, {"other": 1}):
            with self.assertRaises(ValueError):
                decide.read({**BASE, **bad})


if __name__ == "__main__":
    unittest.main()
