"""Private reconciliation workpapers. Reads normalized JSON, never contacts a provider."""
from collections import defaultdict
from datetime import date
from pathlib import Path
if __package__:
    from . import rupee_csv
else:
    import rupee_csv
import argparse
import json
import os
import re

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "food-d2c": "Check batch date, expiry, remaining units and food approval before dispatch.",
    "marketplace-reseller": "Match payout, commission and return references. Keep returned goods separate.",
    "service-freelancer": "Check signed scope, revisions, acceptance and withholding records before handover.",
}


def amount(row, field="amount_paise"):
    value = row.get(field)
    if type(value) is not int or value < 0:
        raise ValueError(field)
    return value


def identifier(key):
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", key):
        raise ValueError("invalid reference")
    return key


def review(data):
    model = data["id"]
    if model not in MODELS or not isinstance(data["records"], list):
        raise ValueError("unknown model or records")
    rows, credits, billed = {}, defaultdict(list), defaultdict(list)
    gaps, lines = [], []
    for r in data["records"]:
        if not isinstance(r, dict) or not isinstance(r.get("links"), dict):
            raise ValueError("expected linked record")
        if data.get("synthetic") is not True:
            status = str(r.get("status", "")).casefold()
            if "fixture" in status or "synthetic" in status:
                raise ValueError("demo status in private import")
        key = identifier(r["id"])
        if key in rows:
            raise ValueError("duplicate ID " + key)
        rows[key] = r
        identifier(r["type"])
        date.fromisoformat(r["date"])
        for target in r["links"].values():
            identifier(target)
    references = set()
    for key, r in rows.items():
        kind, links = r["type"], r["links"]
        if kind in ("bank", "upi"):
            if data.get("synthetic") is not True and "reference" not in r:
                raise ValueError("missing payment reference")
            ref = identifier(r.get("reference", key)).casefold()
            if ref in references:
                raise ValueError("reused payment reference")
            references.add(ref)
            if len(links) != 1 or not set(links) <= {"invoice","settlement"}:
                gaps.append((key, "Locate a single invoice or settlement reference"))
                continue
            relation, target = next(iter(links.items()))
            expected = ("invoice","gst_invoice") if relation == "invoice" else ("settlement",)
            if rows.get(target, {}).get("type") not in expected:
                gaps.append((key, "Resolve unlinked credit"))
                continue
            credits[target].append(r)
        elif kind in ("gst_invoice","invoice"):
            billed[links.get("order")].append(key)
        elif kind == "return":
            gaps.append((key, "Verify rework scope" if model == "service-freelancer" else "Check return and quarantine"))
        elif kind == "project" and r.get("revision_terms") == "disputed":
            gaps.append((key, "Resolve revision terms before handover"))
        elif kind in ("tax_records","registrations"):
            gaps.append((key, "Confirm current evidence with accountant"))
    for key, r in sorted(rows.items()):
        kind = r["type"]
        if kind == "order" and key not in billed:
            gaps.append((key, "Locate invoice or explain open order"))
        if kind not in ("invoice", "gst_invoice", "settlement"):
            continue
        reasons = []
        expected = observed = stated = None
        try:
            if kind == "settlement":
                expected = amount(r,"gross_paise") - sum(amount(r,k) for k in
                    ("refund_paise","fee_paise","withholding_paise"))
                stated = amount(r,"bank_paise")
                if expected != stated and expected >= 0:
                    reasons.append("Reported payout " + money(stated) + " differs from expected " +
                                   money(expected) + " by " + money(abs(expected-stated)) +
                                   ". Confirm posting independently")
                if expected < 0 or expected != stated or r.get("return_adjustment") == "unverified":
                    reasons.append("Verify deductions and payout")
            else:
                expected = amount(r)
                order = r["links"].get("order")
                source = rows.get(order,{})
                if (len(billed[order]) != 1 or source.get("type") != "order" or
                        source.get("status") not in ("fulfilled_fixture","fulfilled") or
                        amount(source) != expected):
                    reasons.append("Match one fulfilled order and amount")
                if r.get("status") not in ("issued","synthetic_tax_breakdown","synthetic_tax_unverified"):
                    reasons.append("Check invoice status")
                if r.get("tax_paise") is None or r.get("status") == "synthetic_tax_unverified":
                    gaps.append((key,"Obtain tax breakdown"))
                elif amount(r,"tax_paise") + amount(r,"taxable_paise") != expected:
                    reasons.append("Check tax arithmetic")
        except ValueError:
            reasons.append("Obtain complete nonnegative integer paise fields")
        payments = credits[key]
        if len(payments) != 1:
            reasons.append("Check missing, split or duplicate credit")
        else:
            p = payments[0]
            if p.get("status") in ("posted","synthetic_credit") and (kind != "settlement" or p["type"]=="bank"):
                observed = amount(p)
            if (p.get("status") not in ("posted","synthetic_credit") or amount(p) != expected
                    or expected == 0 or (kind == "settlement" and p["type"] != "bank")):
                reasons.append("Verify posted amount and channel against statement")
        if (observed is not None and expected is not None and expected >= 0
                and observed != expected and observed != stated):
            delta = expected - observed
            reasons.append(("Short by " if delta > 0 else "Excess of ") + money(abs(delta)) +
                           " against expected amount. Check source statement before follow-up")
        gaps.extend((key,x) for x in reasons)
        lines.append(dict(id=key, kind=kind, expected=expected, observed=observed,
                          credits=sorted(x["id"] for x in payments), matched=not reasons))
    if not lines:
        gaps.append(("records","Request invoices and payment export"))
    return dict(model=model, lines=lines, gaps=sorted(gaps), actions=[])


