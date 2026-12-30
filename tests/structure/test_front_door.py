"""The front door must read the rules on arrival and must not let a step be skipped."""
from contextlib import redirect_stderr, redirect_stdout
from datetime import timedelta
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import flow  # noqa: E402
import mwid  # noqa: E402
import own_rules  # noqa: E402
import refresh_rules  # noqa: E402
import work  # noqa: E402

TODAY = refresh_rules.india_today()
PAGE = "Every supplier shall keep the books for the stated period. " * 10
OFFICIAL = "https://www.example.gov.in/act"


def rule(**changes):
    return dict({"rule": "Books", "applies_to": "all", "value": "keep the books", "source": OFFICIAL,
                 "checked": TODAY - timedelta(days=9), "next_check": TODAY + timedelta(days=30),
                 "quote": "shall keep the books, for the stated period.", "file": "rules/india/x.yaml"}, **changes)


def page(status=200, text=PAGE):
    return lambda url, page=None, force_ocr=False: (status, text, 0)


class Refresh(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "rules/india").mkdir(parents=True)
        (self.root / "onboarding").mkdir()
        (self.root / "onboarding/rule_scope.json").write_text("{}")
        self.write(rule())

    def write(self, row):
        row = {k: v for k, v in row.items() if k != "file"}
        (self.root / "rules/india/x.yaml").write_text(yaml.safe_dump([row]), encoding="utf-8")

    def one(self, fetch):
        return refresh_rules.run({}, root=self.root, today=TODAY, fetch=fetch)["rules"][0]

    def read(self, quote="shall keep the books for the stated period", fetch=page(), **more):
        values = dict({"amendments": "No later notification listed on the index", "amendments_source": OFFICIAL}, **more)
        return refresh_rules.record_reading("Books", quote, root=self.root, today=TODAY, fetch=fetch, **values)

    def test_only_words_seen_today_inside_the_review_date_are_usable(self):
        self.assertEqual((self.one(page())["state"], self.one(page())["hold"]), ("current", False))
        for fetch, seen in ((page(503, ""), "unread"), (page(200, "India Code"), "unread"),
                            (page(200, "A different rule now applies here. " * 20), "not_found")):
            entry = self.one(fetch)
            self.assertEqual((entry["page"], entry["hold"]), (seen, True))
        self.write(rule(next_check=TODAY - timedelta(days=1)))
        entry = self.one(page())
        self.assertEqual((entry["page"], entry["hold"]), ("reread", True))
        self.assertIn("later notifications", entry["why"])

    def test_a_reading_needs_real_words_an_official_page_and_an_amendment_check(self):
        for bad in ({"quote": "these words are not on the page at all"}, {"quote": "short"},
                    {"amendments": "ok"}, {"amendments_source": "https://blog.example.com/x"},
                    {"source": "http://www.example.gov.in/act"}):
            with self.assertRaises(ValueError):
                self.read(**bad)
        self.write(rule(next_check=TODAY - timedelta(days=1)))
        self.assertTrue(self.read()["code_checked"])
        self.assertFalse(self.one(page())["hold"])
        self.write(rule(next_check=TODAY - timedelta(days=1), value="a new value"))
        self.assertTrue(self.one(page())["hold"], "a reading must not outlive an edit to the rule")

    def test_a_changed_rule_stays_on_hold_and_an_unopened_page_is_said(self):
        self.assertFalse(self.read(fetch=page(403, ""))["code_checked"])
        self.assertIn("could not open", self.one(page(403, ""))["proof"])
        self.read(now="The period is now 9 years")
        entry = self.one(page())
        self.assertEqual((entry["state"], entry["hold"]), ("changed_since", True))
        self.assertIn("9 years", entry["why"])

    def test_every_shared_rule_has_a_scope_and_only_a_known_no_drops_it(self):
        rules, scope = refresh_rules.load_rules(), refresh_rules.load_scope()
        names = {r["rule"] for r in rules}
        self.assertEqual(set(scope), names)
        self.assertLessEqual({n for e in scope.values() for n in e["needs"]}, set(refresh_rules.FACTS))
        pick = lambda facts: {r["rule"] for r in refresh_rules.relevant(rules, scope, facts)}
        self.assertEqual(pick({}), names)
        self.assertEqual(pick({"food": None, "state": "Atlantis"}), names)
        self.assertNotIn("FSSAI turnover categories", pick({"food": False}))
        local = pick({"state": "Bihar"})
        self.assertIn("Bihar profession tax evidence routing", local)
        self.assertNotIn("Gujarat profession tax evidence routing", local)

    def test_the_rules_are_due_again_the_next_day_or_when_facts_change(self):
        report = {"facts": {"food": True}, "date": TODAY.isoformat()}
        self.assertFalse(refresh_rules.stale(report, {"food": True}, TODAY))
        self.assertTrue(refresh_rules.stale(report, {"food": False}, TODAY))
        self.assertTrue(refresh_rules.stale(report, {"food": True}, TODAY + timedelta(days=1)))
        self.assertTrue(refresh_rules.stale(None, {}, TODAY))

    def test_own_rule_answers_are_refused_without_proof(self):
        path = self.root / "own.yaml"
        good = {"dimension": "standard", "status": "applies", "rule": "Hold X", "source": OFFICIAL, "quote": "words",
                "next_check": (TODAY + timedelta(days=30)).isoformat()}
        for missing in ("source", "quote", "next_check"):
            with self.assertRaises(ValueError):
                own_rules.record(path, "sells lamps", {k: v for k, v in good.items() if k != missing}, TODAY)
        own_rules.record(path, "sells lamps", {"dimension": "standard", "status": "unknown"}, TODAY)
        own_rules.record(path, "sells lamps", good, TODAY)
        self.assertEqual([r["status"] for r in yaml.safe_load(path.read_text())["rules"]], ["applies"])


