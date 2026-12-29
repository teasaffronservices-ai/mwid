"""The engines must work for any business, and must not know about any one of them."""
from datetime import date, timedelta
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import heartbeat  # noqa: E402
import own_rules  # noqa: E402
import routines  # noqa: E402
import start  # noqa: E402
import work  # noqa: E402

TODAY = date(2026, 12, 29)


def settled(**changes):
    row = {"status": "applies", "rule": "Hold a permit", "source": "https://example.gov.in/rule",
           "quote": "shall hold a permit", "checked": "2026-12-01", "next_check": "2027-02-01",
           "evidence": "private/permit.pdf"}
    row.update(changes)
    return {"activity": "repairs lifts for housing societies",
            "rules": [dict(row, dimension=key) for key in own_rules.DIMENSIONS]}


class OwnRules(unittest.TestCase):
    def test_any_business_gets_the_same_complete_list(self):
        for activity in ("home tutor for school maths", "exports handmade shoes", "runs a pet boarding house"):
            tasks = own_rules.plan(activity)
            self.assertEqual({t["id"] for t in tasks}, set(own_rules.DIMENSIONS))
            self.assertTrue(all(activity in t["search"] for t in tasks))
        with self.assertRaises(ValueError):
            own_rules.plan("shop")

    def test_settled_pack_is_clear(self):
        self.assertEqual(own_rules.review(settled(), TODAY), ([], []))

    def test_each_gap_holds(self):
        cases = [({"evidence": ""}, "proof is missing"), ({"status": "unknown"}, "not settled"),
                 ({"next_check": "2026-12-28"}, "re-check was due")]
        for change, words in cases:
            with self.subTest(change=change):
                errors, holds = own_rules.review(settled(**change), TODAY)
                self.assertFalse(errors)
                self.assertEqual(len(holds), len(own_rules.DIMENSIONS))
                self.assertIn(words, holds[0])
        pack = settled()
        dropped = pack["rules"].pop()["dimension"]
        self.assertEqual(own_rules.review(pack, TODAY)[1], [f"{dropped}: not researched yet"])

    def test_nothing_found_is_not_an_answer(self):
        errors, _ = own_rules.review(settled(status="not_applicable", source="", quote=""), TODAY)
        self.assertEqual(len(errors), 2 * len(own_rules.DIMENSIONS))
        for change in ({"status": "fine"}, {"source": "http://example.gov.in"}, {"checked": None}):
            self.assertTrue(own_rules.review(settled(**change), TODAY)[0])
        self.assertTrue(own_rules.review(None, TODAY)[0])


