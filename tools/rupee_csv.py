"""Read the private daybook exchange format. No network or spreadsheet execution."""
import csv
from datetime import datetime
from io import StringIO
import re

MONEY = ("amount","gross","refund","fee","withholding","bank","taxable","tax")
COLUMNS = ("id","type","date","status","link_type","link_id","reference",*MONEY)
KINDS = {
    "order": {"amount"}, "invoice": {"amount","taxable","tax"},
    "settlement": {"gross","refund","fee","withholding","bank"},
    "upi": {"amount"}, "bank": {"amount"}, "return": set(), "project": set()
}


def paise(text):
    value = re.sub(r"^(?:₹|INR)\s*", "", text.strip(), flags=re.I)
    if not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3})(?:\.[0-9]{1,2})?",value):
        raise ValueError("invalid rupees")
    whole,_,frac = value.replace(",","").partition(".")
    return int(whole)*100+int(frac.ljust(2,"0"))


def read(text,model):
    rows=[]
    it=csv.reader(StringIO(text.lstrip("\ufeff"),newline=""),strict=True)
    try:
        header=[v.strip().lower() for v in next(it)]
        if len(set(header))!=len(header) or set(header)!=set(COLUMNS):
            raise ValueError("use the exact template headings")
        for fields in it:
            if not fields:
                continue
            if len(fields)!=len(header):
                raise ValueError("wrong column count")
            r=dict(zip(header,(v.strip() for v in fields)))
            k=r["type"].lower()
            if k not in KINDS or not r["id"]:
                raise ValueError("record type or ID")
            stamp=r["date"]
            dt=datetime.strptime(stamp,"%d/%m/%Y" if "/" in stamp else "%Y-%m-%d")
            links={}
            if r["link_type"] or r["link_id"]:
                if not r["link_id"] or r["link_type"] not in {
                    "invoice":{"order"},"return":{"order"},"upi":{"invoice"},
                    "bank":{"invoice","settlement"}}.get(k,set()):
                    raise ValueError("incorrect link")
                links[r["link_type"]]=r["link_id"]
            item=dict(id=r["id"],type=k,date=dt.date().isoformat(),links=links,status=r["status"].lower())
            if k in ("bank","upi"):
                if not r["reference"]:
                    raise ValueError("missing credit reference")
                item["reference"]=r["reference"].upper()
            elif r["reference"]:
                raise ValueError("unexpected credit reference")
            if k=="project":
                item["revision_terms"]=item["status"]
            if k=="settlement" and item["status"]!="verified":
                item["return_adjustment"]="unverified"
            for name in MONEY:
                if r[name]:
                    if name not in KINDS[k]:
                        raise ValueError("unexpected money column")
                    item[name+"_paise"]=paise(r[name])
            if k in ("bank","upi","order","invoice") and "amount_paise" not in item:
                raise ValueError("missing amount")
            if ("taxable_paise" in item)!=("tax_paise" in item):
                raise ValueError("supply taxable and tax together")
            rows.append(item)
    except (csv.Error,ValueError,StopIteration) as exc:
        raise ValueError(f"CSV line {it.line_num}") from exc
    return dict(id=model,synthetic=False,records=rows)
