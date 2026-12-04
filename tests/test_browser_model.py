import json
from pathlib import Path
import shutil
import subprocess
import unittest
from pricing import calculate

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT/'examples/synthetic.json').read_text())

@unittest.skipUnless(shutil.which('node'), 'Node is needed only for browser/Python parity tests')
class BrowserModelTests(unittest.TestCase):
    def test_python_parity(self):
        cases=[BASE,dict(BASE,additional_period_cost=5000000),dict(BASE,additional_period_cost=20000000),dict(BASE,baseline_orders=3,decline_rates=[0,0.1,1]),dict(BASE,proposed_price=90000)]
        result=subprocess.run(['node',str(ROOT/'tests/web_parity.js')],input=json.dumps(cases),text=True,capture_output=True,check=True)
        actual=json.loads(result.stdout)
        for c,r in zip(cases,actual):
            self.assertTrue(r['ok']); expected=calculate(c)
            for key,value in expected.items():
                if key=='scenarios':
                    for a,b in zip(value,r['result'][key]):
                        for k in a:self.assertAlmostEqual(a[k],b[k])
                else:self.assertAlmostEqual(value,r['result'][key])
    def test_invalid_inputs(self):
        cases=[dict(BASE,baseline_orders=0),dict(BASE,baseline_price=True),dict(BASE,additional_period_cost=-1),dict(BASE,decline_rates=[1.1]),dict(BASE,proposed_price=60000),dict(BASE,baseline_orders=1e308)]
        result=subprocess.run(['node',str(ROOT/'tests/web_parity.js')],input=json.dumps(cases),text=True,capture_output=True,check=True)
        self.assertTrue(all(not r['ok'] for r in json.loads(result.stdout)))

if __name__=='__main__':unittest.main()
