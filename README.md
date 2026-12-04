# Pricing Scenario Lab

Compare a proposed price change with several order-volume assumptions. The tool reports revenue, contribution margin, and the volume needed to preserve baseline contribution after an explicitly supplied additional period cost.

## Quick start

### Browser calculator

Download this repository with **Code → Download ZIP**, extract the ZIP, and open `web/index.html` in a modern browser. Keep the three files in `web/` together. No Python, account, API key, or server is required. Inputs are processed locally; the page does not send or store them.

Change the five inputs and enter order-decline percentages such as `5, 10, 20`. Results update immediately. Download the comparison as CSV or save the inputs as JSON for the Python command below. Amounts use your chosen currency; use the same units throughout. The CSV keeps full calculated precision, while the screen rounds to two decimal places. Invalid or incomplete inputs hide previous results and disable downloads.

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

## Scope

This is a scenario calculator, not a demand forecast or valuation model. It does not estimate probabilities, cash flow, EBITDA, net income, taxes, refunds, or working capital. Unit variable cost is held constant, all modeled orders receive the proposed price, and baseline and proposed unit contributions must be positive. Fixed baseline costs are not modeled. An error-free run does not validate the assumptions.

## Origin and contribution

Prepared with AI assistance from a local synthetic pricing exercise. The reusable input format, validation, tests, and CLI were added during publication preparation. No employer code, customer data, company valuations, or operational performance claims are included. Development does not establish external usage or adoption.

For improvements, provide a synthetic input, expected calculation, and a regression test. Keep private business inputs outside the repository.

## License

[MIT](LICENSE).
