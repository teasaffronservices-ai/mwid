"""The kind of business must bring up every duty, and no duty may close on a promise."""
import ast
from datetime import timedelta
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import desk  # noqa: E402
import flow  # noqa: E402
import legal  # noqa: E402
import new_laws  # noqa: E402
import pages  # noqa: E402
import refresh_rules  # noqa: E402
import work  # noqa: E402

DATA = legal.load()
TODAY = refresh_rules.india_today()
OFFICIAL = "https://www.example.gov.in/act"
PAGE = "No person shall start this trade without a licence from the authority. " * 8

# What a careful adviser would never leave out, written before the engine was run.
MUST = {
    "I make pickle at home and sell it online": "food_licence food_label food_test food_bill food_return gst pan",
    "I run a small cafe": "food_licence food_hygiene food_board fire eating_house",
    "I sell handmade soap": "cosmetic_make cosmetic_label cosmetic_records",
    "I import toys": "toys_mark bis iec import_docs trade_policy pack_reg",
    "I give stock market tips": "sebi",
    "I am a fitness influencer": "influencer health_creator rights",
    "I run a coaching centre": "coaching_ads coaching_reg fire children_safety",
    "I sell gold jewellery": "hallmark hallmark_show aml_jewel",
    "I run a homestay": "lodge fire",
    "I am a wedding DJ": "music performer_rules event_perm",
    "I run a taxi booking app": "aggregator transport_rules market_owner",
    "I refurbish old phones and sell them online": "ewaste used_goods_rules electronics_crs wireless",
    "I run a security guard agency": "psara",
    "I am a vet and treat pets by video": "vet_reg",
    "I cremate pets": "cremation_rules pollution",
    "I cook treats for dogs and cats": "pet_food_rules",
    "I export handicrafts": "iec export_docs trade_policy wildlife",
    "I sell pesticides and seeds": "farm_licence farm_records",
    "I run a dental clinic": "clinic_reg bio_waste bio_report radiation profession_reg",
    "I sell herbal churna": "ayush_licence ayush_gmp health_claims",
    "I give small loans": "lend",
    "I am a property broker": "rera",
    "I run a playschool": "childcare_rules children_safety fire",
    "I manufacture plastic buckets": "pollution fire plastic_maker factory",
    "I shoot weddings with a drone": "drone_rules film_perm rights",
    "I sell second hand cars": "vehicle_trade used_goods_rules vehicle_records",
    "I run an online quiz game": "game_rules",
    "I write a news blog": "news_rules rights",
    "I run a beauty salon": "salon_rules spa_rules",
    "I run a pet shop": "animal_rules animal_records",
    "I run a pharmacy": "medicine_licence medicine_records",
    "I run a placement agency": "staffing_rules overseas_jobs",
    "I organise treks": "travel_rules trek_rules",
    "I collect scrap": "waste scrap_records",
}


def page(text=PAGE, status=200):
    return lambda url, page=None, force_ocr=False: (status, text, 0)


def state(*kinds, **facts):
    return dict(legal.blank(), kinds=list(kinds), facts=facts)


def status(current, today=TODAY):
    return {r["id"]: r["status"] for r in legal.assess(DATA, current, today)[0]}


