import json
from pathlib import Path
import shutil
import subprocess
import unittest
from valuation import calculate

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT/'examples/valuation-synthetic.json').read_text())
NO_MULTIPLES = {k: v for k, v in BASE.items() if k not in ('exit_multiples', 'final_year_ebitda')}


def run(cases):
    result = subprocess.run(['node', str(ROOT/'tests/valuation_parity.js')], input=json.dumps(cases), text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


@unittest.skipUnless(shutil.which('node'), 'Node is needed only for browser/Python parity tests')
class BrowserValuationTests(unittest.TestCase):
    def assert_same(self, expected, actual):
        if isinstance(expected, dict):
            self.assertEqual(set(expected), set(actual))
            for key in expected:
                self.assert_same(expected[key], actual[key])
        elif isinstance(expected, list):
            self.assertEqual(len(expected), len(actual))
            for a, b in zip(expected, actual):
                self.assert_same(a, b)
        elif isinstance(expected, float):
            self.assertAlmostEqual(expected, actual, places=9)
        else:
            self.assertEqual(expected, actual)

    def test_python_parity(self):
        cases = [BASE, NO_MULTIPLES, dict(BASE, net_debt=-150), dict(BASE, free_cash_flows=[-50, 20, 80]),
                 dict(BASE, discount_rates=[0.08], terminal_growth_rates=[0.0], exit_multiples=[0, 12])]
        for case, actual in zip(cases, run(cases)):
            self.assertTrue(actual['ok'])
            self.assert_same(calculate(case), actual['result'])

    def test_invalid_inputs(self):
        cases = [dict(BASE, discount_rates=[0.02]), dict(BASE, free_cash_flows=[100, 0]), dict(BASE, free_cash_flows=[]),
                 dict(BASE, discount_rates=[-0.01]), dict(BASE, final_year_ebitda=0), dict(BASE, net_debt=True),
                 dict(BASE, exit_multiples=[-1]), dict(BASE, free_cash_flows=[1e308, 1e308])]
        for case in cases[:-1]:
            with self.assertRaises((ValueError, TypeError, OverflowError)):
                calculate(case)
        self.assertTrue(all(not r['ok'] for r in run(cases)))


if __name__ == '__main__':
    unittest.main()
