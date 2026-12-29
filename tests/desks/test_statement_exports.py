"""Seeded end-to-end CLI regression with six independent synthetic exports."""
import csv, random, sys, subprocess, tempfile, unittest
from pathlib import Path


class StatementImport(unittest.TestCase):
    def test_six_exports(self):
        rng=random.Random(221028)
        results={}
        fields="id type date status link_type link_id reference amount gross refund fee withholding bank taxable tax".split()
        def val(n):
            return f'{n//100:,}.{n%100:02d}'
        with tempfile.TemporaryDirectory() as td:
            for model in ['food-d2c','marketplace-reseller','service-freelancer']:
                for chaotic in (False,True):
                    key=model+(' interrupted' if chaotic else ' complete')
                    rows=[]
                    expected={}
                    for i in range(100):
                        ref=f'ID{i}'
                        total=rng.randrange(500,10000000)
                        action=rng.choice(['open','off','missing','duplicate','mixed','clean']) if chaotic else 'clean'
                        posted=total+19 if action=='off' else total
                        day=f'{1+i%28:02d}/11/2026'
                        if model=='marketplace-reseller':
                            fee,ret,withheld=(rng.randrange(1,499) for _ in range(3))
                            rows.append(dict(id=ref,date=day,type='settlement',status='verified',gross=val(total+fee+ret+withheld),refund=val(ret),fee=val(fee),withholding=val(withheld),bank=val(total)))
                            kind='settlement'
                        else:
                            rows.extend([dict(id='O'+ref,date=day,type='order',status='fulfilled',amount=val(total)),dict(id=ref,date=day,type='invoice',status='issued',amount=val(total),taxable=val(total-300),tax='3.00',link_type='order',link_id='O'+ref)])
                            kind='invoice'
                        expected[ref]='matched' if action=='clean' else 'review'
                        if action=='missing': continue
                        entry=dict(id='P'+ref,type='upi' if model=='food-d2c' else 'bank',date=day,status='pending' if action=='open' else 'posted',link_type=kind,link_id='UNKNOWN'+ref if action=='mixed' else ref,reference='R'+ref,amount=val(posted))
                        rows.append(entry)
                        if action=='duplicate':rows.append(dict(entry,id='B'+ref,reference='Q'+ref))
                    rng.shuffle(rows)
                    src=Path(td)/'rows.csv'
                    with src.open('w',encoding='utf-8-sig',newline='') as stream:
                        w=csv.DictWriter(stream,fieldnames=fields)
                        w.writeheader()
                        w.writerows(rows)
                    res=subprocess.run([sys.executable,'tools/daybook.py','--file',str(src),'--model',model],cwd=Path(__file__).resolve().parents[2],input='yes\n',text=True,capture_output=True,check=True)
                    self.assertEqual(sum(line.startswith('ID') for line in res.stdout.splitlines()), 100)
                    found={line.split(' | ')[0]:line.split(' | ')[-1] for line in res.stdout.splitlines() if line.startswith('ID')}
                    self.assertEqual(found, expected, key)
                    results[key]={k:list(found.values()).count(k) for k in ('matched','review')}
        self.assertEqual(sum(item['matched'] for item in results.values()),354)
