// Concept 81. Na beide fases een nieuwe rekening, drie opeenvolgende blokken van 30 dagen.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5 && process.argv[4]==='gaps');
const expected=require('fs').readFileSync(__dirname+'/gaps.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.cost===cost);
assert.equal(expected.length,4);
const next=t=>(Math.floor(t/DAY)+1)*DAY;
const dates=new Set(),challenge=stats();
let passed=0,late=0;
for(const {y,ok} of expected){
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 let n=0;
 for(let q=0;q<61;q++){
  const t=a+DAY*Math.round((b-a)/DAY*q/60),until=t+90*DAY;
  const first=phase(P,at(t),until,10,options(challenge));
  if(first.res!==1||next(first.t)>=until)continue;
  const second=phase(P,at(next(first.t)),until,5,options(challenge));
  if(second.res!==1)continue;
  assert(first.days>=4&&second.days>=4);
  n++;passed++;
  const start=next(second.t);
  if(start+90*DAY>end)late++;else dates.add(start);
 }
 assert.equal(n,ok);
}
assert(challenge.maxRisico<=.9);
for(const r of [1,.7,.5])for(const payout of [false,true]){
 const s=stats(),rows=[],blocks=[];
 for(const start of [...dates].sort((a,b)=>a-b)){
  const row={start:new Date(start).toISOString().slice(0,10),net:[]};
  // Herstart steeds vanaf dezelfde eerste dag voor cumulatieve saldi inclusief opnames.
  let previous=100;
  for(let m=1;m<=3;m++){
   const o={...options(s),r,payout,audit:{}};
   const x=phase(P,at(start),start+30*m*DAY,1e9,o);
   if(x.res<0){row.fail=x.why;row.day=1+Math.floor((x.t-start)/DAY);break}
   assert.equal(x.res,0);
   const total=o.audit.eq+(o._paid||0);
   blocks.push(total-previous);row.net.push(total-previous);previous=total;
  }
  rows.push(row);
 }
 assert(s.maxRisico<=.9);
 blocks.sort((a,b)=>a-b);
 const n=blocks.length;
 console.log(JSON.stringify({cost,r,payout,passed,late,unique:dates.size,failed:rows.filter(x=>x.fail).length,
  s,n,median:(blocks[n>>1]+blocks[(n-1)>>1])/2,negative:blocks.filter(x=>x<0).length,
  five:blocks.filter(x=>x>=5).length,worst:blocks[0],rows},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
