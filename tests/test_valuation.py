import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from approx import ApproxMixin
from valuation import calculate

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / "examples/valuation-synthetic.json").read_text())


def pick(result, method, rate, key, value):
    return next(r for r in result["scenarios"]
                if r["method"] == method and r["discount_rate"] == rate and r[key] == value)


class ValuationTests(ApproxMixin, unittest.TestCase):
    def test_reference_case_by_hand(self):
        result = calculate(BASE)
        row = pick(result, "perpetuity_growth", 0.1, "terminal_growth_rate", 0.02)
        explicit = 100/1.1 + 110/1.1**2 + 120/1.1**3 + 130/1.1**4 + 140/1.1**5
        terminal = 140 * 1.02 / 0.08
        self.assertAlmostEqual(row["pv_explicit_cash_flows"], explicit)
        self.assertAlmostEqual(row["terminal_value"], 1785)
        self.assertAlmostEqual(row["enterprise_value"], explicit + terminal / 1.1**5)
        self.assertAlmostEqual(row["equity_value"], row["enterprise_value"] - 300)
        self.assertAlmostEqual(row["implied_exit_multiple"], 1785 / 220)
        self.assertEqual(len(result["scenarios"]), 18)
        self.assertEqual(result["equity_value_range"]["perpetuity_growth"]["scenario_count"], 9)

    def test_cross_check_round_trip(self):
        # An exit multiple equal to the implied multiple must imply the same growth rate.
        row = pick(calculate(BASE), "perpetuity_growth", 0.1, "terminal_growth_rate", 0.02)
        config = dict(BASE, exit_multiples=[row["implied_exit_multiple"]])
        back = [r for r in calculate(config)["scenarios"]
                if r["method"] == "exit_multiple" and r["discount_rate"] == 0.1][0]
        self.assertAlmostEqual(back["implied_terminal_growth"], 0.02)
        self.assertAlmostEqual(back["enterprise_value"], row["enterprise_value"])

    def test_range_is_ordered_and_net_cash_raises_equity(self):
        result = calculate(BASE)
        for band in result["equity_value_range"].values():
            self.assertLessEqual(band["equity_value_low"], band["equity_value_high"])
        net_cash = calculate(dict(BASE, net_debt=-50))
        self.assertGreater(net_cash["equity_value_range"]["exit_multiple"]["equity_value_low"],
                           result["equity_value_range"]["exit_multiple"]["equity_value_low"])

    def test_multiples_are_optional(self):
        config = {k: v for k, v in BASE.items() if k not in ("exit_multiples", "final_year_ebitda")}
        result = calculate(config)
        self.assertEqual(set(result["equity_value_range"]), {"perpetuity_growth"})
        self.assertIsNone(result["scenarios"][0]["implied_exit_multiple"])

    def test_negative_early_cash_flows_are_allowed(self):
        result = calculate(dict(BASE, free_cash_flows=[-50, 20, 140]))
        self.assertEqual(result["explicit_years"], 3)

    def test_reject_invalid_inputs(self):
        cases = [("discount_rates", [0.02]), ("terminal_growth_rates", [0.12]),
                 ("free_cash_flows", [100, -10]), ("free_cash_flows", []),
                 ("net_debt", True), ("net_debt", float("nan")),
                 ("final_year_ebitda", 0), ("exit_multiples", [-1]), ("discount_rates", [-0.1])]
        for field, value in cases:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                calculate(dict(BASE, **{field: value}))
        config = dict(BASE)
        del config["net_debt"]
        with self.assertRaises(KeyError):
            calculate(config)

    def test_example_output_matches(self):
        expected = json.loads((ROOT / "examples/valuation-expected-output.json").read_text())
        self.assert_same(expected, calculate(BASE))

    def test_cli_csv_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "valuation.csv"
            cmd = [sys.executable, str(ROOT / "valuation.py"), str(ROOT / "examples/valuation-synthetic.json"), "--csv", str(output)]
            run = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(len(output.read_text(encoding="utf-8-sig").splitlines()), 19)
            original = output.read_bytes()
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
