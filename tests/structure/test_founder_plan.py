"""The founder is asked first, the market is looked up for those wishes, and a plan for anybody is refused."""
import copy
import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import founder_plan as plan  # noqa: E402
import legal  # noqa: E402
import pages  # noqa: E402

SHOP = {"doing": "I want to start a clothing brand", "stage": "idea", "facts": {}, "answers": {}, "deferred": []}
FIGURES = {"reach": 25, "price": 1499, "profit_each": 500, "income": 60000, "money_in": 150000, "money_lose": 50000, "hours": 15}
PAGES = [f"https://shop{n}.example/a" for n in range(3)]


def told(company=SHOP, **figures):
    state = plan.blank()
    for part in plan.questions(company):
        for q in part["questions"]:
            plan.say(state, company, q["id"], f"my own words about {q['id']}", {**FIGURES, **figures}.get(q["id"]))
    state["own"] = [{"question": "a", "answer": "b"}] * plan.OWN_NEEDED
    return state


def looked(state, cost=520, sell=380, tax=5, batch=60, fixed=6000, prices="999,1299,1799,1999,2499"):
    plan.market(state, "rivals", "five shirts this man can buy", PAGES, prices=prices)
    plan.market(state, "complaints", "sleeves are short even in XXL", PAGES)
    plan.market(state, "demand", "people ask for it in forums", PAGES)
    for name, value in (("cost_each", cost), ("sell_each", sell), ("tax", tax), ("first_batch", batch), ("fixed", fixed)):
        plan.market(state, name, "a quote read on the page", PAGES, figure=value)
    plan.market(state, "gap", "tall men and a calm shirt that reaches the wrist")
    return state


def filled(state, company=SHOP):
    numbers = dict(price=1499, profit_each=500, sales_a_month=132, start_money=0)
    keeps = {n: f"kept through the way we handle {n}" for n in plan.wishes(company)}
    one = dict(name="Paid first", for_you="A white shirt whose sleeve reaches the wrist of Rohan, calm like the library you described.",
               must="Every size is cut for tall men first", keeps=keeps, gives_up={}, **numbers,
               test={"do": "Show 1 sample to 25 tall men", "days": 21, "pass": 10, "stop": 3},
               first_steps=["Message 5 tall friends tonight", "Order 2 samples from the tailor", "Open a link for paid orders"])
    return {"paths": [dict(copy.deepcopy(one), name=f"Path {n}") for n in "abc"], "best": 1,
            "why": "You said the fit for tall men may not change, so the price moves and the cut stays."}


@patch.object(legal, "load_state", return_value={"kinds": [], "facts": {}, "duties": {}})
class Asked(unittest.TestCase):
    def shown(self, state, company=SHOP):
        out = io.StringIO()
        with redirect_stdout(out):
            plan.show(state, company)
        return out.getvalue()

    def test_the_first_thing_asked_is_the_feeling_and_never_more_than_4(self, _):
        """On 30 Dec 2026 the first question of MWID was which runtime you use, and 2 AIs gave a plan nobody had asked the founder about."""
        text = self.shown(plan.blank())
        self.assertIn("How should people feel", text)
        self.assertEqual(text.count("plan say"), 4)
        self.assertIn("Give no plan, name, product, price or law yet", text)

    def test_every_round_is_short_and_covers_what_a_founder_must_be_asked(self, _):
        asked = {q["id"] for r in plan.questions(SHOP) for q in r["questions"]}
        self.assertLessEqual({"feel", "customer", "profit_each", "income", "end", "never", "love", "money_lose", "must"}, asked)
        self.assertTrue(all(len(r["questions"]) <= plan.PER_MESSAGE for r in plan.script()["rounds"]))

    def test_the_words_follow_the_trade(self, _):
        ask = lambda doing: " ".join(q["ask"] for r in plan.questions({**SHOP, "doing": doing}) for q in r["questions"])
        self.assertIn("keep from 1 piece", ask("clothing brand"))
        self.assertIn("garment", ask("clothing brand"))
        self.assertIn("keep from 1 pack", ask("I make pickle at home"))
        self.assertIn("keep from 1 night", ask("a homestay in the hills"))
        self.assertIn("keep from 1 customer", ask("something nobody has a word for"))
        self.assertNotIn("{unit}", ask("clothing brand"))

    def test_every_kind_of_business_gets_trade_questions(self, _):
        for kind in legal.load()["kinds"].values():
            self.assertTrue(any(g["fact"] in kind["is"] or g["fact"] == "services" for g in plan.script()["trades"]), kind["name"])

    def test_a_running_business_is_asked_less(self, _):
        running = {**SHOP, "stage": "running"}
        ids = [q["id"] for r in plan.questions(running) for q in r["questions"]]
        self.assertEqual(ids[0], "now")
        self.assertLess(len(ids), len([q for r in plan.questions(SHOP) for q in r["questions"]]))
        self.assertIn("profit_each", ids)

    def test_not_sure_is_an_answer_and_a_wish_is_never_filled_in(self, _):
        state = plan.blank()
        with self.assertRaisesRegex(ValueError, "notsure"):
            plan.say(state, SHOP, "price", "whatever is right")
        state["notsure"] = ["price"]
        self.assertTrue(plan.settled(state, "price"))
        full = looked(told())
        full["answers"].pop("price")
        full["notsure"] = ["price"]
        self.assertEqual(plan.fit(full)[0][0][:2], ("price", "TEST"))

    def test_the_steps_come_in_order(self, _):
        state = told()
        self.assertEqual(plan.stage(state, SHOP), "market")
        self.assertEqual(plan.stage({**state, "own": []}, SHOP), "own")
        looked(state)
        self.assertEqual(plan.stage(state, SHOP), "paths")
        state["paths"], state["chosen"] = filled(state), {"path": 1, "words": "yes this"}
        self.assertEqual(plan.stage(state, SHOP), "chosen")
        plan.say(state, SHOP, "feel", "loud and funny instead")
        self.assertEqual(plan.stage(state, SHOP), "paths", "a new wish needs a new plan")


