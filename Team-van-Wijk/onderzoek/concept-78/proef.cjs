const assert=require('node:assert/strict');
const src='../../../Cas van Wijk/onderzoek/o2/';
const {MK}=require(src+'mkt.cjs'),{donH,combo}=require(src+'stratH.cjs');
const {gptA}=require(src+'stratA.cjs'),{wrap}=require(src+'cand2.cjs');
const {api,phase}=require('./motor.cjs');
const cost=process.argv[2],cap=+process.argv[3];
assert(['high','x3'].includes(cost)&&[3,3.5,4].includes(cap));
const DAY=864e5,end=Date.UTC(2026,11,19);
const trend=(N,U,tag)=>donH({N,X:24,sk:3,U,step:1,tf:0,both:false,tag});
const M=MK.XAU.M();
const resolution=['open150','stress150'].includes(process.argv[7])?
 require('./spread150.cjs').replace(M,require(src+'mt5.cjs').load('M5'),process.argv[7]):null;
const fine=process.argv[6]==='fine',align=process.argv[6]==='align',dedup=fine||align||process.argv[6]==='dedup';
const rawB=MK.BTC5.M();
const cut=dedup?require(src+'mt5c.cjs').load('BTCUSD','M15')[0].t:0;
const feed=dedup?require('./gelijk110.cjs').sync(M,rawB,cut,align):{G:M,B:rawB};
const {P}=api([{name:'XAU',H:MK.XAU.H(),M:feed.G,cfg:MK.XAU,w:1,
 S:combo([wrap(trend(48,4,'T'),.7),wrap(gptA({M,N:120,thr:2}),.8)])},
 {name:'BTC5',syncUntil:fine?feed.stats.change:0,H:MK.BTC5.H(),M:feed.B,cfg:MK.BTC5,w:.5,S:combo([wrap(trend(96,3,'B'),1)])}]);
if(dedup){
 P.feed=feed.stats;
 if(resolution)P.feed.resolution=resolution;
 if(fine)P.fineUntil=feed.stats.change;
 P.aligned=align;
 P.originalGold=M;
}
if(dedup||process.argv[6]==='clock'){
 const m15from=require(src+'mt5c.cjs').load('BTCUSD','M15')[0].t;
 P.hourAudit=require('./uren109.cjs').audit(P,m15from,end);
}
const rec=[],factor=new Map();
phase(P,0,end,1e9,{r:1,netRisk:true,noLimit:true,cost,eqCap:4.5/.7,rec});
for(let i=60;i<rec.length;i++){
 const mean=rec.slice(i-60,i).reduce((s,x)=>s+x[1],0)/60;
 if(rec[i-1][1]<mean)factor.set(rec[i][0],.5);
}
function options(stats){
 return {stats,gaps:process.argv[4]==="gaps",r:1,r2:.8,cost,guard:true,netRisk:true,eqCap:cap,fixedBudget:true,strictDays:true,
  sz:({bal,t})=>(bal<94?.1:bal<96?.25:bal<98?.4:bal<99.5?.7:1)*
   (factor.get(Math.floor(t/DAY))??1)*Math.min(1,100/bal)};
}
function stats(){return {gaps:0,dag:0,totaal:0,maxRisico:0,beperkt:0}}
const at=t=>P.T.findIndex(x=>x>=t);
if(require.main!==module){module.exports={P,phase,DAY,end,at,stats,options,factor};return}
for(let y=2023;y<=2026;y++){
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 const challenge=stats(),jaar=stats(),audit={},uitval={},starts=new Set();
 let ok=0;
 for(let q=0;q<61;q++){
  const t=a+DAY*Math.round((b-a)/DAY*q/60),until=t+90*DAY;
  starts.add(t);assert(until<=end);
  let start=t;
  for(const target of [10,5]){
   const r=start>=until?{res:0}:phase(P,at(start),until,target,options(challenge));
   if(r.res!==1){
    const why=(target===10?'fase1-':'fase2-')+(r.why||'tijd');
    uitval[why]=(uitval[why]||0)+1;break;
   }
   assert(r.days>=4&&r.t<until);
   if(target===5)ok++;
   start=(Math.floor(r.t/DAY)+1)*DAY;
  }
 }
 const annual=phase(P,at(a),Math.min(Date.UTC(y+1,0,1),end),1e9,{...options(jaar),audit});
 assert(starts.size===61&&ok+Object.values(uitval).reduce((s,v)=>s+v,0)===61);
 assert(Math.max(challenge.maxRisico,jaar.maxRisico)<=.90000001);
 console.log(JSON.stringify({y,cost,cap,ok,uitval,challenge,jaar,rendement:annual.res===0?audit.eq-100:annual.why},
 (k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
