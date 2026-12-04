/* The browser and Node tests use this same calculation module. */
(function (root) {
  'use strict';
  function calculate(c) {
    const fields = ['baseline_orders', 'baseline_price', 'proposed_price', 'unit_variable_cost', 'additional_period_cost'];
    for (const key of fields) {
      if (typeof c[key] !== 'number' || !Number.isFinite(c[key]) || c[key] < 0) throw Error('Enter a finite, nonnegative number for every field.');
    }
    const q = c.baseline_orders, p = c.baseline_price, n = c.proposed_price, v = c.unit_variable_cost, extra = c.additional_period_cost;
    if (q === 0 || p <= v || n <= v) throw Error('Orders must be positive and both prices must exceed unit variable cost.');
    if (!Array.isArray(c.decline_rates) || !c.decline_rates.length || c.decline_rates.some(x => typeof x !== 'number' || !Number.isFinite(x) || x < 0 || x > 1)) throw Error('Enter decline percentages from 0 to 100, separated by commas.');
    const br = q * p, bc = q * (p - v), required = (bc + extra) / (n - v);
    const scenarios = c.decline_rates.map(d => {
      const volume = q * (1 - d), revenue = volume * n, contribution = volume * (n - v);
      return {decline_rate:d, expected_orders:volume, revenue, contribution, revenue_delta:revenue-br, contribution_delta_before_extra_cost:contribution-bc, incremental_effect_after_extra_cost:contribution-bc-extra};
    });
    const result = {baseline_revenue:br, baseline_contribution:bc, orders_to_preserve_contribution_after_extra_cost:required, maximum_decline_to_preserve_contribution:1-required/q, maximum_decline_to_preserve_revenue:1-p/n, scenarios};
    const values = [br,bc,required,result.maximum_decline_to_preserve_contribution,result.maximum_decline_to_preserve_revenue,...scenarios.flatMap(Object.values)];
    if (!values.every(Number.isFinite)) throw Error('Inputs are too large to calculate.');
    return result;
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = {calculate};
  else root.PricingModel = {calculate};
})(typeof window !== 'undefined' ? window : globalThis);