class Coverage(unittest.TestCase):
    def test_31_businesses_bring_up_their_own_duties(self):
        for text, must in MUST.items():
            with self.subTest(business=text):
                kinds = legal.suggest(text, DATA["kinds"])
                self.assertTrue(kinds)
                self.assertEqual(set(must.split()) - set(status(state(*kinds))), set())

    def test_nothing_is_dropped_while_a_fact_is_unknown(self):
        self.assertEqual(len(status(state())), len(DATA["duties"]))
        self.assertEqual(status(state("packaged_food_maker"))["epf"], "ask")
        self.assertNotIn("epf", status(state("packaged_food_maker", staff=19)))
        self.assertIn("epf", status(state("packaged_food_maker", staff=20)))
        self.assertNotIn("sebi", status(state("packaged_food_maker")))
        self.assertIn("sebi", status(state("packaged_food_maker", investment_advice=True)), "the founder's answer wins")

    def test_every_reference_resolves(self):
        names = set(DATA["ask"]) | DATA["sector"]
        self.assertEqual(len({d["id"] for d in DATA["duties"]}), len(DATA["duties"]))
        for duty in DATA["duties"]:
            with self.subTest(duty=duty["id"]):
                self.assertIn(duty["stage"], DATA["stages"])
                self.assertTrue(duty["documents"] and duty["checks"] and duty["law"])
                host = urlsplit(duty["source"]).hostname
                self.assertTrue(host.endswith((".gov.in", ".nic.in", ".org.in", "crsbis.in")) or host == "prsindia.org" and "copy held by PRS" in duty["law"], host)
                if duty["when"] != "*":
                    text = duty["when"].replace("!", " not ").replace("&", " and ").replace("|", " or ").strip()
                    used = {n.id for n in ast.walk(ast.parse(text, mode="eval")) if isinstance(n, ast.Name)}
                    self.assertLessEqual(used, names)
        for kind in DATA["kinds"].values():
            self.assertLessEqual(set(kind["is"]), names)

    def test_condition_language(self):
        check = lambda text, **facts: legal.evaluate(text, facts)[0]
        self.assertEqual([check("a & b", a=True), check("a & b", a=False), check("a | b", a=True), check("!a", a=False)], [None, False, True, True])
        self.assertEqual([check("staff>=10", staff=9), check("staff>=10", staff=10), check("staff>=1 & staff<10", staff=10)], [False, True, False])
        self.assertEqual(legal.evaluate("a & (b | c)", {"a": True, "b": False})[1], {"c"})


