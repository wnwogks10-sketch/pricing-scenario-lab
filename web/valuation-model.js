/* The browser and Node tests use this same calculation module. It mirrors valuation.py. */
(function (root) {
  'use strict';
  function number(value, name, minimum) {
    if (typeof value !== 'number' || !Number.isFinite(value)) throw Error(name + ' must be a finite number.');
    if (minimum !== undefined && value < minimum) throw Error(name + ' is below the allowed minimum.');
    return value;
  }
  function numberList(values, name, minimum) {
    if (!Array.isArray(values) || !values.length) throw Error(name + ' must be a nonempty list.');
    return values.map(v => number(v, name, minimum));
  }
  function presentValue(flows, rate) {
    return flows.reduce((sum, flow, i) => sum + flow / Math.pow(1 + rate, i + 1), 0);
  }
  function calculate(c) {
    const flows = numberList(c.free_cash_flows, 'Free cash flows');
    const rates = numberList(c.discount_rates, 'Discount rates', 0);
    const growths = numberList(c.terminal_growth_rates, 'Terminal growth rates');
    const netDebt = number(c.net_debt, 'Net debt');
    const finalFlow = flows[flows.length - 1];
    if (finalFlow <= 0) throw Error('The final-year free cash flow must be positive for a growing perpetuity.');
    for (const r of rates) for (const g of growths) if (r <= g) throw Error('Each discount rate must exceed each terminal growth rate.');
    let multiples = c.exit_multiples, ebitda = null;
    if (multiples !== undefined && multiples !== null) {
      multiples = numberList(multiples, 'Exit multiples', 0);
      ebitda = number(c.final_year_ebitda, 'Final-year EBITDA');
      if (ebitda <= 0) throw Error('Final-year EBITDA must be positive when exit multiples are used.');
    } else multiples = [];

    const years = flows.length, rows = [];
    for (const rate of rates) {
      const explicit = presentValue(flows, rate), discount = Math.pow(1 + rate, years);
      for (const growth of growths) {
        const terminal = finalFlow * (1 + growth) / (rate - growth), pvTerminal = terminal / discount, enterprise = explicit + pvTerminal;
        rows.push({method:'perpetuity_growth', discount_rate:rate, terminal_growth_rate:growth, exit_multiple:null,
          pv_explicit_cash_flows:explicit, terminal_value:terminal, pv_terminal_value:pvTerminal, enterprise_value:enterprise,
          equity_value:enterprise - netDebt, terminal_share_of_enterprise_value:pvTerminal / enterprise,
          implied_exit_multiple:ebitda ? terminal / ebitda : null, implied_terminal_growth:null});
      }
      for (const multiple of multiples) {
        const terminal = multiple * ebitda, pvTerminal = terminal / discount, enterprise = explicit + pvTerminal;
        rows.push({method:'exit_multiple', discount_rate:rate, terminal_growth_rate:null, exit_multiple:multiple,
          pv_explicit_cash_flows:explicit, terminal_value:terminal, pv_terminal_value:pvTerminal, enterprise_value:enterprise,
          equity_value:enterprise - netDebt, terminal_share_of_enterprise_value:pvTerminal / enterprise,
          implied_exit_multiple:null, implied_terminal_growth:(terminal * rate - finalFlow) / (terminal + finalFlow)});
      }
    }
    if (!rows.every(r => Object.values(r).every(v => v === null || typeof v === 'string' || Number.isFinite(v)))) throw Error('Inputs are too large to calculate.');
    const summary = {};
    for (const method of ['perpetuity_growth', 'exit_multiple']) {
      const values = rows.filter(r => r.method === method).map(r => r.equity_value);
      if (values.length) summary[method] = {equity_value_low:Math.min(...values), equity_value_high:Math.max(...values), scenario_count:values.length};
    }
    return {explicit_years:years, net_debt:netDebt, equity_value_range:summary, scenarios:rows};
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = {calculate};
  else root.ValuationModel = {calculate};
})(typeof window !== 'undefined' ? window : globalThis);
