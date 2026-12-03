"""tools/figure_match.py: word numbers, lakh and crore forms, no match inside longer numbers."""
from pathlib import Path
from hashlib import sha256
from subprocess import CompletedProcess
from unittest.mock import patch
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from figure_match import match_report, word_numbers
import rule_figures


class FigureMatchTests(unittest.TestCase):
    def test_saved_delhi_pdf_checks_cited_page_and_hash(self):
        body = b"%PDF-synthetic"
        quote = (
            "The Cantonment Board is imposing Profession Tax on various Trades whereas\n"
            "adjoining Municipalities are not levying Profession Tax on Trades."
        )
        with patch.object(Path, "read_bytes", return_value=body), patch.object(
            rule_figures, "pdf_text", return_value=quote,
        ) as extract:
            report = rule_figures.check_saved_pdf(
                "Delhi profession tax local-body screening", Path("saved.pdf"),
            )
        extract.assert_called_once_with(body, page=87, force_ocr=True)
        self.assertEqual(report["quote_status"], "found")
        self.assertEqual(report["pdf_sha256"], sha256(body).hexdigest())

    def test_proxy_denial_is_distinct_from_origin_response(self):
        response = CompletedProcess([], 56, stdout="000 403")
        with patch.object(rule_figures.subprocess, "run", return_value=response):
            report = rule_figures.main()
        entry = next(row for row in report if row["rule"] == "GSTR-3B late fee caps")
        self.assertEqual(entry["http"], 0)
        self.assertEqual(entry["proxy_connect_http"], 403)
        self.assertEqual(entry["quote_status"], "source_unreadable")
        self.assertEqual(entry["quote_reason"], "proxy_connect_failed")

    def test_digits(self):
        self.assertEqual(match_report("INR 40 lakh", "up to Rs. 40 lakhs"), ([4000000.0], []))
        self.assertEqual(match_report("18%", "interest at 18 per cent")[1], [])

    def test_word_numbers_and_joined_tens(self):
        self.assertIn(75.0, word_numbers("seventyfive lakh rupees".split()[0]))
        self.assertEqual(match_report("INR 75 lakh", "seventyfive lakh rupees")[1], [])
        self.assertEqual(match_report("INR 25 per day", "twenty-five rupees per day")[1], [])
        self.assertEqual(match_report("INR 250", "in excess of two hundred and fifty rupees")[1], [])

    def test_crore_and_lakh_forms_agree(self):
        for text in ("one crore and fifty lakh rupees", "Rs. 1,50,00,000", "1.5 crore", "15000000"):
            with self.subTest(text=text):
                self.assertEqual(match_report("INR 1.5 crore", text)[1], [])

    def test_no_match_inside_longer_number(self):
        self.assertEqual(match_report("75", "the Act of 1975 and 2075")[0], [])
        self.assertEqual(match_report("75", "the Act of 1975")[1], [75.0])
        self.assertEqual(match_report("1.5", "version 11.52")[1], [1.5])

    def test_missing_figure_reported(self):
        matched, missing = match_report("INR 40 lakh and INR 20 lakh", "turnover of 40 lakh")
        self.assertEqual((matched, missing), ([4000000.0], [2000000.0]))

    def test_report_runs_offline_with_injected_fetch(self):
        root = Path(__file__).resolve().parents[2]
        report = rule_figures.main(root, fetch=lambda url: (403, ""))
        self.assertTrue(report and all(r["http"] == 403 and not r["matched"] for r in report))

    def test_quote_reports_found_missing_and_unreadable(self):
        rule = {"quote": "The Official Sentence"}
        self.assertEqual(rule_figures.quote_result(rule, 200, "the OFFICIAL\n sentence"), "found")
        self.assertEqual(rule_figures.quote_result(rule, 200, "The Official\fSentence"), "missing")
        self.assertEqual(rule_figures.quote_result(rule, 403, ""), "source_unreadable")

    def test_scanned_pdf_invokes_ocr(self):
        def run(args, **kwargs):
            if args[0] == "pdftotext":
                return CompletedProcess(args, 0, b"\f")
            if args[0] == "pdftoppm":
                Path(args[-1] + "-01.pgm").touch()
                return CompletedProcess(args, 0, b"")
            self.assertEqual(args[0], "tesseract")
            self.assertEqual(Path(args[1]).name, "page-01.pgm")
            return CompletedProcess(args, 0, b"A scanned sentence.")
        with patch.object(rule_figures.subprocess, "run", side_effect=run):
            text = rule_figures.pdf_text(b"%PDF synthetic")
        self.assertEqual(rule_figures.quote_result({"quote": "A scanned sentence."}, 200, text), "found")

    def test_wrapped_table_amount_matches_with_reordered_words(self):
        rule = {"quote": "Two thousand and five hundred rupees",
                "locator": "PDF page 3, table row 3, Amount column"}
        layout = ("3. Taxpayers with aggregate turnover     Two thousand and\n"
                  "   above the preceding limit            hundred five\n"
                  "                                        rupees")
        self.assertEqual(rule_figures.quote_result(rule, 200, layout), "found")
        self.assertEqual(rule_figures.quote_result(rule, 200, layout.replace("five", "six")), "missing")
        shifted = layout.replace("3.", "2.") + "\n3. Other taxpayers                      Six hundred rupees"
        self.assertEqual(rule_figures.quote_result(rule, 200, shifted), "missing")
        elsewhere = "Two thousand and five hundred rupees\n" + shifted
        self.assertEqual(rule_figures.quote_result(rule, 200, elsewhere), "missing")
        self.assertEqual(rule_figures.extraction_scope(rule), (3, False))

    def test_image_transcription_renders_only_cited_page(self):
        rule = {"quote": "The Cantonment Board is imposing Profession Tax on various Trades.",
                "locator": "PDF page 87, Delhi section 3(b), image transcription"}
        page, force_ocr = rule_figures.extraction_scope(rule)

        def run(args, **kwargs):
            if args[0] == "pdftoppm":
                self.assertEqual(args[1:5], ["-f", "87", "-l", "87"])
                Path(args[-1] + "-087.pgm").touch()
                return CompletedProcess(args, 0, b"")
            self.assertEqual(args[0], "tesseract")
            return CompletedProcess(args, 0, rule["quote"].encode())

        with patch.object(rule_figures.subprocess, "run", side_effect=run):
            text = rule_figures.pdf_text(b"%PDF synthetic", page=page, force_ocr=force_ocr)
        self.assertEqual(rule_figures.quote_result(rule, 200, text), "found")

    def test_runbook_rows_use_the_run_http_status_and_skip_confirmed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "rules/india").mkdir(parents=True)
            (Path(d) / "rules/india/x.yaml").write_text(
                "- {rule: A, value: v, source: 'https://a.gov.in/1', checked: '2026-01-01', next_check: '2026-12-01'}\n"
                "- {rule: B, value: v, source: 'https://b.gov.in/1', checked: '2026-01-01', next_check: '2026-12-01', confirmed_by: person}\n"
                "- {rule: C, value: v, source: 'https://c.gov.in/1', checked: '2026-01-01', next_check: '2026-12-01'}\n")
            report = rule_figures.main(Path(d), fetch=lambda url: (404 if 'a.gov' in url else 200, 'x'))
            rows = rule_figures.runbook_rows(report, Path(d))
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[0].startswith('| x.yaml | A | 404 |'))
        self.assertTrue(rows[1].startswith('| x.yaml | C | 200 |'))

    def test_each_source_gets_its_own_text(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "rules/india").mkdir(parents=True)
            (Path(d) / "rules/india/x.yaml").write_text(
                "- rule: A\n  value: INR 111\n  source: https://a.example/111\n"
                "- rule: B\n  value: INR 222\n  source: https://b.example/222\n"
                "- rule: C\n  value: INR 333\n  source: https://a.example/111\n")
            report = {r["rule"]: r for r in rule_figures.main(Path(d), fetch=lambda url: (200, url))}
        self.assertEqual(report["A"]["matched"], [111.0])
        self.assertEqual(report["B"]["matched"], [222.0])
        self.assertEqual((report["C"]["matched"], report["C"]["missing"]), ([], [333.0]))


if __name__ == "__main__":
    unittest.main()