class Work(unittest.TestCase):
    def test_request_never_disappears(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "a/work.jsonl"
            first = work.open_request(path, "strategy.pricing", "Check my price list")["id"]
            second = work.open_request(path, "strategy.direction", "Open a second branch abroad")["id"]
            self.assertNotEqual(first, second)
            for state, extra in (("done", {}), ("needs_you", {}), ("not_yet", {"note": "plan"}),
                                 ("lost", {"note": "x"}), ("not_yet", {"note": "plan", "by": "2026-01-01"})):
                with self.assertRaises(ValueError):
                    work.set_state(path, first, state, today=TODAY, **extra)
            work.set_state(path, second, "not_yet", "Visa and lease research", "2027-01-15", today=TODAY)
            self.assertIn("Not possible yet | W0002", work.brief(path, TODAY))
            self.assertTrue(work.brief(path, date(2027, 1, 16)).startswith("Promised date passed | W0002"))
            work.set_state(path, first, "done", "New list saved in drafts")
            self.assertNotIn("W0001", work.brief(path, TODAY))
            self.assertEqual(work.load(path)[first]["request"], "Check my price list")
            with self.assertRaises(ValueError):
                work.open_request(path, "strategy.magic", "x")


class Routines(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "routines.jsonl"
        self.job = ("finance.reporting", "Weekly cash summary")

    def approve(self, count, facts, outcome="approved", outward=False):
        return [routines.seen(self.path, *self.job, outcome, facts, outward, needed=5) for _ in range(count)]

    def accept(self):
        routines.accept(self.path, *self.job, needed=5, confirm=lambda _: self.job[1], terminal=True)

    def test_repeat_then_change(self):
        facts = {"template": "v1", "limit": "0"}
        self.assertEqual(self.approve(5, facts), ["manual"] * 4 + ["propose"])
        self.assertEqual(routines.ask(self.path, *self.job, facts)[0], "ask")
        self.accept()
        self.assertEqual(routines.ask(self.path, *self.job, facts)[0], "auto")
        verdict, reason = routines.ask(self.path, *self.job, {"template": "v2", "limit": "0"})
        self.assertEqual((verdict, "template" in reason), ("ask", True))
        self.assertEqual(routines.ask(self.path, *self.job, facts)[0], "ask")

    def test_edits_and_changed_facts_restart_the_count(self):
        facts = {"template": "v1"}
        self.approve(4, facts)
        self.approve(1, facts, "edited")
        self.assertEqual(self.approve(4, facts)[-1], "manual")
        self.assertEqual(self.approve(1, {"template": "v2"}), ["manual"])

    def test_only_the_founder_accepts_and_outward_work_never_runs_alone(self):
        facts = {"template": "v1"}
        self.approve(5, facts)
        with self.assertRaises(PermissionError):
            routines.accept(self.path, *self.job, needed=5, terminal=False)
        with self.assertRaises(PermissionError):
            routines.accept(self.path, *self.job, needed=5, confirm=lambda _: "yes", terminal=True)
        self.job = ("finance.cash-and-payments", "Pay the rent")
        self.assertEqual(self.approve(6, facts, outward=True)[-1], "manual")
        with self.assertRaises(ValueError):
            self.accept()
        self.assertEqual(routines.ask(self.path, *self.job, facts)[0], "ask")


class Start(unittest.TestCase):
    def test_one_step_switches_on_every_desk_but_grants_no_trust(self):
        config = start.build("ollama", "local-model")
        self.assertEqual(len(config["heartbeat"]["enabled_desks"]), 51)
        self.assertFalse(config["cheap"]["allow_untested_model"])
        with self.assertRaises(heartbeat.ModelConfigurationError):
            heartbeat.require_tested_model(config["cheap"], config["cheap"]["runtime"])
        online = start.build("google", "m", key_env="GEMINI_API_KEY")
        self.assertNotIn("facts_files", online["heartbeat"])
        for bad in ({"provider": "google", "model": "m"}, {"provider": "openai-compatible", "model": "m", "key_env": "K"}):
            with self.assertRaises(ValueError):
                start.build(**bad)

    def test_run_limit_leaves_the_rest_for_the_next_run(self):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            config = start.build("ollama", "local-model", limit=2, trust=True)
            config["heartbeat"]["facts_files"] = {}
            (folder / "models.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")
            calls = []

            def job(kind, item, *_):
                if kind != "desk":
                    return None
                calls.append(item[1])
                return {"draft": "x", "status": "review required", "scope": "generic"}

            argv = ["heartbeat.py", "--models", str(folder / "models.yaml"), "--state-dir", str(folder / "state")]
            with patch.object(heartbeat, "run_job", job), patch.object(heartbeat, "log_pending_draft"), \
                    patch.object(sys, "argv", argv), patch("builtins.print"):
                self.assertEqual(heartbeat.main(), 0)
                self.assertEqual(heartbeat.main(), 0)
            self.assertEqual((len(calls), len(set(calls))), (4, 4))


class Interrupted(unittest.TestCase):
    def test_stopped_run_keeps_finished_drafts(self):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            config = start.build("ollama", "local-model", limit=3, trust=True)
            (folder / "models.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")
            done = []

            def job(kind, item, *_):
                if kind != "desk":
                    return None
                if done:
                    raise KeyboardInterrupt
                done.append(item[1])
                return {"draft": "finished", "status": "review required", "scope": "generic"}

            argv = ["heartbeat.py", "--models", str(folder / "models.yaml"), "--state-dir", str(folder / "state"),
                    "--report", str(folder / "today.json")]
            with patch.object(heartbeat, "run_job", job), patch.object(heartbeat, "log_pending_draft"), \
                    patch.object(sys, "argv", argv), patch("builtins.print"), self.assertRaises(KeyboardInterrupt):
                heartbeat.main()
            self.assertIn("finished", (folder / "today.json").read_text(encoding="utf-8"))


class IncomingItems(unittest.TestCase):
    DESK, TITLE = "content-and-social.community", "Reply to comments and DMs (safe ones auto, rest to founder)"

    def run_once(self, root, config):
        item = (dict(self.meta, playbook=str(ROOT / self.meta["playbook"])), self.TITLE)
        with patch.object(heartbeat, "ROOT", root), patch.object(heartbeat, "log_model_cost"), \
                patch.object(heartbeat, "model_request", return_value="Draft reply") as model:
            return heartbeat.run_job("desk", item, config, root)["status"], model

    def test_no_items_means_no_model_call_and_no_invented_customer(self):
        self.meta = heartbeat.desk_agents()[self.DESK]
        config = start.build("ollama", "local-model", trust=True)
        config["heartbeat"]["facts_files"] = {}
        with TemporaryDirectory() as folder:
            root = Path(folder)
            status, model = self.run_once(root, config)
            self.assertEqual(status, "no input")
            model.assert_not_called()
            (root / "founder/inbox").mkdir(parents=True)
            (root / f"founder/inbox/{self.DESK}.md").write_text("Is it in stock?", encoding="utf-8")
            status, model = self.run_once(root, config)
            self.assertEqual(status, "review required")
            self.assertIn("Is it in stock?", model.call_args[0][1])
            status, model = self.run_once(root, config)
            self.assertEqual(status, "no input")
            model.assert_not_called()
            (root / f"founder/inbox/{self.DESK}.md").write_text("A new question", encoding="utf-8")
            online = start.build("google", "m", key_env="PATH", trust=True)
            with self.assertRaises(heartbeat.ModelConfigurationError):
                self.run_once(root, online)

    def test_listed_tasks_exist(self):
        tasks = yaml.safe_load((ROOT / "heartbeats.yaml").read_text(encoding="utf-8"))
        known = {task for rows in tasks.values() if isinstance(rows, list) for task in rows}
        self.assertEqual(heartbeat.INCOMING - known, set())


class GeneralOnly(unittest.TestCase):
    def test_public_instructions_name_no_single_trade(self):
        """A founder's own trade belongs in private files (DECISIONS.md, 29 Dec 2026)."""
        words = re.compile(r"\b(chai|tea|masala|coffee board|tea board|spices board)\b", re.I)
        folders = [ROOT / name for name in ("playbooks", "org", "rules", "schemas", "legal", "desks")]
        files = [p for f in folders for p in f.rglob("*") if p.suffix in (".md", ".yaml", ".json")]
        files += [ROOT / "tools" / n for n in ("own_rules.py", "work.py", "routines.py", "start.py", "flow.py", "plain.py", "refresh_rules.py", "legal.py", "desk.py", "deskwork.py", "tables.py", "pages.py", "decide.py")]
        files += [ROOT / "mwid.py", ROOT / "onboarding/everyday_words.json", ROOT / "onboarding/rule_scope.json"]
        files += [ROOT / n for n in ("AGENTS.md", "START_HERE.md", "README.md")]
        found = [p.relative_to(ROOT).as_posix() for p in files if words.search(p.read_text(encoding="utf-8"))]
        self.assertEqual(found, [])

    def test_private_files_stay_out_of_git(self):
        for path in ("founder/models.yaml", "founder/brief.md", "memory/tax-and-compliance/own-rules.yaml",
                     "memory/founder-office/work.jsonl", "founder/company.json", "founder/settings.yaml", "founder/data/invoices.csv",
                     "memory/tax-and-compliance/legal.json", "drafts/work/W0001/output.csv", "drafts/legal/nda.md",
                     "memory/tax-and-compliance/rules-today.json", "memory/tax-and-compliance/rule-readings.jsonl", "memory/governance/routines.jsonl"):
            result = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT)
            self.assertEqual(result.returncode, 0, path)


if __name__ == "__main__":
    unittest.main()