@patch.object(legal, "load_state", return_value={"kinds": [], "facts": {}, "duties": {}})
class Market(unittest.TestCase):
    def test_a_finding_needs_pages_or_is_called_a_guess(self, _):
        state = plan.blank()
        with self.assertRaisesRegex(ValueError, "3 different pages"):
            plan.market(state, "rivals", "five shirts he can buy", PAGES[:1] * 3, prices="1,2,3,4,5")
        with self.assertRaisesRegex(ValueError, "at least 5 prices"):
            plan.market(state, "rivals", "five shirts he can buy", PAGES, prices="1,2,3")
        with self.assertRaisesRegex(ValueError, "full https"):
            plan.market(state, "demand", "people ask for it often", ["instagram"])
        plan.market(state, "cost_each", "what a maker may ask", guess=True, figure="Rs 520")
        self.assertEqual((state["market"]["cost_each"]["guess"], state["market"]["cost_each"]["number"]), (True, "520"))

    def test_wish_and_market_worked_out_by_hand(self, _):
        rows, ways = plan.fit(looked(told()))
        said = {name: (verdict, why) for name, verdict, why in rows}
        self.assertEqual([said[n][0] for n in ("price", "profit_each", "income", "money_lose")], ["FITS", "FITS", "TEST", "FITS"])
        self.assertIn("leaves 528", said["profit_each"][1])  # 1499 / 1.05 - 900
        self.assertIn("132 sales a month", said["income"][1])  # 66000 / 500

    def test_a_clash_gives_the_nearest_ways_out(self, _):
        rows, ways = plan.fit(looked(told(profit_each=700, money_lose=20000)))
        said = {name: verdict for name, verdict, _ in rows}
        self.assertEqual((said["profit_each"], said["money_lose"]), ("CLASH", "CLASH"))
        ways = dict(ways)
        self.assertIn("charge 1,680", ways["price"])  # 1600 x 1.05
        self.assertIn("accept 528", ways["profit_each"])
        self.assertIn("down to 728", ways["cost"])  # 1427.62 - 700
        self.assertIn("38 or fewer", ways["money_lose"])  # 20000 / 520

    def test_a_sale_that_loses_money_pays_no_income(self, _):
        rows, _ = plan.fit(looked(told(price=800)))
        self.assertEqual({n: v for n, v, _ in rows}["income"], "CLASH")


@patch.object(legal, "load_state", return_value={"kinds": [], "facts": {}, "duties": {}})
class Paths(unittest.TestCase):
    def faults(self, change=None, **figures):
        state = looked(told(**figures))
        form = filled(state)
        if change:
            change(form)
        return " | ".join(plan.check_paths(state, SHOP, form))

    def test_a_plan_made_for_this_founder_passes(self, _):
        self.assertEqual(self.faults(), "")

    def test_a_plan_for_anybody_is_refused(self, _):
        def set_all(name, value):
            return lambda form: form["paths"][0].update({name: value})
        for change, words in (
                (set_all("for_you", "Define your niche and build something people of today will really love to wear every day."), "fits any business"),
                (lambda f: f["paths"][0]["keeps"].pop("feel"), "feel"),
                (lambda f: f["paths"][0]["keeps"].update(feel="kept as you said", never="kept as you said"), "The same line twice"),
                (set_all("must", ""), "may not change"),
                (set_all("first_steps", ["go"]), "3 first steps"),
                (set_all("test", {"do": "Show 1 sample to 25 men", "days": 21, "pass": 3, "stop": 3}), "above the stop number"),
                (set_all("profit_each", 900), "leaves 528"),
                (set_all("sales_a_month", 70), "income is 29,000 here and the wish was 60,000, so it belongs in gives_up"),
                (set_all("price", 1899), "price is 1,899 here"),
                (set_all("start_money", 60000), "can lose 50,000"),
                (lambda f: f["paths"].pop(), "exactly 3 paths"),
                (lambda f: f.update(why="best one"), "why needs")):
            self.assertIn(words, self.faults(change))


class LinkOnly(unittest.TestCase):
    def test_an_ai_with_only_the_link_is_told_to_ask_first(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        first = plan.script()["rounds"][0]["questions"]
        self.assertLess(readme.index("start here"), readme.index("## Try MWID"))
        for q in first:
            self.assertIn(q["ask"].split("?")[0].split(".")[0], readme)
        built = pages.build()
        page, chat = built["desks/pages/founder.md"], built["MWID_FOR_CHAT.md"]
        self.assertLess(chat.index("The founder first"), chat.index("## PART 1"))
        for part in plan.script()["rounds"]:
            for q in part["questions"]:
                words = q["ask"].split("{unit}")[-1]
                self.assertIn(words, page)
                self.assertIn(words, chat)

    def test_an_updated_rule_stands_before_the_old_one(self):
        """On 30 Dec 2026 an AI read the old shop limit in Maharashtra because it was quoted first."""
        row = next(r for r in pages.build()["legal/pages/state-shops.md"].splitlines() if r.startswith("| Maharashtra"))
        self.assertLess(row.index("UPDATED: "), row.index("EARLIER RULE"))
        self.assertLess(row.index("less than 20 workers"), row.index("employing ten or more"))


if __name__ == "__main__":
    unittest.main()
