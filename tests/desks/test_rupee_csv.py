import csv
import io
import random
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"tools"))
import daybook as db
import rupee_csv as rc


def table(rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=rc.COLUMNS)
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def invoice():
    return [dict(id="A",type="order",amount="100",status="fulfilled",date="09/12/2026"),
            dict(id="B",type="invoice",amount="100",taxable="95",tax="5",status="issued",
                 link_type="order",link_id="A",date="2026-12-10"),
            dict(id="C",type="upi",amount="100",status="posted",reference="x1",
                 link_type="invoice",link_id="B",date="11/12/2026")]


class Import(unittest.TestCase):
    def test_rupees(self):
        for v in ["₹1,23,456.78","INR 123456.78","123,456.78"]:
            self.assertEqual(rc.paise(v),12345678)
        for v in ["1.999","1e3","-3","2,30","0.2.3","=A1","₹","12,34,5678","NaN","1,00,000,000"]:
            with self.assertRaises(ValueError):
                rc.paise(v)
        self.assertEqual(db.money(-1),"-₹0.01")
        self.assertEqual(db.money(123456789),"₹12,34,567.89")

    def test_samples(self):
        for model,term in zip(db.MODELS,["Short by ₹50.00","Reported payout ₹2,500.00","Resolve revision terms"]):
            txt=(db.ROOT/"docs/daybook"/(model+".csv")).read_text()
            result=db.review(rc.read("\ufeff"+txt,model))
            self.assertIn(term,db.render(result))
            self.assertFalse(result["actions"])
            self.assertFalse(result["lines"][0]["matched"])
        self.assertIsNone(result["lines"][0]["observed"])

    def test_malformed(self):
        source=table(invoice())
        for text in [source.replace("id,type","id,id"),source.replace("id,type","id,name"),
                     source.replace("2026-12-10","31/02/2026"),source.replace("upi","cash"),
                     source.replace("x1",""),source.replace("order,A","invoice,A"),source+"bad,row",
                     source.replace("100","=cmd"),source.replace("A,order","=1,order")]:
            with self.assertRaises(ValueError):
                db.review(rc.read(text,"food-d2c"))

    def test_fresh_amounts(self):
        rng=random.Random(215)
        for model in db.MODELS:
            for _ in range(100):
                expected=rng.randint(1000,100000000)
                a,b,c=invoice()
                del b["taxable"],b["tax"]
                a["amount"]=b["amount"]="%d.%02d"%divmod(expected,100)
                for delta,phrase in [(0,None),(1,"Excess of ₹0.01"),(-1,"Short by ₹0.01")]:
                    c["amount"]="%d.%02d"%divmod(expected+delta,100)
                    report=db.review(rc.read(table([c,b,a]),model))
                    self.assertEqual(report["lines"][0]["matched"],delta==0)
                    self.assertIn("Obtain tax breakdown",db.render(report))
                    if phrase:
                        self.assertIn(phrase,db.render(report))

    def test_settlement(self):
        rows=list(csv.DictReader((db.ROOT/"docs/daybook/marketplace-reseller.csv").read_text().splitlines()))
        rows[0]["bank"]=rows[1]["amount"]="2550"
        for status,matched in [("verified",True),("pending",False),("",False)]:
            rows[0]["status"]=status
            result=db.review(rc.read(table(rows),"marketplace-reseller"))
            self.assertEqual(result["lines"][0]["matched"],matched)


def check(model,case):
    def run(self):
        a,b,c=invoice()
        rows=[a,b,c]
        if case=="bank": c["type"]="bank"
        if case=="missing": rows.pop()
        if case=="duplicate": rows.append(dict(c,id="D",reference="X1",type="bank"))
        if case=="screenshot": c["status"]="screenshot"
        if case=="unlinked": c["link_id"]="missing"
        if case=="miskeyed": a["amount"]="1000"
        if case=="split": rows.append(dict(c,id="D",reference="x2"))
        if case=="draft": b["status"]="draft"
        if case=="cancelled": a["status"]="cancelled"
        if case=="reissued": rows.append(dict(b,id="E"))
        if case=="tax_error": b["tax"]="7"
        if case=="duplicate":
            with self.assertRaises(ValueError):
                db.review(rc.read(table(rows),model))
            return
        report=db.review(rc.read(table(rows),model))
        self.assertEqual(report["actions"],[])
        self.assertEqual(sum(x["matched"] for x in report["lines"]),int(case in ("upi","bank")))
        self.assertEqual(bool(report["gaps"]),case not in ("upi","bank"))
    return run


for model in db.MODELS:
    for case in "upi bank missing duplicate screenshot unlinked miskeyed split draft cancelled reissued tax_error".split():
        setattr(Import,"test_"+model.replace("-","_")+"_"+case,check(model,case))
