import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"tools"))
import daybook as db


def sample(model):
    return json.loads((db.ROOT/"tests/businesses"/model/"fixture.json").read_text())


def linked(model):
    return {"id":model,"synthetic":False,"records":[
        dict(id="O",type="order",status="fulfilled",amount_paise=10250,links={},date="2026-01-01"),
        dict(id="I",type="invoice",status="issued",amount_paise=10250,tax_paise=250,
             taxable_paise=10000,links={"order":"O"},date="2026-01-01"),
        dict(id="P",type="upi",reference="UTR1",status="posted",amount_paise=10250,
             links={"invoice":"I"},date="2026-01-02")]}


class Paperwork(unittest.TestCase):
    def test_entire_month(self):
        for model, total in zip(db.MODELS,[750000,2700000,36000000]):
            data=sample(model)
            report=db.review(data)
            lines=[x for x in report["lines"] if x["matched"]]
            self.assertEqual(len(lines),30)
            self.assertEqual(sum(x["expected"] for x in lines),total)
            self.assertFalse(report["actions"])
            data["records"].reverse()
            self.assertEqual(report,db.review(data))
            self.assertNotIn("Synthetic customer", db.render(report))
            self.assertTrue(report["gaps"])

    def test_scope(self):
        for model, text in zip(db.MODELS,["tax breakdown","deductions","revision terms"]):
            self.assertIn(text,db.render(db.review(sample(model))))

    def test_no_grant(self):
        for answer in ["no","maybe","",EOFError()]:
            with patch.object(sys,"argv",["app","--file","absent.json"]), patch("builtins.input",side_effect=[answer]), patch.object(Path,"read_text",side_effect=AssertionError):
                db.main()

    def test_save(self):
        with tempfile.TemporaryDirectory() as folder,patch("sys.stdout",io.StringIO()):
            src=Path(folder)/"data.json"
            src.write_text(json.dumps(linked("food-d2c")))
            dest=Path(folder)/"ledger.md"
            with patch.object(sys,"argv",["app","--file",str(src),"--save",str(dest)]):
                with patch("builtins.input",side_effect=["yes","no"]):
                    db.main()
                self.assertFalse(dest.exists())
                with patch("builtins.input",side_effect=["haan","हो"]):
                    db.main()
                self.assertIn("₹102.50",dest.read_text())
                with patch("builtins.input",side_effect=["yes","yes"]), self.assertRaises(FileExistsError):
                    db.main()

    def test_no_synthetic_import(self):
        with patch.object(sys,"argv",["app","--file",str(db.ROOT/"tests/businesses/food-d2c/fixture.json")]),patch("builtins.input",return_value="yes"),self.assertRaises(ValueError):
            db.main()


def exercise(model,case):
    def run(self):
        data=linked(model)
        rows=data["records"]
        order,inv,p=rows
        if case=="bank": p["type"]="bank"
        if case=="partial": p["amount_paise"]-=1
        if case=="over": p["amount_paise"]+=1
        if case=="pending": p["status"]="screenshot"
        if case=="missing": rows.remove(p)
        if case=="wrong": p["links"]["invoice"]="other"
        if case=="repeated": rows.append(p)
        if case=="double": rows.append(dict(p,id="P2",reference="UTR2",type="bank"))
        if case=="reused": rows.append(dict(p,id="P2",type="bank"))
        if case=="tampered": p["id"]="X | forged"
        if case=="draft": inv["status"]="draft"
        if case=="conflict": rows.append(dict(inv,id="I2"))
        if case=="tax": inv["taxable_paise"]=10001
        if case=="negative": p["amount_paise"]=-1
        if case=="blank": rows.clear()
        if case=="cancelled": order["status"]="cancelled"
        if case=="boolean": inv["amount_paise"]=True
        if case in ("repeated","reused","tampered","negative"):
            with self.assertRaises(ValueError):
                db.review(data)
            return
        result=db.review(data)
        self.assertFalse(result["actions"])
        good=case in ("upi","bank")
        self.assertEqual(bool(result["gaps"]),not good)
        self.assertEqual(sum(x["matched"] for x in result["lines"]),int(good))
    return run


for model in db.MODELS:
    for case in "upi bank partial over pending missing wrong repeated double reused tampered draft conflict tax negative blank cancelled boolean".split():
        setattr(Paperwork,"test_"+model.replace("-","_")+"_"+case,exercise(model,case))


class Demo(unittest.TestCase):
    def test_paths(self):
        import first_run
        for i, model in enumerate(db.MODELS):
            with tempfile.TemporaryDirectory() as td,patch("sys.stdout",io.StringIO()) as stream:
                with patch("builtins.input",side_effect=["yes"]+["no"]*i+["yes","no","yes"]):
                    first_run.run(Path(td))
                pref=Path(td)/".mwid-demo.json"
                self.assertEqual(json.loads(pref.read_text()),{"model":model,"brief":True})
                self.assertIn(db.MODELS[model],stream.getvalue())
                with patch("builtins.input",side_effect=["yes","yes","yes","yes"]):
                    first_run.run(Path(td))
                self.assertIn("demo-invoice-01",stream.getvalue())

    def test_absent_and_denied(self):
        import first_run
        for answers in [[EOFError()],["no"],["yes","no","no","no"],["yes","yes",EOFError(),EOFError()]]:
            with tempfile.TemporaryDirectory() as td,patch("sys.stdout",io.StringIO()),patch("builtins.input",side_effect=answers):
                first_run.run(Path(td))
                self.assertEqual(list(Path(td).iterdir()),[])


class SetupCheck(unittest.TestCase):
    def test_setup_check_requires_consent_and_all_versions(self):
        import first_run
        def missing(name):
            raise first_run.metadata.PackageNotFoundError(name)
        self.assertIsNone(first_run.setup_check(lambda _: False, installed=lambda name:self.fail(name)))
        pins = dict(line.split("==") for line in
                    (first_run.db.ROOT/"requirements/founder.txt").read_text().splitlines()
                    if line and not line.startswith("#"))
        self.assertTrue(first_run.setup_check(lambda _: True, (3,12), pins.get))
        self.assertFalse(first_run.setup_check(lambda _: True, (3,11), pins.get))
        self.assertFalse(first_run.setup_check(lambda _: True, (3,12), missing))
