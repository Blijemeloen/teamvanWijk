// Concept 120. Vergelijk doorlopende fase 1 en koppel uitvoeringen op tijdstip en richting.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {attach}=require('./zij116.cjs');
function run({P,phase,options,at,end,times,cost,auditStats,reset}){
 const gold=P.markets[0],old=gold.S;
 const cases={},trades={},trace121=process.argv[8]==='split';
 for(const [name,mode] of [['keep116','keep'],['midden118','middle']]){
  const refs=fs.readFileSync(__dirname+'/'+name+'-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
  let stats;
  gold.S=old;
  attach(gold,mode,times,()=>stats);
  for(const {y,annualPhase} of refs){
   stats={edits:0};reset();
   const audit={},book=[],s=auditStats();
   const r=phase(P,at(Date.UTC(y,0,1)),Math.min(Date.UTC(y+1,0,1),end),10,
    {...options(s),audit,book,trace121,preplan:true,expireGold:true,continueAfterTarget:true});
   assert.equal(r.res,0);
   assert.equal(+((audit.eq-100).toFixed(5)),annualPhase.net);
   assert.equal(stats.edits,annualPhase.edits);
   assert(s.maxRisico<=.9&&!s.over);
   const pnl=new Map(),index=new Map();
   for(const p of book){
    const value=p.net+p.d*p.u*(p.close-p.e);
    const key=[p.tag,p.t,p.d].join('/');
    if(trace121){assert(!index.has(key));index.set(key,p)}
    pnl.set(key,(pnl.get(key)||0)+value);
   }
   assert(Math.abs([...pnl.values()].reduce((v,x)=>v+x,0)-(audit.eq-100))<1e-7);
   if(trace121)(trades[y]??={})[mode]=index;
   (cases[y]??={})[mode]=pnl;
  }
 }
 gold.S=old;
 for(const [y,{keep,middle}] of Object.entries(cases)){
  if(trace121){
   const rows=require('./splits121.cjs').pair(trades[y].keep,trades[y].middle);
   console.log(JSON.stringify({y:+y,cost,rows},(k,v)=>typeof v==='number'?+v.toFixed(8):v));
   continue;
  }
  const rows={};
  for(const k of new Set([...keep.keys(),...middle.keys()])){
   const [tag,t]=k.split('/');
   const month=new Date(+t).toISOString().slice(0,7);
   const kind=keep.has(k)?middle.has(k)?'both':'removed':'new';
   const group=rows[[tag,month,kind].join('/')]??={tag,month,kind,n:0,base:0,trial:0};
   group.n++;group.base+=keep.get(k)||0;group.trial+=middle.get(k)||0;
  }
  console.log(JSON.stringify({y:+y,cost,rows:Object.values(rows)},(k,v)=>typeof v==='number'?+v.toFixed(7):v));
 }
}
module.exports={run};
