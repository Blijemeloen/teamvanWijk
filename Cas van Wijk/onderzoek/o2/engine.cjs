// FTMO 2-Step: fase 1 (+10%) en fase 2 (+5%) samen binnen 90 kalenderdagen. Dagverlies 5%, max verlies 10% (statisch), min. 4 handelsdagen per fase.
// Strategie: S.init(B) -> ctx; S.orders(B,i,ctx,acct) na slot van dag i -> orders voor dag i+1; S.manage(B,i,pos,ctx) na slot -> nieuwe sl.
// Order: {dir:1|-1, type:'mkt'|'stop'|'limit', px, sl, tp?, risk?(fractie van 1), tag}
const DAY=864e5;
const COST={base:{rt:.00012,slip:0,swL:.0002,swS:.00005},high:{rt:.00025,slip:.0001,swL:.0003,swS:.0001},x3:{rt:.00036,slip:.0002,swL:.0004,swS:.0002}};
function runPhase(B,S,ctx,i0,iEnd,target,o){const C=COST[o.cost||'base'];let bal=100,pos=[],days=new Set(),orders=S.orders(B,i0-1,ctx,{bal,eq:bal,pos})||[];
 for(let i=i0;i<=iEnd;i++){const b=B[i],pc=B[i-1].c,nights=Math.round(b.k-B[i-1].k);
  const eqStart=bal+pos.reduce((s,p)=>s+p.u*(pc-p.e)*p.d,0),ref=Math.max(bal,eqStart);
  // swap
  for(const p of pos)bal-=p.u*pc*(p.d>0?C.swL:C.swS)*nights;
  // nieuwe orders uitvoeren
  for(const od of orders){let px=null;if(od.type==='mkt')px=b.o;else if(od.type==='stop'){if(od.dir>0&&b.h>=od.px)px=Math.max(od.px,b.o);if(od.dir<0&&b.l<=od.px)px=Math.min(od.px,b.o)}else if(od.type==='limit'){if(od.dir>0&&b.l<=od.px)px=Math.min(od.px,b.o);if(od.dir<0&&b.h>=od.px)px=Math.max(od.px,b.o)}
   if(px==null)continue;const dist=Math.abs(px-od.sl);if(!(dist>0)||(od.dir>0?od.sl>=px:od.sl<=px))continue;const open=pos.reduce((t,p)=>t+Math.max(0,p.u*(p.e-p.sl)*p.d),0);let riskPct=Math.min(.9,(od.risk??1)*o.r)*bal/100;if(o.cap){riskPct=Math.min(riskPct,o.cap-open)}if(riskPct<=0.05)continue;const u=riskPct/dist;
   bal-=u*px*C.rt;pos.push({d:od.dir,e:px,sl:od.sl,tp:od.tp,u,i,tag:od.tag,ent:px});days.add(i)}
  // intraday: slechtste geval eerst (stop vóór doel), equity-dieptepunt
  let worst=bal;for(const p of pos){const adv=p.d>0?Math.max(b.l,p.sl):Math.min(b.h,p.sl);worst+=p.u*(adv-p.e)*p.d}
  if(worst<=ref-5||worst<=90){return {res:-1,i}}
  const keep=[];for(const p of pos){const hitSL=p.d>0?b.l<=p.sl:b.h>=p.sl;const hitTP=p.tp&&(p.d>0?b.h>=p.tp:b.l<=p.tp);
   if(hitSL){const x=p.d>0?Math.min(p.sl,b.o)-p.sl*C.slip:Math.max(p.sl,b.o)+p.sl*C.slip;bal+=p.u*(x-p.e)*p.d;days.add(i);continue}
   if(hitTP){bal+=p.u*(p.tp-p.e)*p.d;days.add(i);continue}keep.push(p)}pos=keep;
  let eq=bal+pos.reduce((s,p)=>s+p.u*(b.c-p.e)*p.d,0);
  if(eq>=100+target){for(const p of pos)bal+=p.u*(b.c-p.e)*p.d-p.u*b.c*C.slip;pos=[];if(bal>=100+target){const td=days.size;return {res:1,i:i+Math.max(0,4-td)}}}
  for(const p of pos){const ns=S.manage?S.manage(B,i,p,ctx):p.sl;if(ns!=null)p.sl=p.d>0?Math.max(p.sl,ns):Math.min(p.sl,ns)}
  if(S.exit)pos=pos.filter(p=>{if(S.exit(B,i,p,ctx)){bal+=p.u*(b.c-p.e)*p.d-p.u*b.c*C.slip;return false}return true});
  orders=S.orders(B,i,ctx,{bal,eq,pos})||[]}
 return {res:0}}
function challenge(B,S,ctx,s,o){const endK=B[s].k0+90;let iEnd=B.findIndex((b,j)=>j>=s&&b.k>endK)-1;if(iEnd<0)iEnd=B.length-1;
 const p1=runPhase(B,S,ctx,s,iEnd,10,o);if(p1.res!==1)return {ok:false,why:p1.res<0?'f1-limiet':'f1-tijd'};
 const s2=p1.i+2;if(s2>iEnd)return {ok:false,why:'f1-laat'};const p2=runPhase(B,S,ctx,s2,iEnd,5,o);if(p2.res!==1)return {ok:false,why:p2.res<0?'f2-limiet':'f2-tijd'};
 return {ok:true,days:B[p2.i].k-B[s].k0}}
// 61 verspreide starts per jaar (kalenderdagen), alleen als 90 dagen data volgen
function starts(B,year,n=61){const a=Date.UTC(year,0,1)/DAY,last=B.at(-1).k-90,b=Math.min(Date.UTC(year,11,31)/DAY,last);if(b<a)return [];const out=[];
 for(let j=0;j<n;j++){const k0=Math.round(a+(b-a)*j/(n-1));const s=B.findIndex(x=>x.k>=k0);if(s>0)out.push({s,k0})}return out}
function evalYears(B,S,o,years=[2023,2024,2025,2026]){const ctx=S.init(B,o);const R={};for(const y of years){const st=starts(B,y);let ok=0,why={};
 for(const {s,k0} of st){B[s].k0=k0;const r=challenge(B,S,ctx,s,o);if(r.ok)ok++;else why[r.why]=(why[r.why]||0)+1}R[y]={ok,n:st.length,why}}return R}
module.exports={runPhase,challenge,starts,evalYears,COST};
