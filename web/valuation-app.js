'use strict';
const el = id => document.getElementById(id);
const fmt = n => new Intl.NumberFormat('en-US', {maximumFractionDigits:2}).format(n);
const pct = n => fmt(n * 100) + '%';
let current = null;
function list(id, label, scale) {
  const text = el(id).value.trim();
  if (!text) return null;
  const parts = text.split(',');
  if (parts.length > 30) throw Error('Use at most 30 values for ' + label + '.');
  if (parts.some(p => !/^-?(\d+(\.\d*)?|\.\d+)$/.test(p.trim()))) throw Error('Use comma-separated numbers for ' + label + ', such as 5, 6, 7.');
  return parts.map(p => Number(p.trim()) / scale);
}
function read() {
  const config = {
    free_cash_flows: list('flows', 'free cash flows', 1),
    discount_rates: list('rates', 'discount rates', 100),
    terminal_growth_rates: list('growths', 'terminal growth rates', 100)
  };
  for (const [key, label] of [['free_cash_flows','free cash flows'],['discount_rates','discount rates'],['terminal_growth_rates','terminal growth rates']]) {
    if (!config[key]) throw Error('Enter ' + label + '.');
  }
  if (!el('net_debt').value.trim()) throw Error('Enter net debt. Use 0 if there is none, or a negative number for net cash.');
  config.net_debt = el('net_debt').valueAsNumber;
  const multiples = list('multiples', 'exit multiples', 1);
  if (multiples) {
    if (!el('ebitda').value.trim()) throw Error('Enter final-year EBITDA to use exit multiples, or clear the multiples.');
    config.exit_multiples = multiples;
    config.final_year_ebitda = el('ebitda').valueAsNumber;
  }
  return config;
}
function range(r) { return r ? fmt(r.equity_value_low) + ' – ' + fmt(r.equity_value_high) : 'Not used'; }
function render() {
  current = null;
  try {
    const config = read(), result = ValuationModel.calculate(config), g = result.equity_value_range;
    el('growth-range').textContent = range(g.perpetuity_growth);
    el('multiple-range').textContent = range(g.exit_multiple);
    el('multiple-card').hidden = !g.exit_multiple;
    el('years').textContent = result.explicit_years + ' explicit years · net debt ' + fmt(result.net_debt) + ' · end-of-year discounting';
    el('rows').replaceChildren();
    for (const row of result.scenarios) {
      const growth = row.method === 'perpetuity_growth';
      const cells = [growth ? 'Perpetuity growth' : 'Exit multiple', pct(row.discount_rate),
        growth ? pct(row.terminal_growth_rate) + ' growth' : fmt(row.exit_multiple) + 'x',
        fmt(row.enterprise_value), fmt(row.equity_value), pct(row.terminal_share_of_enterprise_value),
        growth ? (row.implied_exit_multiple === null ? '—' : fmt(row.implied_exit_multiple) + 'x') : pct(row.implied_terminal_growth) + ' growth'];
      const tr = document.createElement('tr');
      cells.forEach((value, index) => {
        const td = document.createElement('td'); td.textContent = value;
        if (index === 4 && row.equity_value < 0) td.className = 'negative';
        tr.appendChild(td);
      });
      el('rows').appendChild(tr);
    }
    current = {config, result}; el('error').textContent = ''; el('results').hidden = false;
  } catch (error) { el('error').textContent = error.message; el('results').hidden = true; }
  el('csv').disabled = el('json').disabled = !current;
}
function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], {type}));
  const a = document.createElement('a'); a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
el('form').addEventListener('input', render);
el('form').addEventListener('submit', e => e.preventDefault());
el('reset-example').addEventListener('click', () => { el('form').reset(); render(); });
el('json').addEventListener('click', () => { if (current) download('valuation-inputs.json', JSON.stringify(current.config, null, 2) + '\n', 'application/json'); });
el('csv').addEventListener('click', () => {
  if (!current) return;
  const fields = Object.keys(current.result.scenarios[0]);
  const rows = current.result.scenarios.map(row => fields.map(k => row[k] === null ? '' : row[k]).join(','));
  download('valuation-scenarios.csv', '﻿' + [fields.join(','), ...rows].join('\r\n') + '\r\n', 'text/csv;charset=utf-8');
});
render();
