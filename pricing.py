"""Contribution-margin scenarios using explicit, synthetic inputs."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " must be a number")
    if not math.isfinite(value) or value < 0:
        raise ValueError(name + " must be finite and nonnegative")
    return value


def calculate(config):
    orders = number(config["baseline_orders"], "baseline_orders")
    old_price = number(config["baseline_price"], "baseline_price")
    new_price = number(config["proposed_price"], "proposed_price")
    cost = number(config["unit_variable_cost"], "unit_variable_cost")
    extra = number(config["additional_period_cost"], "additional_period_cost")
    if orders == 0 or new_price <= cost or old_price <= cost:
        raise ValueError("Positive baseline orders and unit contributions are required")
    declines = config["decline_rates"]
    if not isinstance(declines, list) or not declines:
        raise ValueError("decline_rates must be a nonempty list")
    base_revenue = orders * old_price
    base_contribution = orders * (old_price - cost)
    rows = []
    for decline in declines:
        decline = number(decline, "decline_rate")
        if decline > 1:
            raise ValueError("decline_rate must be between 0 and 1")
        volume = orders * (1 - decline)
        revenue = volume * new_price
        contribution = volume * (new_price - cost)
        rows.append({"decline_rate": decline, "expected_orders": volume,
                     "revenue": revenue, "contribution": contribution,
                     "revenue_delta": revenue - base_revenue,
                     "contribution_delta_before_extra_cost": contribution - base_contribution,
                     "incremental_effect_after_extra_cost": contribution - base_contribution - extra})
    required_orders = (base_contribution + extra) / (new_price - cost)
    return {"baseline_revenue": base_revenue, "baseline_contribution": base_contribution,
            "orders_to_preserve_contribution_after_extra_cost": required_orders,
            "maximum_decline_to_preserve_contribution": 1 - required_orders / orders,
            "maximum_decline_to_preserve_revenue": 1 - old_price / new_price,
            "scenarios": rows}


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
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        print("Cannot calculate. Check required numeric inputs, decline rates, and output path.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
