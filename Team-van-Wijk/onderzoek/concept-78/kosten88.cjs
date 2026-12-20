const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
const data=require('fs').readFileSync(__dirname+'/tempo84-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(data.length,4);
// Concept 88. Eén vaste beslisregel onder beide kostenprofielen.
const C=require('./motor.cjs').CM.high;
const gold=P.markets[0],original=gold.S.orders;
assert.equal(gold.name,'XAU');
const M=new Map(gold.M.map(b=>[b.t,b]));
// Referentie zonder posities. Bereken de grens vóór opname van de huidige observatie.
function ratio(b,o){
 const bar=M.get(b.t+45*60000);
 if(!bar)return null;
 assert(o.type==='mkt'&&bar.t+900000===b.t+3600000);
 const d=Math.abs(b.c-o.sl);
 const expense=(gold.cfg.sp(bar)+gold.cfg.com*b.c)*C.k+Math.abs(o.sl)*C.slip;
 assert(d>0&&expense>0);
 return expense/d;
}
const recent=[],limit=new Map();
for(let i=0;i<gold.H.length;i++){
 const h=gold.H[i];
 const signals=original.call(gold.S,gold.H,i,gold.ctx,{target:10,pos:[]}).filter(o=>o.tag==='A');
 assert(signals.length<=1);
 if(!signals.length)continue;
 const r=ratio(h,signals[0]);
 if(r===null)continue;
 if(recent.length===60){
  assert(recent.at(-1).t<h.t);
  limit.set(h.t,recent.map(x=>x.r).sort((a,b)=>a-b)[44]);
  recent.shift();
 }
 recent.push({t:h.t,r});
}
let counts;
gold.S.orders=function(B,i,c,acct){
 const orders=original.call(this,B,i,c,acct);
 if(acct.target!==10)return orders;
 return orders.filter(o=>{
  if(o.tag!=='A')return true;
  counts.total++;
  const r=ratio(B[i],o);
  if(r===null){counts.missing++;return false}
  const bound=limit.get(B[i].t);
  if(bound===undefined){counts.warmup++;return true}
  if(r>bound){counts.expensive++;return false}
  return true;
 });
};
for(const {y,base} of data){
 const s=stats(),results=[],transitions={},totals={};
 counts={total:0,warmup:0,missing:0,expensive:0};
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
