const assert=require('node:assert/strict');
const {api,phase}=require('./motor.cjs');
const day=864e5;
function run(open,limit,dir=1){
 const M=Array.from({length:6},(_,i)=>{
  const o=i===5?open:100,c=i===4?100+dir*3:100;
  return {t:i*day,o,c,h:Math.max(o,c),l:Math.min(o,c)};
 });
 const {P}=api([{name:'test',M,H:M,w:1,cfg:{sf:0,com:0,swL:0,swS:0},
  S:{init(){return {}},orders(B,i){return i<4?[{type:'mkt',dir,sl:100-dir,risk:.9}]:[]}}}]);
 const stats={attempts:0,shortfall:0,dag:0,totaal:0};
 const x=phase(P,0,limit*day,10,{r:1,strictDays:true,settle:true,m15from:0,cost:'high',stats});
 return {x,stats};
}
for(const dir of [1,-1]){
 const success=run(100+dir*3,6,dir);
 assert.equal(success.x.t,5*day);
 assert(success.x.settled>=110&&success.x.days===4);
 assert.equal(run(100+dir*3,5,dir).x.res,0);
 const miss=run(100+dir*2.5,6,dir);
 assert.equal(miss.x.res,0);
 assert.equal(miss.stats.shortfall,1);
 assert.equal(run(100-dir*2,6,dir).x.res,-1);
}
console.log('Koop, verkoop, termijn, terugval en verliesgrens OK');
