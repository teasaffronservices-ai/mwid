"""Fetch each rule source, run tools/figure_match.py and print what matched.
Read-only: never edits a rule. A human still reads amendments (docs/RULE_RENEWAL.md)."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import subprocess
import sys
import tempfile
from html import unescape
from time import monotonic
from pathlib import Path
import re
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure_match import match_report

ROOT = Path(__file__).resolve().parents[1]


def pdf_text(body, *, page=None, force_ocr=False):
    """Use the text layer when available, otherwise OCR the rendered pages."""
    bounds = ["-f", str(page), "-l", str(page)] if page else []
    try:
        if not force_ocr:
            result = subprocess.run(
                ["pdftotext", "-layout", *bounds, "-", "-"],
                input=body, capture_output=True, timeout=25,
            )
            text = result.stdout.decode("utf-8", "replace")
            if result.returncode == 0 and text.strip():
                return text
        with tempfile.TemporaryDirectory() as directory:
            prefix = Path(directory) / "page"
            subprocess.run(
                ["pdftoppm", *bounds, "-gray", "-scale-to", "1800", "-", str(prefix)],
                input=body, capture_output=True, timeout=60, check=True,
            )
            deadline = monotonic() + 120
            pages = []
            for page in sorted(prefix.parent.glob("page-*.pgm")):
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return ""
                result = subprocess.run(
                    ["tesseract", str(page), "stdout"], capture_output=True,
                    timeout=remaining, check=True,
                )
                pages.append(result.stdout.decode("utf-8", "replace"))
            return "\n\f\n".join(pages)
    except (OSError, subprocess.SubprocessError):
        return ""


def fetch_text(url, *, page=None, force_ocr=False):
    """Return (origin HTTP status, readable text, proxy CONNECT status)."""
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "source"
        proc = subprocess.run(
            ["curl", "-sL", "--connect-timeout", "8", "--speed-limit", "500", "--speed-time", "15", "-m", "60", "-o", str(target), "-w", "%{http_code} %{http_connect}", url],
            capture_output=True, text=True,
        )
        status, proxy_status = map(int, proc.stdout.split()) if proc.stdout.strip() else (0, 0)
        if proc.returncode and status == 200:
            return 0, "", proxy_status  # Cut off part way. Half a page must never look like changed wording.
        if status != 200 or not target.is_file():
            return status, "", proxy_status
        body = target.read_bytes()
    if body.startswith(b"%PDF"):
        return status, pdf_text(body, page=page, force_ocr=force_ocr), proxy_status
    text = re.sub(r'<(script|style).*?</\1>', ' ', body.decode('utf-8', 'replace'), flags=re.S | re.I)
    return status, unescape(re.sub(r'<[^>]+>', ' ', text)), proxy_status


def table_amount(text, row):
    """Extract the wrapped amount at the column offset of a numbered row."""
    lines = iter(text.splitlines())
    for line in lines:
        if not re.match(rf"^ *{row}[.)]? +\S", line):
            continue
        columns = list(re.finditer(r" {2,}(?=\S)", line.rstrip()))
        if not columns:
            return ""
        separator = columns[-1]
        boundary = (separator.start() + separator.end()) // 2
        amount = [line[separator.end():]]
        for continuation in lines:
            if not continuation.strip() or re.match(r"^ *[0-9]+[.)]? +\S", continuation):
                break
            gap = next((gap for gap in re.finditer(r" {2,}(?=\S)", continuation)
                        if gap.start() <= boundary <= gap.end()), None)
            if gap:
                amount.append(continuation[gap.end():])
        return " ".join(amount)
    return ""


def quote_result(rule, status, text):
    quote = rule.get("quote")
    if not isinstance(quote, str) or not quote.strip():
        if rule.get("confirmed_by") in ("builder-read", "person"):
            return "quote_not_recorded"
        return "not_applicable"
    if status != 200 or not text.strip():
        return "source_unreadable"
    normalized = " ".join(quote.casefold().split())
    locator = rule.get("locator", "").casefold()
    row = re.search(r"\btable row ([1-9][0-9]*)\b", locator)
    for page in text.split("\f"):
        if "amount column" not in locator or row is None:
            if normalized in " ".join(page.casefold().split()):
                return "found"
            continue
        tokens = re.findall(r"\w+", normalized)
        words = re.findall(r"\w+", table_amount(page, row[1]).casefold())
        expected = Counter(tokens)
        if tokens and any(Counter(words[i:i + len(tokens)]) == expected
                          for i in range(len(words) - len(tokens) + 1)):
            return "found"
    return "missing"


def extraction_scope(rule):
    locator = rule.get("locator", "")
    page = re.search(r"\bPDF page ([1-9][0-9]*)\b", locator, flags=re.I)
    if page and "image transcription" in locator.casefold():
        return int(page[1]), True
    if page and "amount column" in locator.casefold():
        return int(page[1]), False
    return None, False


def main(root=ROOT, fetch=fetch_text):
    from concurrent.futures import ThreadPoolExecutor
    rules = [(path.name, rule) for path in sorted((root / 'rules/india').glob('*.yaml'))
             for rule in yaml.safe_load(path.read_text())]
    def fetch_key(rule):
        page, force_ocr = extraction_scope(rule)
        return rule["source"], page, force_ocr

    def read_source(key):
        url, page, force_ocr = key
        if fetch is fetch_text:
            return fetch(url, page=page, force_ocr=force_ocr)
        status, text = fetch(url)
        return status, text, 0

    sources = list(dict.fromkeys(fetch_key(rule) for _, rule in rules))
    with ThreadPoolExecutor(8) as pool:
        fetched = dict(zip(sources, pool.map(read_source, sources)))
    report = []
    for name, rule in rules:
        key = fetch_key(rule)
        status, text, proxy_status = fetched[key]
        force_ocr = key[2]
        matched, missing = match_report(rule['value'], text) if text else ([], [])
        quote_status = quote_result(rule, status, text)
        if quote_status == "found" and missing:
            matched, missing = match_report(rule["value"], text + "\n" + rule["quote"])
        reason = None
        if quote_status == "source_unreadable":
            if status == 0 and proxy_status >= 400:
                reason = "proxy_connect_failed"
            else:
                reason = "extraction_failed" if status == 200 else "source_unavailable"
        elif quote_status == "missing":
            reason = "ocr_low_confidence" if force_ocr else "not_in_text"
        report.append({'file': name, 'rule': rule['rule'], 'http': status, 'matched': matched, 'missing': missing,
                       'quote_status': quote_status, 'quote_reason': reason, 'proxy_connect_http': proxy_status})
    return report


def runbook_rows(report, root=ROOT):
    """Markdown rows for docs/RULE_RENEWAL.md: every rule without confirmed_by, with the HTTP status from this run.
    Paste the output over the table; never type the HTTP column by hand."""
    rules = {(path.name, r['rule']): r for path in sorted((root / 'rules/india').glob('*.yaml'))
             for r in yaml.safe_load(path.read_text())}
    rows = []
    for item in report:
        rule = rules[(item['file'], item['rule'])]
        if rule.get('confirmed_by'):
            continue
        s = item['http']
        if s == 200:
            why = '200 but not confirmed; read the source and the amendments by hand'
        elif s == 404:
            why = '404, source moved; find a current official source'
        else:
            why = 'no HTTP 200 from the cloud runner (%s); open from a machine with open internet' % (s or 'no response')
        rows.append('| %s | %s | %s | %s | %s |' % (item['file'], item['rule'], s, why, rule['source']))
    return rows


def check_saved_pdf(rule_name, path):
    rules = [rule for source in sorted((ROOT / "rules/india").glob("*.yaml"))
             for rule in yaml.safe_load(source.read_text(encoding="utf-8"))
             if rule["rule"] == rule_name]
    if len(rules) != 1 or not rules[0].get("quote"):
        raise ValueError("Select one rule with a recorded quote by its exact name.")
    rule = rules[0]
    body = path.read_bytes()
    if not body.startswith(b"%PDF-"):
        raise ValueError("The supplied file is not a PDF.")
    page, force_ocr = extraction_scope(rule)
    text = pdf_text(body, page=page, force_ocr=force_ocr)
    status = quote_result(rule, 200, text)
    reason = None
    if not text.strip():
        reason = "extraction_failed"
    elif status == "missing":
        reason = "ocr_low_confidence" if force_ocr else "not_in_text"
    return {
        "rule": rule_name,
        "expected_source": rule["source"],
        "pdf_sha256": sha256(body).hexdigest(),
        "quote_status": status,
        "quote_reason": reason,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--runbook", action="store_true")
    mode.add_argument("--saved-pdf", nargs=2, metavar=("RULE", "PDF"))
    args = parser.parse_args()
    if args.saved_pdf:
        name, path = args.saved_pdf
        try:
            result = check_saved_pdf(name, Path(path))
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        json.dump(result, sys.stdout, indent=1)
        print()
        sys.exit(0 if result["quote_status"] == "found" else 1)
    report = main()
    if args.runbook:
        print('\n'.join(runbook_rows(report)))
    else:
        json.dump(report, sys.stdout, indent=1)
