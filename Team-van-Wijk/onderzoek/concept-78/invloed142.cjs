// Concept 142. Verifieer jaaruitkomsten en meet concentratie van de verandering.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {pair}=require('./splits121.cjs');
const H=3600000;
function audit(m,start,end,cut){
 const hours=new Map(),res={name:m.name,unusedForH1:0,full:0,partial:0,missing:0,differ:0,maxJump:0};
 for(const b of m.M){
  if(b.t<start||b.t>=end)continue;
  const t=Math.floor(b.t/H)*H;
  if(!hours.has(t))hours.set(t,[]);
  hours.get(t).push(b);
 }
 for(const b of m.H){
  if(b.t<start||b.t>=end)continue;
  const rows=hours.get(b.t);
  if(!rows){res.missing++;continue}
  hours.delete(b.t);
  let cursor=b.t,ok=true;
  for(const r of rows){
   if(r.t!==cursor)ok=false;
   cursor=r.t+(r.step??(m.name==='BTC5'&&r.t<cut?H/2:H/4));
  }
  if(!ok||cursor!==b.t+H){res.partial++;continue}
  res.full++;
  if(b.o!==rows[0].o||b.h!==Math.max(...rows.map(r=>r.h))||b.l!==Math.min(...rows.map(r=>r.l))||b.c!==rows.at(-1).c)res.differ++;
  for(const r of rows)res.maxJump=Math.max(res.maxJump,100*(r.h-r.l)/r.o);
 }
 for(const rows of hours.values())res.unusedForH1+=rows.length;
 return res;
}
function run({P,options,phase,at,end,cost,auditStats,reset,earlyAttach,setStats}){
 const names=['keep116','richting138','stilstand139','bevestig140','vasthouden141'];
 const refs=names.map(n=>fs.readFileSync(__dirname+'/'+n+'-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse));
 for(let k=0;k<4;k++){
  const y=k+2023,start=Date.UTC(y,0,1),stop=Math.min(end,Date.UTC(y+1,0,1));
  const priceCheck=P.markets.map(m=>audit(m,start,stop,P.fineUntil));
  const cases={};
  let base=null;
  for(const [j,name] of names.entries()){
   const ref=refs[j][k],counter={edits:0},s=auditStats(),audit={},book=[];
   reset();setStats(counter);
   const undo=j?earlyAttach(start,ref.earlyRule):null;
   const result=phase(P,at(start),stop,10,{...options(s),audit,book,trace121:true,preplan:true,expireGold:true,continueAfterTarget:true});
   if(undo)undo();
   assert.equal(result.res,0);
   assert.equal(+((audit.eq-100).toFixed(5)),ref.annualPhase.net);
   assert.equal(counter.edits,ref.annualPhase.edits);
   assert(!s.over&&s.maxRisico<=.80000001);
   const index=new Map(book.map(p=>[[p.tag,p.t,p.d].join('/'),p]));
   assert.equal(index.size,book.length);
   const net=book.reduce((v,p)=>v+p.net+p.d*p.u*(p.close-p.e),0);
   assert(Math.abs(net-audit.eq+100)<1e-7);
   if(!base)base=index;
   const rows=pair(base,index);
   assert(Math.abs(rows.reduce((v,r)=>v+r.delta,0)-net+refs[0][k].annualPhase.net)<1e-5);
   cases[name]={net,rows:rows.filter(r=>Math.abs(r.delta)>1e-8)};
  }
  console.log(JSON.stringify({y,cost,priceCheck,cases},(k,v)=>typeof v==='number'?+v.toFixed(7):v));
 }
}
module.exports={run};
