import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from pricing import calculate

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / "examples/synthetic.json").read_text())


class PricingTests(unittest.TestCase):
    def test_reference_case(self):
        result = calculate(BASE)
        self.assertEqual(result["baseline_contribution"], 40000000)
        self.assertEqual([r["contribution"] for r in result["scenarios"]], [47500000, 45000000, 40000000])
        self.assertEqual(result["orders_to_preserve_contribution_after_extra_cost"], 800)
        self.assertAlmostEqual(result["maximum_decline_to_preserve_contribution"], 0.2)
        self.assertAlmostEqual(result["maximum_decline_to_preserve_revenue"], 1/11)

    def test_extra_cost_is_not_implicitly_zero(self):
        config = copy.deepcopy(BASE)
        config["additional_period_cost"] = 5000000
        result = calculate(config)
        self.assertEqual(result["orders_to_preserve_contribution_after_extra_cost"], 900)
        self.assertEqual(result["scenarios"][1]["incremental_effect_after_extra_cost"], 0)
        del config["additional_period_cost"]
        with self.assertRaises(KeyError):
            calculate(config)

    def test_volume_can_be_fractional(self):
        config = dict(BASE, baseline_orders=3, decline_rates=[0.1])
        self.assertAlmostEqual(calculate(config)["scenarios"][0]["expected_orders"], 2.7)

    def test_growth_required(self):
        config = dict(BASE, additional_period_cost=20000000)
        self.assertLess(calculate(config)["maximum_decline_to_preserve_contribution"], 0)

    def test_reject_invalid_inputs(self):
        for field, value in [("baseline_orders", 0), ("baseline_price", True), ("unit_variable_cost", -1), ("proposed_price", 60000), ("additional_period_cost", float("nan")), ("decline_rates", [1.1]), ("decline_rates", [])]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                calculate(dict(BASE, **{field:value}))

    def test_cli_csv_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "scenarios.csv"
            cmd = [sys.executable, str(ROOT / "pricing.py"), str(ROOT / "examples/synthetic.json"), "--csv", str(output)]
            run = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(len(output.read_text(encoding="utf-8-sig").splitlines()), 4)
            original = output.read_bytes()
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
