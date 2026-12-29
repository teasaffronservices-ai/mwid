"""What a founder really types: other languages, spelling mistakes, vague words, changed plans, damaged files."""
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import deskwork  # noqa: E402
import flow  # noqa: E402
import legal  # noqa: E402
import mwid  # noqa: E402
import plain  # noqa: E402
import tables  # noqa: E402

DATA = legal.load()
TODAY = date(2026, 12, 29)


class Words(unittest.TestCase):
    def test_hindi_and_spelling_mistakes_reach_the_right_desk(self):
        for said, desk in (("customer paise nahi de raha", "finance.cash-and-payments"),
                           ("file my gst retrun", "tax-and-compliance.gst"),
                           ("kal instagram pe kya post karu", "content-and-social.publishing")):
            with self.subTest(said):
                self.assertIn(desk, list(flow.ranking(said))[:flow.SHORTLIST])

    def test_a_short_or_unknown_word_is_never_guessed(self):
        self.assertIsNone(plain.nearest("tex", {"tax"}))
        self.assertIsNone(plain.nearest("zzzzzzzz", {"salary"}))
        self.assertEqual(plain.nearest("resturant", {"restaurant", "retail"}), "restaurant")

    def test_a_stray_word_opens_no_desk(self):
        self.assertEqual(flow.start(Path("unused.json"), "zzz qqq"), (None, []))

    def test_everyday_descriptions_find_the_kind(self):
        for said, kind in (("dukaan for joote", "footwear"), ("we do house wiring, I am an electrician", "electrical_work"),
                           ("I am a roadside hawker with a cart", "street_vendor"), ("I run a resturant", "restaurant")):
            with self.subTest(said):
                self.assertIn(kind, legal.suggest(said, DATA["kinds"]))


class Places(unittest.TestCase):
    def test_a_state_is_read_from_a_city_or_a_misspelling_and_never_invented(self):
        self.assertEqual(mwid.places("Pune and jammu and kashmir"), "Maharashtra, Jammu and Kashmir")
        self.assertEqual(mwid.places("maharastra"), "Maharashtra")
        with self.assertRaises(ValueError):
            mwid.places("atlantis")


class Changes(unittest.TestCase):
    def test_a_planned_closure_drops_no_duty(self):
        state = legal.blank()
        legal.set_fact(DATA, state, "premises", "yes")
        with self.assertRaisesRegex(ValueError, "really ended"):
            legal.set_fact(DATA, state, "premises", "no")
        with self.assertRaisesRegex(ValueError, "future"):
            legal.set_fact(DATA, state, "premises", "no", ended="2027-03-31", today=TODAY)
        self.assertIs(state["facts"]["premises"], True)
        legal.set_fact(DATA, state, "premises", "no", ended="2026-12-01", today=TODAY)
        self.assertEqual((state["facts"]["premises"], state["ended"]["premises"]), (False, "2026-12-01"))

    def test_a_mistaken_yes_can_be_corrected(self):
        state = legal.blank()
        legal.set_fact(DATA, state, "premises", "yes")
        legal.set_fact(DATA, state, "premises", "no", mistake=True)
        self.assertIs(state["facts"]["premises"], False)


class Damage(unittest.TestCase):
    def test_a_damaged_file_is_explained_and_left_alone(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "a folder with spaces é" / "company.json"
            path.parent.mkdir()
            path.write_text('{"name": "x', encoding="utf-8")
            out = io.StringIO()
            with patch.object(mwid, "COMPANY", path), redirect_stdout(out), redirect_stderr(out):
                code = mwid.main(["ask", "file my GST return"])
            self.assertTrue(code)
            self.assertIn("damaged", out.getvalue())
            self.assertNotIn("Traceback", out.getvalue())
            self.assertEqual(path.read_text(encoding="utf-8"), '{"name": "x')

    def test_a_damaged_legal_file_is_explained(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "legal.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "damaged"):
                legal.load_state(path)


class Spreadsheets(unittest.TestCase):
    HEAD = "id,date,invoice,amount,mode,ref"

    def load(self, text, encoding="utf-8"):
        with TemporaryDirectory() as folder:
            (Path(folder) / "receipts.csv").write_bytes(text.encode(encoding))
            return tables.load("receipts", Path(folder))

    def test_a_table_saved_by_excel_in_india_is_read(self):
        rows, problems = self.load("ID; Date ;Invoice;AMOUNT;Mode;Ref\r\nR1;31-10-2026;;Rs 1,18,000/-;upi;\r\nR2;05-11-2026;;\u20b950;cash;\r\n;;;;;\r\n", "utf-8-sig")
        self.assertEqual(problems, [])
        self.assertEqual([(str(r["date"]), str(r["amount"])) for r in rows], [("2026-10-31", "118000.00"), ("2026-11-05", "50.00")])

    def test_a_date_that_can_be_read_2_ways_is_refused(self):
        self.assertIn("which number is the day", self.load(self.HEAD + "\nR1,05/11/2026,,10,upi,\n")[1][0])
        self.assertTrue(self.load(self.HEAD + "\nR1,10/31/2026,,10,upi,\nR2,31/10/2026,,10,upi,\n")[1])

    def test_wrong_encoding_and_double_headings_are_explained(self):
        self.assertIn("CSV UTF-8", self.load(self.HEAD + "\nR1,2026-10-31,,10,upi,Jos\u00e9\n", "cp1252")[1][0])
        self.assertIn("used twice", self.load("id,date,Date,invoice,amount,mode\n")[1][0])

    def test_an_empty_table_is_never_good_news(self):
        rows, problems = deskwork.run("receivables", {"invoices": [], "receipts": [], "credit_notes": []}, TODAY, {})
        self.assertEqual((rows, len(problems)), ([], 2))


class Honest(unittest.TestCase):
    def test_no_internet_is_said_out_loud(self):
        out = io.StringIO()
        row = {"rule": "Books", "hold": True, "page": "unread", "why": "x", "source": "https://a.gov.in", "note": ""}
        company = {"doing": "tailoring", "stage": "idea", "answers": {}, "facts": {}}
        nothing = (None, None, 0, [row], [])
        with patch.object(mwid, "next_steps", return_value=nothing), redirect_stdout(out):
            mwid.show(company, {"date": "2026-12-29", "rules": [row]})
        self.assertIn("NO PAGE OPENED", out.getvalue())

    def test_a_page_cut_off_part_way_is_not_a_page(self):
        import rule_figures

        def cut(command, **_):
            Path(command[command.index("-o") + 1]).write_text("half a page " * 50, encoding="utf-8")
            return SimpleNamespace(stdout="200 0", returncode=28)
        with patch.object(rule_figures.subprocess, "run", cut):
            self.assertEqual(rule_figures.fetch_text("https://a.gov.in")[:2], (0, ""))

    def test_a_duty_nobody_read_says_so(self):
        unread = {k: v for k, v in DATA["duties"][0].items() if k not in ("quote", "seen")}
        for row in [*DATA["duties"], dict(unread, id="unread")]:
            out = io.StringIO()
            with redirect_stdout(out):
                legal.show_duty(DATA, row, {})
            with self.subTest(row["id"]):
                self.assertEqual("NOT READ YET" in out.getvalue(), not row.get("quote") and not row.get("practice"))


if __name__ == "__main__":
    unittest.main()
