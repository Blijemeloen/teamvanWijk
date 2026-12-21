const assert=require('node:assert/strict');
const {api,phase}=require('./motor.cjs');
const day=864e5;
function run(limit,open){
 const M=Array.from({length:7},(_,i)=>{
  const o=i<=1?100:open,c=i===1?107:o;
  return {t:i*day,o,c,h:Math.max(o,c),l:Math.min(o,c)};
 });
 const {P}=api([{name:'test',M,H:M,w:1,cfg:{sf:0,com:0,swL:0,swS:0},
  S:{init(){return {}},orders(B,i){return [{type:'mkt',dir:1,sl:B[i].c-1,risk:.9}]}}}]);
 const stats={attempts:0,shortfall:0,dag:0,totaal:0};
 const protect132={triggered:false};
 const x=phase(P,0,limit*day,5,{r:1,r2:1,strictDays:true,settle:true,reserve:true,protect132,m15from:0,cost:'high',stats});
 assert(protect132.triggered&&protect132.days===1);
 return {x,stats};
}
assert.equal(run(3,107).x.res,0);
assert.equal(run(5,107).x.res,0);
assert.equal(run(6,107).x.res,0);
const done=run(7,107);
assert.equal(done.x.res,1);
assert.equal(done.x.days,4);
assert(done.x.settled>=105);
assert.equal(run(6,102).stats.shortfall,1);
assert.equal(run(6,102).x.res,0);
console.log('Vroege sluiting, vier instapdagen, eindgrens en ongunstige opening OK');
