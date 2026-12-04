'use strict';
const ids = ['baseline_orders','baseline_price','proposed_price','unit_variable_cost','additional_period_cost'];
const el = id => document.getElementById(id);
const fmt = n => new Intl.NumberFormat('en-US', {maximumFractionDigits:2}).format(n);
let current = null;
function read() {
  const config = {};
  for (const id of ids) {
    if (!el(id).value.trim()) throw Error('Complete every numeric field. Enter 0 explicitly if there is no additional cost.');
    config[id] = el(id).valueAsNumber;
  }
  const parts = el('declines').value.split(',');
  if (parts.length > 30) throw Error('Use at most 30 scenarios.');
  if (parts.some(p => !p.trim() || !/^(\d+(\.\d*)?|\.\d+)$/.test(p.trim()))) throw Error('Use comma-separated decline percentages, such as 5, 10, 20.');
  config.decline_rates = parts.map(p => Number(p.trim()) / 100);
  return config;
}
function threshold(value) { return Math.abs(value) < 1e-12 ? '0% decline' : fmt(Math.abs(value)*100) + (value < 0 ? '% growth needed' : '% decline'); }
function render() {
  current = null;
  try {
    const config = read(), result = PricingModel.calculate(config);
    el('threshold').textContent = threshold(result.maximum_decline_to_preserve_contribution);
    el('threshold-detail').textContent = fmt(result.orders_to_preserve_contribution_after_extra_cost) + ' orders preserve baseline contribution after the additional cost.';
    el('revenue-threshold').textContent = threshold(result.maximum_decline_to_preserve_revenue);
    el('baseline').textContent = 'Baseline revenue: ' + fmt(result.baseline_revenue) + ' · Baseline contribution: ' + fmt(result.baseline_contribution);
    el('rows').replaceChildren();
    for (const row of result.scenarios) {
      const tr = document.createElement('tr');
      [fmt(row.decline_rate*100)+'%',fmt(row.expected_orders),fmt(row.revenue),fmt(row.contribution),fmt(row.incremental_effect_after_extra_cost)].forEach((value,index) => {
        const td = document.createElement('td'); td.textContent = value;
        if (index === 4) td.className = row.incremental_effect_after_extra_cost < 0 ? 'negative' : 'positive';
        tr.appendChild(td);
      });
      el('rows').appendChild(tr);
    }
    current = {config,result}; el('error').textContent = ''; el('results').hidden = false;
  } catch (error) { el('error').textContent = error.message; el('results').hidden = true; }
  el('csv').disabled = el('json').disabled = !current;
}
function download(name,text,type) {
  const url=URL.createObjectURL(new Blob([text],{type}));
  const a=document.createElement('a'); a.href=url; a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(url),1000);
}
el('form').addEventListener('input',render);
el('form').addEventListener('submit',e=>e.preventDefault());
el('reset-example').addEventListener('click',()=>{el('form').reset();render();});
el('json').addEventListener('click',()=>{if(current)download('pricing-inputs.json',JSON.stringify(current.config,null,2)+'\n','application/json');});
el('csv').addEventListener('click',()=>{
  if(!current)return;
  const fields=Object.keys(current.result.scenarios[0]);
  const rows=current.result.scenarios.map(row=>[...ids.map(id=>current.config[id]),...fields.map(k=>row[k])].join(','));
  download('pricing-comparison.csv','\ufeff'+[ids.concat(fields).join(','),...rows].join('\r\n')+'\r\n','text/csv;charset=utf-8');
});
render();