class Gates(unittest.TestCase):
    def setUp(self):
        self.state = state("packaged_food_maker", staff=0)
        food_test = legal.find(DATA, "food_test")  # Stands for a duty whose page nobody has read yet.
        held = {k: food_test.pop(k) for k in ("quote", "seen", "seen_in") if k in food_test}
        self.addCleanup(food_test.update, held)

    def confirm(self, key, quote="shall start this trade without a licence", source=OFFICIAL, fetch=page()):
        return legal.confirm(DATA, self.state, key, quote, source, today=TODAY, fetch=fetch)

    def close(self, key, checks=None, proof="Certificate in the licence folder", **more):
        duty = legal.find(DATA, key)
        notes = [f"check number {n} seen on paper" for n, _ in enumerate(duty["checks"])] if checks is None else checks
        self.look(key)
        legal.done(DATA, self.state, key, proof, notes, today=TODAY, **more)

    def look(self, key, day=TODAY, **change):
        return legal.latest(DATA, self.state, key, "searched the authority's site and found nothing newer", OFFICIAL, today=day, fetch=page(), **change)

    def test_a_duty_needs_its_source_its_papers_and_each_check(self):
        with self.assertRaisesRegex(ValueError, "first read the official page"):
            self.close("food_test")
        with self.assertRaises(ValueError):
            self.confirm("food_test", "small sellers do not need any licence")
        with self.assertRaisesRegex(ValueError, "official government"):
            self.confirm("food_test", source="https://blog.example.com/a")
        self.assertTrue(self.confirm("food_test")["code_checked"])
        for bad in ({"proof": "yes"}, {"checks": []}, {"checks": ["all is fine now"] * 2}, {"expires": TODAY.isoformat()}):
            with self.assertRaises(ValueError):
                self.close("food_test", **bad)
        self.close("food_test", expires=(TODAY + timedelta(days=200)).isoformat())
        self.assertEqual(status(self.state)["food_test"], "done")

    def test_expiry_renewal_and_old_readings_come_back(self):
        self.confirm("food_label")
        self.close("food_label", expires=(TODAY + timedelta(days=80)).isoformat())
        self.assertEqual(status(self.state, TODAY + timedelta(days=30))["food_label"], "renew")
        self.assertEqual(status(self.state, TODAY + timedelta(days=81))["food_label"], "expired")
        self.confirm("food_test")
        self.close("food_test")
        self.assertEqual(status(self.state, TODAY + timedelta(days=legal.CONFIRM_DAYS + 1))["food_test"], "confirm")

    def test_a_law_that_changed_on_its_page_reopens_the_duty(self):
        self.confirm("food_label")
        self.close("food_label")
        tomorrow = TODAY + timedelta(days=1)
        legal.refresh(DATA, self.state, tomorrow, page())
        self.assertEqual(status(self.state, tomorrow)["food_label"], "done")
        legal.refresh(DATA, self.state, tomorrow, page("A new rule replaces the earlier one from today. " * 10))
        self.assertEqual(status(self.state, tomorrow)["food_label"], "confirm")
        legal.refresh(DATA, self.state, tomorrow, page("", 503))
        self.assertEqual(status(self.state, tomorrow)["food_label"], "done", "a page that is down is not a change")

    def test_nothing_is_closed_before_a_search_for_a_newer_law(self):
        self.confirm("food_label")
        checks = [f"check number {n} seen on paper" for n, _ in enumerate(legal.find(DATA, "food_label")["checks"])]
        with self.assertRaisesRegex(ValueError, "first look for a newer law"):
            legal.done(DATA, self.state, "food_label", "Label proof in the folder", checks, today=TODAY)
        self.look("food_label", TODAY - timedelta(days=legal.LATEST_DAYS + 1))
        with self.assertRaisesRegex(ValueError, "first look for a newer law"):
            legal.done(DATA, self.state, "food_label", "Label proof in the folder", checks, today=TODAY)
        self.close("food_label")
        later = TODAY + timedelta(days=legal.RELOOK_DAYS + 1)
        self.assertEqual(status(self.state, later)["food_label"], "confirm", "a closed duty asks again")
        with self.assertRaisesRegex(ValueError, "official government"):
            legal.latest(DATA, self.state, "food_label", "searched the web and found nothing", "https://blog.example.com/a", today=TODAY)

    def test_an_updated_rule_is_told_as_earlier_then_updated(self):
        self.confirm("food_label")
        self.close("food_label")
        words = "shall start this trade without a licence"
        with self.assertRaisesRegex(ValueError, "for a change give all"):
            self.look("food_label", now="A new licence is needed")
        day = TODAY + timedelta(days=5)
        self.look("food_label", day, now="A new licence is needed", quote=words, starts=day.isoformat())
        self.assertEqual(status(self.state, day)["food_label"], "open", "it was settled under the earlier rule")
        said = "\n".join(legal.told(self.state["duties"]["food_label"], day))
        self.assertLess(said.index("EARLIER RULE"), said.index("UPDATED RULE"))
        for part in (legal.find(DATA, "food_label")["quote"], "A new licence is needed", day.isoformat(), "existed earlier, it has since been updated", OFFICIAL):
            self.assertIn(part, said)
        self.assertNotIn("record was behind", said)
        self.look("food_label", day)
        self.assertIn("UPDATED RULE", "\n".join(legal.told(self.state["duties"]["food_label"], day)), "a later search does not erase the change")

    def test_a_change_older_than_the_record_is_owned_and_a_proposal_is_not_followed_yet(self):
        words = "shall start this trade without a licence"
        self.look("food_label", now="A new licence is needed", quote=words, starts="2025-01-01")
        self.assertIn("MWID's record was behind", "\n".join(legal.told(self.state["duties"]["food_label"], TODAY)))
        self.confirm("food_test")
        self.look("food_test", now="Tests twice a year", quote=words, proposed=True)
        said = "\n".join(legal.told(self.state["duties"]["food_test"], TODAY))
        self.assertIn("not law yet", said)
        self.assertNotIn("UPDATED RULE", said)
        start = TODAY + timedelta(days=3)
        self.look("food_test", now="Tests twice a year", quote=words, starts=start.isoformat())
        self.assertIn("A CHANGE IS COMING", "\n".join(legal.told(self.state["duties"]["food_test"], TODAY)))
        self.assertEqual(status(self.state, start)["food_test"], "confirm", "it asks again on the day the change starts")

    def test_a_new_law_in_the_lists_reopens_a_closed_duty_until_it_is_read(self):
        self.confirm("food_label")
        self.close("food_label")
        self.state["new_laws"] = {"since": "2026-12-30", "unread": [], "laws": [
            {"title": "The Food Label Act, 2027", "place": "India", "source": "https://prsindia.org/x.pdf", "passed": True, "touches": ["food_label"]}]}
        row = next(r for r in legal.assess(DATA, self.state, TODAY)[0] if r["id"] == "food_label")
        self.assertEqual(row["status"], "confirm")
        self.assertIn("The Food Label Act, 2027", row["why"])
        self.look("food_label")
        self.assertEqual(status(self.state)["food_label"], "done")

    def test_skipping_needs_a_reason_and_official_words(self):
        with self.assertRaises(ValueError):
            legal.skip(DATA, self.state, "food_test", "not needed", "shall start this trade without a licence", OFFICIAL, TODAY, page())
        with self.assertRaisesRegex(ValueError, "newer law"):
            legal.skip(DATA, self.state, "food_test", "The rule covers other kinds of food only", "shall start this trade without a licence", OFFICIAL, TODAY, page())
        self.look("food_test")
        legal.skip(DATA, self.state, "food_test", "The rule covers other kinds of food only", "shall start this trade without a licence", OFFICIAL, TODAY, page())
        self.assertEqual(status(self.state)["food_test"], "not_needed")

    def test_selling_waits_but_filing_does_not(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "work.jsonl"
            item, _ = flow.start(path, "Get the licence and open the shop", "strategy.direction", 0)
            for n, step in enumerate(item["steps"]):
                flow.answer(path, item["id"], step["n"], "done", f"note for step number {n}")
            stops = legal.blockers(legal.assess(DATA, self.state, TODAY)[0])
            self.assertTrue(stops)
            finish = lambda kind: flow.finish(path, item["id"], "ready", kinds=[kind], report={"rules": []}, ledger=Path(folder), own_holds=stops)
            self.assertIn("Do not sell yet", finish("sell")[0]["note"])
            self.assertIn("Your yes to file", finish("file")[0]["note"])

    def test_documents_refuse_a_gap(self):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            for name, spec in DATA["documents"].items():
                full = {f.rstrip("?"): "text" for f in spec["fields"]}
                self.assertIn(spec["name"], legal.draft(DATA, name, full, folder).read_text(encoding="utf-8"))
                must = next(f for f in spec["fields"] if not f.endswith("?"))
                with self.assertRaisesRegex(ValueError, must):
                    legal.draft(DATA, name, dict(full, **{must: " "}), folder)
            with self.assertRaisesRegex(ValueError, "not part"):
                legal.draft(DATA, "nda", {"colour": "red"}, folder)


def law_list(*rows):
    return "PRS " + "".join(f'<td><a href="files/bills_acts/{key}">{title}</a></td>' for key, title in rows)


class NewLaws(unittest.TestCase):
    def scan(self, pages, places=("Maharashtra",), known=frozenset()):
        def fetch(url):
            return next((body for part, body in pages.items() if part in url), law_list())
        return new_laws.scan(list(places), DATA["duties"], TODAY, fetch, set(known))

    def test_a_new_name_points_to_the_duties_it_may_change(self):
        fire = "bills_states/maharashtra/2027/Bill1.pdf"
        found = self.scan({"bills/states": law_list((fire, "The Maharashtra Fire Prevention (Amendment) Bill, 2027"), ("bills_states/goa/2027/Bill1.pdf", "The Goa Fire Bill, 2027")),
                           "acts/parliament": law_list(("acts_parliament/2027/MSME.pdf", "The Micro, Small and Medium Enterprises Development (Amendment) Act, 2027"))})
        self.assertEqual({law["title"][:12]: law["touches"] for law in found["laws"]}, {"The Maharash": ["fire"], "The Micro, S": ["udyam"]})
        self.assertEqual([law["passed"] for law in found["laws"] if law["touches"] == ["fire"]], [False])
        again = self.scan({"bills/states": law_list((fire, "The Maharashtra Fire Prevention (Amendment) Bill, 2027"))}, known={fire})
        self.assertEqual((again["laws"], again["unread"]), ([], []))
        self.assertIn("No new Act", new_laws.lines(again, {})[0])

    def test_a_wide_law_touches_every_state_duty_and_a_money_law_none(self):
        self.assertEqual(set(new_laws.touches("The Bihar Ease of Doing Business Act, 2026", "Bihar", DATA["duties"])), set(DATA["state_pages"]))
        self.assertEqual(new_laws.touches("The Protection of Interest of Depositors (in Financial Establishments) Bill, 2026", "Goa", DATA["duties"]), [])

    def test_a_list_that_did_not_open_is_never_nothing_new(self):
        found = self.scan({"prsindia.org": None})
        self.assertEqual(len(found["unread"]), 6)
        self.assertIn("NOT READ", "\n".join(new_laws.lines(found, {})))
        self.assertIn("lists did not open", "\n".join(new_laws.lines(found, {})))

    def test_every_legal_page_sends_the_reader_to_look_for_a_newer_law(self):
        made = pages.build()
        for name, text in made.items():
            if name.startswith("legal/pages/") and not name.endswith("README.md"):
                self.assertIn(pages.FIRST, text, name)
        for name in ("legal/pages/README.md", "MWID_FOR_CHAT.md"):
            self.assertIn(pages.NEWER, made[name], name)


class DeskTasks(unittest.TestCase):
    def test_every_task_has_steps_and_a_result(self):
        inventory = json.loads((ROOT / "docs/task_inventory.json").read_text(encoding="utf-8"))
        tasks = desk.tasks()
        self.assertEqual((len(tasks), sum(map(len, tasks.values()))), (51, 204))
        self.assertEqual(sum(len(rows) for desks in inventory.values() for rows in desks.values()), 204)
        schemas = desk.tables.schema()
        for name, rows in tasks.items():
            for spec in rows:
                with self.subTest(desk=name, task=spec["task"]):
                    self.assertGreaterEqual(len(spec["steps"]), 3)
                    self.assertTrue(spec["gives"])
                    self.assertTrue(all(j in desk.deskwork.JOBS for j in spec.get("job", [])))
                    self.assertTrue(all(t in schemas for t in desk.needed_tables(spec)))
        used = {j for rows in tasks.values() for spec in rows for j in spec.get("job", [])}
        self.assertEqual(used, set(desk.deskwork.JOBS))
        settings = {s for j in desk.deskwork.JOBS.values() for s in j["settings"]}
        self.assertEqual(settings, set(desk.SETTING_LIST()))

    def test_a_task_from_bad_data_to_a_passed_result(self):
        spec = desk.find("finance.cash-and-payments", "Receivables chase")
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            data, out = folder / "data", folder / "work"
            go = lambda: desk.verify("W1", spec, TODAY, folder=out, data=data, settings={})
            self.assertTrue(any("table missing" in e for e in go()))
            for name in ("invoices", "receipts"):
                desk.tables.new(name, data)
            head = (data / "invoices.csv").read_text(encoding="utf-8")
            (data / "invoices.csv").write_text(head + "I1,2026-13-01,A,,Goa,100,0,0,0,100,2026-12-01,,\n", encoding="utf-8")
            self.assertTrue(any("2026-13-01" in e for e in go()))
            (data / "invoices.csv").write_text(head + "I1,2026-11-01,A,,Goa,100,0,0,0,100,2026-12-01,,\n", encoding="utf-8")
            with (data / "receipts.csv").open("a", encoding="utf-8") as stream:
                stream.write("R1,2026-12-02,I9,5,upi,\n")
            errors = go()
            self.assertTrue(any("no rows" in e for e in errors) and any("problems.csv" in e for e in errors))
            desk.write(out / "W1/output.csv", ["invoice", "message", "next_date", "stop_when"], [{"invoice": "I1", "message": "x", "next_date": TODAY, "stop_when": "paid"}])
            form = desk.read_rows(out / "W1/problems.csv")
            desk.write(out / "W1/problems.csv", list(form[0]), [dict(row, action="find the invoice", owner="founder", by=TODAY) for row in form])
            self.assertEqual(go(), [])

    def test_code_steps_and_repeated_notes_are_refused(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "work.jsonl"
            item, _ = flow.start(path, "Chase late invoices", "finance.cash-and-payments", 2)
            self.assertIn(item["id"], item["steps"][0]["step"])
            with self.assertRaisesRegex(ValueError, "only code"):
                flow.answer(path, item["id"], 1, "done", "I looked at everything")
            flow.answer(path, item["id"], 2, "done", "matched all open payments")
            with self.assertRaisesRegex(ValueError, "already used"):
                flow.answer(path, item["id"], 3, "done", "matched all open payments")
            self.assertEqual(work.load(path)[item["id"]]["task"], "Receivables chase")

    def test_founder_numbers(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "settings.yaml"
            for bad in (("minimum_cash", "lots"), ("minimum_cash", "-5"), ("nothing", "1"), ("report_month", "Nov")):
                with self.assertRaises(ValueError):
                    desk.set_value(*bad, path)
            desk.set_value("minimum_cash", "Rs 50,000", path)
            self.assertEqual(desk.load_settings(TODAY, path)["minimum_cash"], "50000")
            self.assertNotIn("small_supplier_days", desk.load_settings(TODAY, path), "a legal limit has no opening value")

    def test_scheduled_model_gets_steps_but_no_figures_without_approval(self):
        spec = desk.find("finance.reporting", "Profit and loss, balance sheet")
        text = desk.brief(spec, TODAY, share=False)
        self.assertIn("Do these steps in order", text)
        self.assertNotIn("Figures worked out", text)

    def test_public_section_names_what_code_could_not_see(self):
        text = legal.public_section([("a", "reread", "ok"), ("b", "unread", "page did not open")])
        self.assertIn("Code saw 1 of them", text)
        self.assertIn("- b: page did not open", text)


class StateLaw(unittest.TestCase):
    """Another State's words must never settle a duty that State law decides."""

    def at(self, *places):
        return dict(DATA, places=list(places))

    def status(self, data, key="shops"):
        current = state("packaged_food_maker", premises=True)
        return next(r for r in legal.assess(data, current, TODAY)[0] if r["id"] == key)

    def shown(self, data, key="shops"):
        out = io.StringIO()
        with redirect_stdout(out):
            legal.show_duty(data, legal.at_home(data, legal.find(data, key)), {})
        return out.getvalue()

    def test_every_duty_has_words_from_a_page_or_is_marked_practice(self):
        self.assertEqual([d["id"] for d in DATA["duties"] if not d.get("quote") and not d.get("practice")], [])

    def test_words_code_did_not_read_say_so(self):
        """On 30 Dec 2026 a search copy still showed an old period for keeping batch records. Copies stay the exception."""
        copies = [d for d in DATA["duties"] if d.get("seen_in")]
        self.assertLessEqual(len(copies), 1)
        for duty in copies:
            self.assertIn("not opened by code", duty["seen_in"])
            self.assertIn(duty["seen_in"], self.shown(DATA, duty["id"]))

    def test_a_research_copy_is_not_called_official(self):
        said = self.shown(DATA, "cash_limit")
        self.assertIn("Copy of the text: https://prsindia.org", said)
        self.assertNotIn("Official page", said)

    def test_a_later_change_is_shown_with_the_old_words(self):
        """On 30 Dec 2026 a live test showed the Maharashtra limit had moved from 10 to 20 workers a year before."""
        said = self.shown(self.at("Maharashtra"))
        self.assertIn("Since 1 October 2025: 20 or more workers", said)
        self.assertIn("less than 20 workers will no longer need", said)
        self.assertGreater(sum(name == "shops in Maharashtra" for name, _, _ in legal.readings(DATA)), 1)

    def test_a_city_is_told_its_act_may_differ(self):
        self.assertIn(legal.BY_CITY, self.shown(self.at("Kerala"), "trade_licence"))
        self.assertNotIn(legal.BY_CITY, self.shown(self.at("Kerala"), "shops"))

    def test_a_change_says_what_is_new_and_what_is_gone(self):
        out = io.StringIO()
        with redirect_stdout(out):
            legal.show_change(DATA, ["shops", "vet_reg"], [{"id": "shops"}, {"id": "gst"}])
        new, gone = out.getvalue().splitlines()
        self.assertIn(legal.find(DATA, "gst")["title"], new)
        self.assertIn(legal.find(DATA, "vet_reg")["title"], gone)

    def test_a_vet_service_meets_waste_rules_and_not_pet_shop_rules(self):
        facts = legal.facts_for(DATA, {"kinds": ["vet_care"], "facts": {}})
        due = {d["id"] for d in DATA["duties"] if legal.evaluate(d["when"], facts)[0]}
        self.assertIn("bio_waste", due)
        self.assertNotIn("animal_rules", due)

    def test_the_place_to_act_is_shown_beside_the_law(self):
        for duty in DATA["duties"]:
            if duty.get("act_at"):
                self.assertNotEqual(duty["act_at"], duty["source"], duty["id"])
                self.assertIn(duty["act_at"], self.shown(DATA, duty["id"]))

    def test_the_founders_own_state_is_used(self):
        row = self.status(self.at("Kerala"))
        self.assertEqual(row["status"], "open")
        self.assertIn("Kerala", row["law"])
        self.assertIn("Kerala", self.shown(self.at("Kerala")))
        self.assertNotIn("NOT READ YET", self.shown(self.at("Kerala")))

    def test_a_state_without_a_page_is_held_and_named(self):
        for places, words in ((["Lakshadweep"], "Lakshadweep"), ([], "name the State"), (["Kerala", "Lakshadweep"], "Lakshadweep")):
            with self.subTest(places):
                row = self.status(self.at(*places))
                self.assertEqual(row["status"], "confirm")
                self.assertIn(words, row["why"])
                self.assertIn("NOT READ YET", self.shown(self.at(*places)))

    def test_the_example_page_cannot_settle_it_but_the_own_page_can(self):
        data, current = self.at("Lakshadweep"), state("packaged_food_maker", premises=True)
        example = legal.find(data, "shops")
        for source in (None, example["source"]):
            with self.assertRaisesRegex(ValueError, "own State"):
                legal.confirm(data, current, "shops", "shall start this trade without a licence", source, today=TODAY, fetch=page())
        legal.confirm(data, current, "shops", "shall start this trade without a licence", OFFICIAL, today=TODAY, fetch=page())
        self.assertEqual(next(r for r in legal.assess(data, current, TODAY)[0] if r["id"] == "shops")["status"], "open")

    def test_state_pages_are_whole_and_real(self):
        places = set(yaml.safe_load((legal.ROOT / "onboarding/places.yaml").read_text(encoding="utf-8")))
        self.assertEqual(set(DATA["state_pages"]), {d["id"] for d in DATA["duties"] if d.get("states") == "all"})
        for key, rows in DATA["state_pages"].items():
            self.assertLessEqual(set(rows), places, key)
            for place, row in rows.items():
                with self.subTest(duty=key, place=place):
                    self.assertTrue(row["law"] and len(row["quote"].split()) >= 3)
                    host = urlsplit(row["source"]).hostname
                    copies = {"prsindia.org": "copy held by PRS", "www.ielrc.org": "copy held by IELRC"}
                    # The Maharashtra health department puts its orders on the site of its own AYUSH mission.
                    self.assertTrue(host.endswith(".gov.in") or host == "www.mahaayush.in" or copies.get(host, "no copy") in row["law"], host)

    def test_no_separate_order_names_the_general_law_but_still_holds(self):
        data = self.at("Mizoram")
        self.assertEqual(legal.general_law(data, "eating_house", "Mizoram"), DATA["state_pages"]["trade_licence"]["Mizoram"])
        said = self.shown(data, "eating_house")
        self.assertIn("No separate order of Mizoram was found", said)
        self.assertIn(DATA["state_pages"]["trade_licence"]["Mizoram"]["law"], said)
        self.assertNotIn("quote", legal.at_home(data, legal.find(data, "eating_house")))
        self.assertIsNone(legal.general_law(data, "eating_house", "Kerala"))
        self.assertIsNone(legal.general_law(data, "shops", "Mizoram"))
        self.assertIsNone(legal.general_law(data, "eating_house", "Chandigarh"))  # The trade licence sections were left out there.

    def test_a_food_licence_that_replaces_the_city_licence_is_shown(self):
        for place in ("Bihar", "Jammu and Kashmir", "Delhi", "West Bengal"):
            for key in ("trade_licence", "eating_house"):
                self.assertIn("food licence", DATA["state_pages"][key][place]["law"], (key, place))
        for key, rows in DATA["state_pages"].items():
            self.assertNotIn("Greater Hyderabad Municipal Corporation Act, 1955", rows.get("Telangana", {}).get("law", ""), key)

    def test_a_scanned_law_is_read_from_the_picture_of_its_page(self):
        asked = []

        def fetch(source, page=None, force_ocr=False):
            asked.append((page, force_ocr))
            return 200, DATA["state_pages"]["fire"]["Assam"]["quote"] + " and more words of the law. " * 20, ""

        data = dict(DATA, duties=[], state_pages={"fire": {"Assam": DATA["state_pages"]["fire"]["Assam"]}})
        self.assertEqual(legal.recheck(data, None, fetch)[0][1], "reread")
        self.assertEqual(asked, [(DATA["state_pages"]["fire"]["Assam"]["page"], True)])

    def test_every_state_page_is_opened_again_within_7_days(self):
        week = [name for n in range(7) for name, _, _ in legal.readings(DATA, TODAY + timedelta(days=n))]
        self.assertEqual(set(week), {name for name, _, _ in legal.readings(DATA)})


class LinkOnlyPages(unittest.TestCase):
    """An AI with only the link reads these. On 29 Dec 2026 one skipped the big data file and used old lists."""

    def test_pages_match_the_data(self):
        self.assertEqual(pages.stale(), [])

    def test_no_duty_is_lost_for_1_kind_or_2_kinds_together(self):
        shared = {d["id"] for d in pages.duties_for(DATA)}
        own = {k: {d["id"] for d in pages.duties_for(DATA, k)} for k in DATA["kinds"]}
        for a in DATA["kinds"]:
            for b in DATA["kinds"]:
                facts = legal.facts_for(DATA, {"kinds": [a, b], "facts": {}})
                need = {d["id"] for d in DATA["duties"] if legal.evaluate(d["when"], facts)[0] is not False}
                self.assertLessEqual(need, shared | own[a] | own[b], (a, b))

    def test_pages_stay_short_and_are_named_first(self):
        for name, text in pages.build().items():
            self.assertLess(len(text), 330000 if name == "MWID_FOR_CHAT.md" else 30000, name)
        top = (ROOT / "START_HERE.md").read_text(encoding="utf-8")[:1200]
        self.assertIn("legal/pages/README.md", top)
        self.assertIn("desks/pages/README.md", top)

    def test_every_link_between_pages_works(self):
        built = pages.build()
        for name, text in built.items():
            for target in re.findall(r"\]\(([a-z_-]+\.md)\)", text):
                self.assertIn(f"{name.rsplit('/', 1)[0]}/{target}", built, name)

    def test_the_chat_file_holds_every_duty_and_every_task(self):
        """On 29 Dec 2026 Gemini could not open GitHub at all. This file is then the whole of MWID."""
        text = pages.build()["MWID_FOR_CHAT.md"]
        self.assertEqual([d["id"] for d in DATA["duties"] if d["title"] not in text], [])
        self.assertEqual([r["task"] for rows in desk.tasks().values() for r in rows if r["task"] not in text], [])


if __name__ == "__main__":
    unittest.main()
