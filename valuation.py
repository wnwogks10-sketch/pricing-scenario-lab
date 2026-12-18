"""DCF valuation ranges with a terminal-value cross-check, using explicit synthetic inputs."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path


def number(value, name, minimum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " must be a number")
    if not math.isfinite(value):
        raise ValueError(name + " must be finite")
    if minimum is not None and value < minimum:
        raise ValueError(name + " is below the allowed minimum")
    return value


def number_list(values, name, minimum=None):
    if not isinstance(values, list) or not values:
        raise ValueError(name + " must be a nonempty list")
    return [number(v, name, minimum) for v in values]


def present_value(flows, rate):
    return sum(flow / (1 + rate) ** year for year, flow in enumerate(flows, start=1))


def calculate(config):
    flows = number_list(config["free_cash_flows"], "free_cash_flows")
    rates = number_list(config["discount_rates"], "discount_rates", 0)
    growths = number_list(config["terminal_growth_rates"], "terminal_growth_rates")
    net_debt = number(config["net_debt"], "net_debt")
    final_flow = flows[-1]
    if final_flow <= 0:
        raise ValueError("The final-year free cash flow must be positive for a growing perpetuity")
    for rate in rates:
        for growth in growths:
            if rate <= growth:
                raise ValueError("Each discount rate must exceed each terminal growth rate")
    multiples = config.get("exit_multiples")
    ebitda = None
    if multiples is not None:
        multiples = number_list(multiples, "exit_multiples", 0)
        ebitda = number(config["final_year_ebitda"], "final_year_ebitda")
        if ebitda <= 0:
            raise ValueError("final_year_ebitda must be positive when exit multiples are used")

    years = len(flows)
    rows = []
    for rate in rates:
        explicit = present_value(flows, rate)
        discount = (1 + rate) ** years
        for growth in growths:
            terminal = final_flow * (1 + growth) / (rate - growth)
            pv_terminal = terminal / discount
            enterprise = explicit + pv_terminal
            rows.append({"method": "perpetuity_growth", "discount_rate": rate,
                         "terminal_growth_rate": growth, "exit_multiple": None,
                         "pv_explicit_cash_flows": explicit, "terminal_value": terminal,
                         "pv_terminal_value": pv_terminal, "enterprise_value": enterprise,
                         "equity_value": enterprise - net_debt,
                         "terminal_share_of_enterprise_value": pv_terminal / enterprise,
                         "implied_exit_multiple": terminal / ebitda if ebitda else None,
                         "implied_terminal_growth": None})
        for multiple in multiples or []:
            terminal = multiple * ebitda
            pv_terminal = terminal / discount
            enterprise = explicit + pv_terminal
            rows.append({"method": "exit_multiple", "discount_rate": rate,
                         "terminal_growth_rate": None, "exit_multiple": multiple,
                         "pv_explicit_cash_flows": explicit, "terminal_value": terminal,
                         "pv_terminal_value": pv_terminal, "enterprise_value": enterprise,
                         "equity_value": enterprise - net_debt,
                         "terminal_share_of_enterprise_value": pv_terminal / enterprise,
                         "implied_exit_multiple": None,
                         "implied_terminal_growth": (terminal * rate - final_flow) / (terminal + final_flow)})

    summary = {}
    for method in ("perpetuity_growth", "exit_multiple"):
        values = [r["equity_value"] for r in rows if r["method"] == method]
        if values:
            summary[method] = {"equity_value_low": min(values), "equity_value_high": max(values),
                               "scenario_count": len(values)}
    return {"explicit_years": years, "net_debt": net_debt,
            "equity_value_range": summary, "scenarios": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--csv", type=Path, help="Create a new scenario CSV; never overwrite.")
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8-sig"))
        result = calculate(config)
        if args.csv:
            with args.csv.open("x", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(result["scenarios"][0]))
                writer.writeheader()
                writer.writerows(result["scenarios"])
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError):
        print("Cannot calculate. Check cash flows, rates, multiples, net debt, and output path.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
