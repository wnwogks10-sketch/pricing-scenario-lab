# Pricing Scenario Lab

Compare a proposed price change with several order-volume assumptions. The tool reports revenue, contribution margin, and the volume needed to preserve baseline contribution after an explicitly supplied additional period cost.

A separate command, `valuation.py`, turns explicit cash-flow assumptions into DCF equity-value ranges and cross-checks the two common terminal-value methods. See [Valuation scenarios](#valuation-scenarios).

## Quick start

### Browser calculator

Use it online without downloading: [price calculator](https://wnwogks10-sketch.github.io/pricing-scenario-lab/web/index.html) · [valuation calculator](https://wnwogks10-sketch.github.io/pricing-scenario-lab/web/valuation.html). The pages run entirely in your browser; inputs are not sent anywhere.

To run it offline, download this repository with **Code → Download ZIP**, extract the ZIP, and open `web/index.html` in a modern browser. Keep the files in `web/` together. No Python, account, API key, or server is required. Inputs are processed locally; the page does not send or store them.

Change the five inputs and enter order-decline percentages such as `5, 10, 20`. Results update immediately. Download the comparison as CSV or save the inputs as JSON for the Python command below. Amounts use your chosen currency; use the same units throughout. The CSV keeps full calculated precision, while the screen rounds to two decimal places. Invalid or incomplete inputs hide previous results and disable downloads.

Open `web/valuation.html`, or use the Valuation link at the top of either page, for the DCF calculator described in [Valuation scenarios](#valuation-scenarios). Enter cash flows and rates as comma-separated values; rates are percentages on screen. Exit multiples are optional. The downloaded inputs JSON works with `python valuation.py`.

### Python command

Python 3.10 or later; no third-party dependencies, API keys, or network access.

```sh
python pricing.py examples/synthetic.json
python pricing.py examples/synthetic.json --csv scenarios.csv
python pricing.py pricing-inputs.json
```

Edit a copy of the example JSON to explore your own assumptions. All prices and costs must use the same currency, tax basis, and reporting period. Decline rates are fractions: 0.1 means a 10% decline. An output CSV is created only if it does not already exist.

## Tests

```sh
python -m unittest discover -s tests -v
```

The optional browser-model parity tests also require Node.js. Without Node.js they are skipped; the Python tests still run. These checks compare the shared browser calculation module with Python across baseline, additional-cost, growth-required, fractional-volume, and zero/100% decline cases. They do not validate business assumptions or replace browser interaction checks.

## Example

All example figures are synthetic, not company results. For 1,000 baseline orders, a price of 100,000, variable cost of 60,000, and a proposed price of 110,000, baseline contribution is 40,000,000. With no additional period cost, order declines of 5%, 10%, and 20% produce contributions of 47,500,000, 45,000,000, and 40,000,000.

The contribution-preserving volume is 800 orders, or a 20% decline. Revenue is preserved at a decline of about 9.09%. These are different thresholds. The example explicitly assumes zero additional cost; a missing cost input is rejected rather than treated as zero.

## Formulas

```text
expected orders = baseline orders * (1 - decline rate)
revenue = expected orders * proposed price
contribution = expected orders * (proposed price - unit variable cost)
incremental effect = contribution - baseline contribution - additional period cost
required orders = (baseline contribution + additional period cost) / new unit contribution
```

A negative maximum decline means growth is required. Expected order counts can be fractional; the tool does not round them to whole transactions. Calculations use floating-point arithmetic, not an accounting ledger.

## Valuation scenarios

```sh
python valuation.py examples/valuation-synthetic.json
python valuation.py examples/valuation-synthetic.json --csv valuation.csv
python valuation.py valuation-inputs.json
```

Supply year-by-year free cash flows, one or more discount rates, terminal growth rates, and net debt (negative for net cash). Optionally add exit EV/EBITDA multiples with the final-year EBITDA. For every discount rate the command values the business twice:

- Perpetuity growth: terminal value from the final-year cash flow growing at each terminal growth rate. Each row also shows the exit multiple that this terminal value implies.
- Exit multiple: terminal value as multiple × final-year EBITDA. Each row also shows the perpetual growth rate that this multiple implies.

Comparing the implied figures is the point of the check. In the synthetic example, at a 9% discount rate a 6x exit multiple implies about -1.5% perpetual growth, while 2% growth implies about 9.3x. When the two methods disagree this much, at least one assumption needs a reason. The output also reports the share of enterprise value that comes from the terminal value.

```text
PV of explicit flows = sum(FCF_t / (1 + r)^t), end-of-year discounting
growth terminal value = FCF_N * (1 + g) / (r - g)
multiple terminal value = exit multiple * EBITDA_N
enterprise value = PV of explicit flows + terminal value / (1 + r)^N
equity value = enterprise value - net debt
implied exit multiple = growth terminal value / EBITDA_N
implied growth = (multiple terminal value * r - FCF_N) / (multiple terminal value + FCF_N)
```

Every discount rate must exceed every growth rate, and the final-year cash flow must be positive; earlier years may be negative. Missing inputs are rejected rather than defaulted. All example figures are synthetic and unit-free. This command does not forecast cash flows, estimate a discount rate, or adjust for mid-year timing, taxes on a sale, or working-capital pegs; it shows how sensitive a value is to the assumptions you supply.

## Scope

The pricing command is a scenario calculator, not a demand forecast. It does not estimate probabilities, cash flow, EBITDA, net income, taxes, refunds, or working capital. Unit variable cost is held constant, all modeled orders receive the proposed price, and baseline and proposed unit contributions must be positive. Fixed baseline costs are not modeled. An error-free run does not validate the assumptions.

## Origin and contribution

Prepared with AI assistance from a local synthetic pricing exercise. The reusable input format, validation, tests, and CLI were added during publication preparation. No employer code, customer data, company valuations, or operational performance claims are included. Development does not establish external usage or adoption.

For improvements, provide a synthetic input, expected calculation, and a regression test. Keep private business inputs outside the repository.

## License

[MIT](LICENSE).
