// Concept 91. Na beide fases een nieuwe rekening, drie opeenvolgende blokken van 30 dagen.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats:basic,options:config}=require('./proef.cjs');
function stats(){return {...basic(),expired:0,invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0}}
function options(s){return {...config(s),preplan:true,expireGold:true}}
const cost=process.argv[2];
assert(+process.argv[3]===3.5 && process.argv[4]==='gaps');
const expected=require('fs').readFileSync(__dirname+'/verval90-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.cost===cost);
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
function summary(v){
 const a=v.slice().sort((x,y)=>x-y),n=a.length;
 return {n,median:(a[n>>1]+a[(n-1)>>1])/2,negative:a.filter(x=>x<0).length,
  five:a.filter(x=>x>=5).length,worst:a[0]};
}
for(const r of [1,.7,.5])for(const payout of [false,true]){
 const s=stats(),rows=[],blocks=[],calendar=[];
 for(const start of [...dates].sort((a,b)=>a-b)){
  const until=start+90*DAY;
  const row={start:new Date(start).toISOString().slice(0,10),net:[],months:{}};
  const points=new Map([[start,100]]);
  for(let m=1;m<=3;m++)points.set(start+m*30*DAY,null);
  const d=new Date(start),months=[];
  for(let m=d.getUTCMonth()+(d.getUTCDate()===1?0:1);;m++){
   const a=Date.UTC(d.getUTCFullYear(),m,1),b=Date.UTC(d.getUTCFullYear(),m+1,1);
   if(b>until)break;
   months.push([a,b]);
   if(a>start)points.set(a,null);
   points.set(b,null);
  }
  const limits=[...points.keys()].sort((a,b)=>a-b);
  let i=1,total=100;
  const measure=(t,eq,paid)=>{
   while(i<limits.length&&limits[i]<=t)points.set(limits[i++],total);
   total=eq+paid;
  };
  const o={...options(s),r,payout,measure,audit:{}};
  const x=phase(P,at(start),until,1e9,o);
  if(x.res<0){row.fail=x.why;row.day=1+Math.floor((x.t-start)/DAY)}
  else assert.equal(total,o.audit.eq+(o._paid||0));
  const stop=x.res<0?x.t:until;
  while(i<limits.length&&limits[i]<=stop)points.set(limits[i++],total);
  row.paid=o._paid||0;
  for(let m=1;m<=3;m++){
   const b=start+m*30*DAY;
   if(b>stop)break;
   const net=points.get(b)-points.get(b-30*DAY);
   blocks.push(net);row.net.push(net);
  }
  if(x.res===0)assert(Math.abs(row.net.reduce((a,b)=>a+b,100)-total)<1e-8);
  for(const [a,b] of months)if(b<=stop){
   const net=points.get(b)-points.get(a);
   row.months[new Date(a).toISOString().slice(0,7)]=net;
   calendar.push(net);
  }
  rows.push(row);
 }
 assert(s.maxRisico<=.9&&s.fills>0);
 console.log(JSON.stringify({cost,r,payout,passed,late,unique:dates.size,failed:rows.filter(x=>x.fail).length,
  withdrawals:rows.filter(x=>x.paid>0).length,s,blocks:summary(blocks),calendar:summary(calendar),
  distinct:new Set(rows.flatMap(x=>Object.keys(x.months))).size,rows},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
