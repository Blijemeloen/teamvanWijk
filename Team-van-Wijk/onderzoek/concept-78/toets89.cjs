const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2],cap=+process.argv[3];
assert(cap===3.5&&process.argv[4]==='gaps');
const settle=process.argv[6]==='settle'||process.argv[6]==='reserve';
const reserve=process.argv[6]==='reserve';
const m15from=settle?require('../../../Cas van Wijk/onderzoek/o2/mt5c.cjs').load('BTCUSD','M15')[0].t:0;
const noChase=process.argv[6]==='fresh';
const delayTrend=noChase||process.argv[6]==='delay';
const proRata=process.argv[6]==='share';
const expireGold=process.argv[5]==='expire';
assert.equal(P.markets[0].name,'XAU');
function auditStats(){return {...stats(),attempts:0,shortfall:0,skippedBars:0,missed:0,missing:0,split:0,expired:0,events:[],invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0}}
for(let y=2023;y<=2026;y++){
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 const challenge=auditStats(),jaar=auditStats(),audit={},uitval={},starts=new Set();
 let ok=0;
 for(let q=0;q<61;q++){
  const t=a+DAY*Math.round((b-a)/DAY*q/60),until=t+90*DAY;
  starts.add(t);assert(until<=end);
  let start=t;
  for(const target of [10,5]){
   const r=start>=until?{res:0}:phase(P,at(start),until,target,{...options(challenge),settle,reserve,m15from,preplan:true,delayTrend,noChase,proRata,expireGold});
   if(r.res!==1){
    const why=(target===10?'fase1-':'fase2-')+(r.why||'tijd');
    uitval[why]=(uitval[why]||0)+1;break;
   }
   if(settle)assert(r.settled>=100+target);
   assert(r.days>=4&&r.t<until);
   if(target===5)ok++;
   start=(Math.floor(r.t/DAY)+1)*DAY;
  }
 }
 const annual=phase(P,at(a),Math.min(Date.UTC(y+1,0,1),end),1e9,{...options(jaar),audit,preplan:true,delayTrend,noChase,proRata,expireGold});
 assert(starts.size===61&&ok+Object.values(uitval).reduce((s,v)=>s+v,0)===61);
 assert(Math.max(challenge.maxRisico,jaar.maxRisico)<=.90000001);
 console.log(JSON.stringify({y,cost,cap,settle,reserve,m15from,delayTrend,noChase,proRata,expireGold,ok,uitval,challenge,jaar,rendement:annual.res===0?audit.eq-100:annual.why},
 (k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
