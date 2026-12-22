// Ronde 94: snelle M5-proef. Regel levert orders per dag; hier uitvoering en kosten. Alles in servertijd (New York + 7 uur).
const {load}=require('../o2/mt5.cjs'),{m5}=require('../o2/mktX.cjs'),{MK}=require('../o2/mkt.cjs');const DAY=864e5,MIN=6e4;
const CM={real:[1,.00002],high:[1.6,.00006],x3:[2.5,.0001]};
const EXT={US500:['US500-fut',.0001,0],US100:['US100-fut',.0001,0],EURUSD:['EURUSD-dukascopy',.00003,.00003],USDJPY:['USDJPY-dukascopy',.00003,.00003],XAGUSD:['XAGUSD-oanda',.0006,0],USOIL:['USOIL-oanda',.0004,0],GBPJPY:['GBPJPY-oanda',.0001,.00003]};
const SW_={XAU:[.0002,.00005],BTC5:[.0006,.0006],US500:[.00016,.00006],US100:[.00016,.00006],EURUSD:[.00008,.00002],USDJPY:[0,.0002],XAGUSD:[.0002,.0001],USOIL:[.0002,.0002],GBPJPY:[0,.0002]};
// Ronde 97: oud=true neemt OANDA-goud vanaf 2006 (oud/laad.cjs) met de spread van nu (0,4 bp).
function market(n,oud){let B,com;if(oud){if(n!=='XAU')throw Error('oud alleen voor goud');B=require('../oud/laad.cjs').csv('XAU_M5',0,1e15).map(b=>({...b,s:.00004*b.c}));com=.00003}
 else if(n==='XAU'){B=load('M5').map(b=>({...b,s:Math.max(b.sp||0,8)/100}));com=.00003}
 else if(n==='BTC5'){B=MK.BTC5.M().map(b=>({...b,s:MK.BTC5.sp(b),v:b.v||1}));com=.00005}
 else{const [f,sf,c]=EXT[n];B=m5(f+'_M5_servertijd.csv').map(b=>({...b,s:sf*b.c}));com=c}
 // dagindeling + ATR over 288 balken + VWAP vanaf dagopening
 const SW=Date.UTC(2024,0,23,6,15);for(const b of B)b.len=n==='BTC5'?(b.t<SW?30:15):5;// balklengte in minuten
 const days=[];let q=0,a=0,pv=0,vv=0;const tr=[];B.forEach((b,i)=>{const d=Math.floor(b.t/DAY);b.m=(b.t-d*DAY)/MIN;if(!days.length||days.at(-1).d!==d){days.push({d,i0:i,i1:i,o:b.o,h:b.h,l:b.l,c:b.c});pv=vv=0}
  const D=days.at(-1);D.i1=i;D.h=Math.max(D.h,b.h);D.l=Math.min(D.l,b.l);D.c=b.c;const p=i?B[i-1].c:b.o,x=Math.max(b.h,p)-Math.min(b.l,p);tr.push(x);q+=x;if(tr.length>288)q-=tr[tr.length-289];b.atr=q/Math.min(tr.length,288);const w=Math.max(1,b.v||1);pv+=w*(b.h+b.l+b.c)/3;vv+=w;b.vw=pv/vv;b.di=days.length-1});
 return {n,B,days:days.map(D=>({...D,wd:new Date(D.d*DAY).getUTCDay()})),com}}
// order: {i (eerste balk waarop hij actief is), type:'mkt'|'stop'|'limit', d, px, sl, tp, be (R), exit(i,b)->bool op slot, iEnd (sluit op slot van die balk), until (laatste balk om te vullen), oco}
function run(mk,orders,cost){const {B,com}=mk,[k,slip]=CM[cost],out=[];const groups=new Map();for(const o of orders){const g=o.g??Symbol();if(!groups.has(g))groups.set(g,[]);groups.get(g).push(o)}
 for(const G of groups.values()){let f=null;const a=Math.min(...G.map(o=>o.i)),z=Math.max(...G.map(o=>o.until??o.i));
  for(let i=a;i<=z&&i<B.length&&!f;i++){const b=B[i],s=b.s*k;for(const o of G){if(i<o.i||i>(o.until??o.i))continue;const L=o.d>0;let p=null;if(o.type==='mkt')p=(L?b.o+s:b.o)*(1+o.d*slip);else if(o.type==='stop'){if(L&&b.h+s>=o.px)p=Math.max(o.px,b.o+s)*(1+slip);if(!L&&b.l<=o.px)p=Math.min(o.px,b.o)*(1-slip)}else{if(L&&b.l+s<o.px)p=Math.min(o.px,b.o+s);if(!L&&b.h>o.px)p=Math.max(o.px,b.o)}
   if(p!=null){f={o,p,i};break}}}
  if(!f)continue;const {o,p}=f,d=o.d,L=d>0,dist=Math.abs(p-o.sl);if(!(dist>0)||(L?o.sl>=p:o.sl<=p))continue;let sl=o.sl,x=null,i=f.i;const tp=o.R?p+d*o.R*dist:o.tp;
  for(;i<B.length;i++){const b=B[i],s=b.s*k;if(L?b.l<=sl:b.h+s>=sl){x=(L?Math.min(sl,i===f.i?sl:b.o):Math.max(sl,i===f.i?sl:b.o+s))*(1-d*slip);break}
   if(tp!=null&&i>f.i&&(L?b.h>tp:b.l+s<tp)){x=tp;break}
   if(o.be&&(L?b.h-p:p-b.l-s)>=o.be*dist)sl=L?Math.max(sl,p):Math.min(sl,p);
   if(o.trail){const ns=o.trail(i,b);if(ns!=null)sl=L?Math.max(sl,ns):Math.min(sl,ns)}
   if(i>=o.iEnd||(o.exit&&o.exit(i,b))||i===B.length-1){x=(L?b.c:b.c+s)*(1-d*slip);break}}
  // nachtrente per nacht, zelfde tarieven als o2/mkt.cjs en o2/mktX.cjs; goud/CFD: woensdag op donderdag driedubbel
  const tx=B[Math.min(i,B.length-1)].t,sw=SW_[mk.n][L?0:1];let nn=0;if(sw)for(let q=Math.floor(B[f.i].t/DAY)+1;q<=Math.floor(tx/DAY);q++){const w=new Date(q*DAY).getUTCDay();nn+=mk.n==='BTC5'?1:w%6===0?0:w===4?3:1}
  out.push({t:B[f.i].t,tx,d,bp:((x-p)*d/p-com*k-sw*nn)*1e4,R:((x-p)*d-p*com*k-p*sw*nn)/dist,dist:dist/p,win:(x-p)*d-p*com*k-p*sw*nn>0})}
 return out}
const yr=t=>new Date(t).getUTCFullYear();
function stat(T,ys){const x=T.filter(q=>!ys||ys.includes(yr(q.t))).map(q=>q.R),n=x.length;if(n<2)return {n,m:0,t:0};const m=x.reduce((a,b)=>a+b,0)/n,sd=Math.sqrt(x.reduce((a,b)=>a+(b-m)**2,0)/(n-1));return {n,m,t:m/(sd/Math.sqrt(n)||1),win:T.filter(q=>(!ys||ys.includes(yr(q.t)))&&q.win).length/n}}
module.exports={market,run,stat,yr,CM};