def money(v):
    if v is None:
        return "unknown"
    digits=str(abs(v)//100)
    groups=[digits[-3:]]
    digits=digits[:-3]
    while digits:
        groups.append(digits[-2:])
        digits=digits[:-2]
    return ("-" if v < 0 else "")+"₹"+",".join(reversed(groups))+f".{abs(v)%100:02}"


def render(report, brief=False):
    lines = report["lines"]
    out = ["# Private reconciliation draft", MODELS[report["model"]],
           "Arithmetic matches only. No filing, release, revenue or payment confirmation."]
    for group, kinds in [("Invoice", ("invoice","gst_invoice")), ("Settlement", ("settlement",))]:
        selected = [x for x in lines if x["kind"] in kinds and x["matched"]]
        out.append(f"{group} matches {len(selected)} · {money(sum(x['expected'] for x in selected))}")
    out.extend(["", "## Exceptions for owner review"])
    out.extend(f"- {key} | {reason}" for key,reason in report["gaps"])
    if not brief:
        out.extend(["", "## Statement cross-check", "Record | Expected | Posted | Credit records | Result", "---|---|---|---|---"])
        for x in lines:
            out.append(" | ".join([x["id"],money(x["expected"]),money(x["observed"]),", ".join(x["credits"]) or "missing",
                                   "matched" if x["matched"] else "review"]))
    return "\n".join(out)+"\n"


def yes(question):
    try:
        return input(question+" [yes/no] ").strip().lower() in ("y","yes","haan","हाँ","हो")
    except EOFError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", choices=MODELS)
    source.add_argument("--file", type=Path)
    parser.add_argument("--model", choices=MODELS, help="Required for rupee CSV input only")
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    path = (ROOT/"tests/businesses"/args.demo/"fixture.json") if args.demo else args.file.resolve()
    is_csv = path.suffix.lower()==".csv"
    if is_csv != bool(args.model):
        parser.error("supply --model only with a CSV file")
    if not args.demo and not yes(f"Read only {path} locally and show reference IDs and totals?"):
        return
    if not path.is_file() or path.stat().st_size > 8000000:
        raise ValueError("expected a regular data file under 8 MB")
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate field")
        return obj
    text=path.read_text(encoding="utf-8-sig")
    if is_csv:
        try:
            data=rupee_csv.read(text,args.model)
        except ValueError as exc:
            raise SystemExit(f"Stopped at {exc}. Check headings, dates, links and rupee columns.") from exc
    else:
        data = json.loads(text, object_pairs_hook=unique)
    if not args.demo and (data.get("synthetic") is not False or any(
            "synthetic" in str(r.get("status")) or "fixture" in str(r.get("status")) for r in data["records"])):
        raise ValueError("live input must explicitly exclude synthetic records")
    report = review(data)
    content = render(report)
    print(render(report, brief=True))
    if args.save:
        dst = args.save.resolve()
        if ROOT in dst.parents or dst.suffix != ".md":
            raise ValueError("choose a new private .md outside the checkout")
        if yes(f"Create {dst} with statement references and amounts?"):
            with os.fdopen(os.open(dst,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"w",encoding="utf-8") as f:
                f.write(content)
    else:
        print(content.partition("## Statement cross-check")[2])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, AttributeError):
        raise SystemExit("Stopped. Check file permissions, unique IDs, dates, record links and amounts. No action approved.")
