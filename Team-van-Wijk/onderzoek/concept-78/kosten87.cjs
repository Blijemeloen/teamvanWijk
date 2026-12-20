const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
const data=require('fs').readFileSync(__dirname+'/tempo84-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(data.length,4);
// Concept 87. Eén vaste beslisregel onder beide kostenprofielen.
const C=require('./motor.cjs').CM.high;
const gold=P.markets[0],original=gold.S.orders;
assert.equal(gold.name,'XAU');
const M=new Map(gold.M.map(b=>[b.t,b]));
let counts;
gold.S.orders=function(B,i,c,acct){
 const orders=original.call(this,B,i,c,acct);
 if(acct.target!==10)return orders;
 return orders.filter(o=>{
  if(o.tag!=='A')return true;
  counts.total++;
  assert.equal(o.type,'mkt');
  const bar=M.get(B[i].t+45*60000);
  if(!bar){counts.missing++;return false}
  assert.equal(bar.t+900000,B[i].t+3600000);
  const px=B[i].c,distance=Math.abs(px-o.sl);
  const expense=(gold.cfg.sp(bar)+gold.cfg.com*px)*C.k+Math.abs(o.sl)*C.slip;
  assert(distance>0&&expense>0);
  if(expense>distance*.20){counts.expensive++;return false}
  return true;
 });
};
for(const {y,base} of data){
 const s=stats(),results=[],transitions={},totals={};
 counts={total:0,missing:0,expensive:0};
 for(const {date,status} of base.rows){
  let start=Date.parse(date),result='ok';
  const until=start+90*DAY;
  assert(until<=end);
  for(const target of [10,5]){
   const o=options(s);
   const x=start>=until?{res:0}:phase(P,at(start),until,target,o);
   if(x.res!==1){result=(target===10?'fase1':'fase2')+'-'+(x.why||'tijd');break}
   assert(x.days>=4&&x.t<until);
   start=(Math.floor(x.t/DAY)+1)*DAY;
  }
  results.push(result);
  const k=status+'>'+result;
  transitions[k]=(transitions[k]||0)+1;
  totals[result]=(totals[result]||0)+1;
 }
 assert(results.length===61&&s.maxRisico<=.9&&counts.total>0);
 console.log(JSON.stringify({cost,y,totals,transitions,s,counts,results}));
}
