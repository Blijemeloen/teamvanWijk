const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2],cap=+process.argv[3];
assert(cap===3.5&&process.argv[4]==='gaps');
// Concept 100. Gelijke klok en gezamenlijke schaduw, alleen de toegelaten orders verschillen.
const settle=true,reserve=true,expireGold=true;
const refs=require('fs').readFileSync(__dirname+'/sluit98-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(refs.length,4);
const m15from=refs[0].m15from;
const saved=P.markets.map(m=>m.S);
assert.deepEqual(P.markets.map(m=>m.name),['XAU','BTC5']);
function auditStats(){return {...stats(),attempts:0,shortfall:0,skippedBars:0,missed:0,missing:0,split:0,expired:0,events:[],invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0}}
const mode='fase2';
const baseline=require('fs').readFileSync(__dirname+'/apart99-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.mode==='samen');
for(let y=2023;y<=2026;y++){
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 const challenge=auditStats(),jaar=auditStats(),audit={},uitval={},starts=new Set();
 let ok=0;const rows=[];
 for(let q=0;q<61;q++){
  const t=a+DAY*Math.round((b-a)/DAY*q/60),until=t+90*DAY;
  starts.add(t);assert(until<=end);
  let start=t;
  const book=[],net=[0,0],ref=baseline[y-2023].rows[q];
  const weights=P.markets.map(m=>m.w);

  const row={date:new Date(t).toISOString().slice(0,10),status:'ok'};
  rows.push(row);
  for(const target of [10,5]){
   if(target===5)for(let i=0;i<2;i++)if(net[i]<0)P.markets[i].w=weights[i]/2;
   const r=start>=until?{res:0}:phase(P,at(start),until,target,{...options(challenge),book:target===10?book:null,settle,reserve,m15from,preplan:true,expireGold});
   P.markets.forEach((m,i)=>m.w=weights[i]);
   if(r.res!==1){
    const why=(target===10?'fase1-':'fase2-')+(r.why||'tijd');
    row.status=why;uitval[why]=(uitval[why]||0)+1;break;
   }
   if(settle)assert(r.settled>=100+target);
   assert(r.days>=4&&r.t<until);
   if(target===10){
    for(const p of book)net[p.m]+=p.net+p.u*p.d*(p.close-p.e);
    assert(Math.abs(100+net[0]+net[1]-r.settled)<1e-6);
    row.net=net;
   }
   if(target===5)ok++;
   row[target===10?'first':'both']=1+Math.floor((r.t-t)/DAY);
   start=(Math.floor(r.t/DAY)+1)*DAY;
  }
  assert.equal(row.date,ref.date);
  assert.equal(row.first,ref.first);
  row.before=ref.status;
 }
 const annual=phase(P,at(a),Math.min(Date.UTC(y+1,0,1),end),1e9,{...options(jaar),audit,preplan:true,expireGold});
 assert(starts.size===61&&ok+Object.values(uitval).reduce((s,v)=>s+v,0)===61);
 assert(Math.max(challenge.maxRisico,jaar.maxRisico)<=.90000001);
 assert.equal(+((audit.eq-100).toFixed(5)),refs[y-2023].rendement);
 console.log(JSON.stringify({y,cost,mode,rows,ok,uitval,challenge,jaar,rendement:annual.res===0?audit.eq-100:annual.why},
 (k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
