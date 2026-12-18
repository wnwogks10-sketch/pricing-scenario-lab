const {calculate} = require('../web/valuation-model.js');
let input='';
process.stdin.setEncoding('utf8');
process.stdin.on('data',s=>input+=s);
process.stdin.on('end',()=>{process.stdout.write(JSON.stringify(JSON.parse(input).map(config=>{try{return {ok:true,result:calculate(config)};}catch(e){return {ok:false};}})));});