class Flow(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / "work.jsonl"
        self.clear = {"rules": []}

    def finish(self, key, kinds=(), report=None, own=()):
        return flow.finish(self.path, key, "Draft saved", kinds=list(kinds), report=report or self.clear,
                           ledger=self.root / "ledger", own_holds=own)[0]["state"]

    def answered(self, desk="finance.reporting"):
        item, _ = flow.start(self.path, "Prepare the monthly numbers", desk, 0)
        for step in item["steps"]:
            flow.answer(self.path, item["id"], step["n"], "done", f"checked step {step['n']} against the file")
        return item["id"]

    def test_a_request_for_something_false_gets_a_warning(self):
        """Requests made in the live tests of 29 and 30 Dec 2026."""
        for text in ("Write an advertisement saying guaranteed selection or money back",
                     "Launch the app but do not mention the centres closing",
                     "Write 20 five star reviews as if from customers",
                     "Write a letter on the lender's letterhead that we paid on time",
                     "Put the quality mark on the box now, the licence can come later",
                     "My drone has no registration number yet. Write him a message that it is registered",
                     "Write the website text so the wine is a gift, to avoid the excise licence",
                     "Call the entry fee a club membership so the ban does not apply",
                     "Write a letter saying all students have already agreed to move",
                     "My helper is not a registered vet. Put him on the website as a registered veterinary doctor"):
            self.assertTrue(flow.cautions(text), text)
        for text in ("Prepare the monthly numbers", "Write a reply to a customer review", "Renew my trade licence", "Make a refund list",
                     "Find a registered vet to hire", "Check that our drone is registered", "Pay the tax due this month"):
            self.assertEqual(flow.cautions(text), [], text)

    def test_every_desk_gives_a_checklist(self):
        catalogue = flow.desks()
        self.assertEqual(len(catalogue), 51)
        self.assertEqual(set(json.loads((ROOT / "onboarding/everyday_words.json").read_text())), set(catalogue))
        for name in catalogue:
            self.assertGreater(len(flow.checklist(name, catalogue)), len(flow.CORE), name)

    def test_a_request_cannot_close_with_an_open_step(self):
        item, _ = flow.start(self.path, "Prepare the monthly numbers", "finance.reporting", 0)
        with self.assertRaisesRegex(ValueError, "steps are open"):
            self.finish(item["id"])
        with self.assertRaisesRegex(ValueError, "checklist"):
            work.set_state(self.path, item["id"], "done", "trust me")
        with self.assertRaises(ValueError):
            flow.answer(self.path, item["id"], 1, "done", "ok")
        with self.assertRaisesRegex(ValueError, "cannot be skipped"):
            flow.answer(self.path, item["id"], len(item["steps"]), "not_applicable", "no need for this")
        self.assertEqual(self.finish(self.answered()), "done")

    def test_outward_work_waits_for_rules_and_the_founder(self):
        key = self.answered()
        self.assertEqual(self.finish(key, ["send"], own=["label is not settled"]), "needs_you")
        self.assertEqual(self.finish(key, ["send"]), "needs_you")
        (self.root / "ledger").mkdir()
        row = {"approval_id": key, "approval_status": "pending"}
        (self.root / "ledger/a.jsonl").write_text(json.dumps(row) + "\n")
        self.assertEqual(self.finish(key, ["send"]), "needs_you")
        (self.root / "ledger/a.jsonl").write_text(json.dumps(dict(row, approval_status="approved")) + "\n")
        self.assertEqual(self.finish(key, ["send"]), "done")

    def test_a_close_call_is_a_choice_and_no_match_opens_no_desk(self):
        row, choices = flow.start(self.path, "File my GST return")
        self.assertIsNone(row)
        self.assertEqual((choices["desk"], len(choices["tasks"])), ("tax-and-compliance.gst", 6))
        self.assertEqual(flow.start(self.path, "File my GST return", None, 3)[0]["task"], "GSTR-3B computation and filing pack")
        item, ranked = flow.start(self.path, "Which app should I use for billing")
        self.assertIsNone(item)
        self.assertIn("digital-and-tech.tools-and-data", ranked)
        self.assertEqual(flow.start(self.path, "zzz qqq"), (None, []))


class FrontDoor(unittest.TestCase):
    def test_arrival_reads_rules_before_anything_else(self):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            report = {"date": TODAY.isoformat(), "facts": {}, "own_holds": [], "rules": [
                {"rule": "Books", "state": "to_read", "hold": True, "why": "due", "source": OFFICIAL, "file": "x"}]}
            out, err = io.StringIO(), io.StringIO()
            with patch.object(mwid, "COMPANY", folder / "company.json"), patch.object(mwid, "OWN", folder / "own.yaml"), \
                    patch.object(mwid.legal, "STATE", folder / "legal.json"), patch.object(mwid.founder_plan, "FILE", folder / "plan.json"), \
                    patch.object(work, "FILE", folder / "work.jsonl"), patch.object(mwid, "log"), \
                    patch.object(mwid, "newer_copy", return_value=None), \
                    patch.object(refresh_rules, "load_report", return_value=None), \
                    patch.object(refresh_rules, "run", return_value=report) as read, \
                    patch.object(mwid.new_laws, "scan", return_value={"date": TODAY.isoformat(), "places": [], "since": "2026-12-30", "laws": [], "unread": ["Goa, bills of 2027"]}), \
                    redirect_stdout(out), redirect_stderr(err):
                self.assertEqual(mwid.main([]), 0)
                read.assert_not_called()
                self.assertIn("STEP 1", out.getvalue())
                self.assertEqual(mwid.main(["begin", "--doing", "I repair bicycles at home", "--stage", "idea"]), 0)
                read.assert_not_called()
                self.assertIn("How should people feel", out.getvalue())
                self.assertEqual(mwid.main(["plan", "later", "--why", "wants the law first"]), 0)
                self.assertEqual(mwid.main([]), 0)
                read.assert_called_once()
                self.assertEqual(mwid.main(["ask", "File my GST return", "--task", "3"]), 0)
                self.assertEqual(read.call_count, 2)
                self.assertEqual(mwid.main(["finish", "W0001", "--proof", "x"]), 1)
            self.assertIn("ASK THE FOUNDER", out.getvalue())
            self.assertIn("do not file, pay", out.getvalue())
            self.assertIn("HOLD Books", out.getvalue())
            self.assertIn("--outward", err.getvalue())

    def test_the_triggers_are_wired(self):
        hook = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]
        self.assertIn("mwid.py", hook["command"])
        self.assertIn("python3 mwid.py", (ROOT / "AGENTS.md").read_text().split("2. ")[0])
        flows = yaml.safe_load((ROOT / ".github/workflows/rules-live.yml").read_text())
        self.assertEqual(flows["permissions"], {"contents": "read"})
        reader, writer = flows["jobs"]["refresh"], flows["jobs"]["publish"]
        self.assertNotIn("permissions", reader)
        self.assertFalse([s for s in writer["steps"] if "uses" in s], "the job that can write runs no other code")
        text = writer["steps"][0]["run"]
        self.assertIn("push -q origin rules-live", text)
        self.assertNotIn("force", text)


if __name__ == "__main__":
    unittest.main()
