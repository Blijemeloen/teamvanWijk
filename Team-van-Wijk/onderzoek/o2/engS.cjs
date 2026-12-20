// FTMO 2-Step / funded op MT5-balken met echte spread (balken = bied; vraag = bied + spread). Commissie per round trip als fractie (com), extra slip op stops (slip, fractie).
// Long koopt tegen vraag, verkoopt tegen bied. Short andersom. Equity: long op bied, short op vraag.
const DAY=864e5;
const COSTS={real:{com:.00003,slip:.00002,spx:1,swL:.0002,swS:.00005},high:{com:.00008,slip:.00006,spx:1.5,swL:.0003,swS:.0001},x3:{com:.00015,slip:.0001,spx:2,swL:.0004,swS:.0002}};
function phase(B,S,ctx,i0,tEnd,target,o){i0=Math.max(i0,1);const C=COSTS[o.cost||'real'];let bal=100,pos=[],days=new Set(),orders=[],ref=100,cur=-1,stopDay=-1,last=null;
 const spr=b=>Math.max(b.sp||0,o.minSp??8)/100*C.spx;
 for(let i=i0;i<B.length&&B[i].t<tEnd;i++){const b=B[i],dy=Math.floor(b.t/DAY),s=spr(b);
  if(dy!==cur){if(cur>=0){const nd=dy-cur;const tri=new Date(b.t).getUTCDay()===4?2:0;for(const p of pos)bal-=p.u*B[i-1].c*(p.d>0?C.swL:C.swS)*(nd+tri);
    if(o.payout){o._last=o._last??dy;const pb=100+(o.pbuf||0);if(dy-o._last>=14&&bal>pb){o._paid=(o._paid||0)+(bal-pb);bal=pb;o._last=dy}}}
   cur=dy;const ps=spr(B[i-1]);ref=Math.max(bal,bal+pos.reduce((t,p)=>t+p.u*((p.d>0?B[i-1].c:B[i-1].c+ps)-p.e)*p.d,0))}
  if(i===i0)orders=S.orders(B,i-1,ctx,{bal,eq:bal,pos,ph:target,ref})||[];
  for(const od of (stopDay===dy?[]:orders)){let px=null;const L=od.dir>0;
   if(od.type==='mkt')px=L?b.o+s:b.o;
   else if(od.type==='stop'){if(L&&b.h+s>=od.px)px=Math.max(od.px,b.o+s)*(1+C.slip);if(!L&&b.l<=od.px)px=Math.min(od.px,b.o)*(1-C.slip)}
   else if(od.type==='limit'){if(L&&b.l+s<od.px)px=Math.min(od.px,b.o+s);if(!L&&b.h>od.px)px=Math.max(od.px,b.o)}
   if(px==null)continue;const dist=Math.abs(px-od.sl);if(!(dist>0)||(L?od.sl>=px:od.sl<=px))continue;
   let f=1;if(o.brake&&bal<100-o.brake)f=o.bf??.5;const open=pos.reduce((t,p)=>t+Math.max(0,p.u*(p.e-p.sl)*p.d),0);let rk=Math.min(.9,(od.risk??1)*((target===5&&o.r2)?o.r2:o.r)*f)*bal/100;if(o.cap)rk=Math.min(rk,o.cap-open);if(rk<=.02)continue;
   const u=rk/dist;bal-=u*px*C.com;pos.push({d:od.dir,e:px,sl:od.sl,tp:od.tp,u,i,t:b.t,tag:od.tag,ent:px,x:od.x||{}});days.add(dy)}
  let worst=bal;for(const p of pos){const adv=p.d>0?Math.max(b.l,p.sl):Math.min(b.h+s,p.sl);worst+=p.u*(adv-p.e)*p.d}
  if(!o.noLimit&&(worst<=ref-5||worst<=90))return {res:-1,t:b.t,why:worst<=90?'max':'dag',bal};
  const keep=[];for(const p of pos){const L=p.d>0;const hitSL=L?b.l<=p.sl:b.h+s>=p.sl,hitTP=p.tp&&(L?b.h>p.tp:b.l+s<p.tp);
   if(hitSL){const x=L?Math.min(p.sl,b.o)*(1-C.slip):Math.max(p.sl,b.o+s)*(1+C.slip);bal+=p.u*(x-p.e)*p.d;continue}
   if(hitTP&&!(o.noSameTP&&p.i===i)){bal+=p.u*(p.tp-p.e)*p.d;continue}keep.push(p)}pos=keep;
  const mark=p=>p.d>0?b.c:b.c+s;const eq=bal+pos.reduce((t,p)=>t+p.u*(mark(p)-p.e)*p.d,0);
  if(eq>=100+target){bal=eq;pos=[];const extra=Math.max(0,4-days.size);return {res:1,t:b.t+extra*1.4*DAY}}
  if(S.manage)for(const p of pos){const ns=S.manage(B,i,p,ctx);if(ns!=null)p.sl=p.d>0?Math.max(p.sl,ns):Math.min(p.sl,ns)}
  if(S.exit)pos=pos.filter(p=>{if(S.exit(B,i,p,ctx)){bal+=p.u*(mark(p)-p.e)*p.d;return false}return true});
  orders=S.orders(B,i,ctx,{bal,eq,pos,ph:target,ref})||[]}
 return {res:0,bal}}
function challenge(B,S,ctx,s,t0,o){const tEnd=t0+90*DAY;const a=phase(B,S,ctx,s,tEnd,10,o);if(a.res!==1)return {ok:false,why:a.res<0?'f1-'+a.why:'f1-tijd'};
 const t2=(Math.floor(a.t/DAY)+1)*DAY;let s2=s;while(s2<B.length&&B[s2].t<t2)s2++;if(s2>=B.length||B[s2].t>=tEnd)return {ok:false,why:'f1-laat'};const c=phase(B,S,ctx,s2,tEnd,5,o);
 if(c.res!==1)return {ok:false,why:c.res<0?'f2-'+c.why:'f2-tijd'};return {ok:true,d:(c.t-t0)/DAY}}
function starts(B,y,n=61){const a=Date.UTC(y,0,1),last=B.at(-1).t-90*DAY,b=Math.min(Date.UTC(y,11,31),last);if(b<a)return [];const out=[];let j=0;
 for(let k=0;k<n;k++){const t0=a+Math.round((b-a)/DAY*k/(n-1))*DAY;while(j<B.length&&B[j].t<t0)j++;out.push({s:j,t0})}return out}
function evalS(B,St,o,years=[2023,2024,2025,2026]){const ctx=St.init(B,o);const R={};for(const y of years){let ok=0,why={},ds=[];for(const {s,t0} of starts(B,y)){const r=challenge(B,St,ctx,s,t0,o);if(r.ok){ok++;ds.push(r.d)}else why[r.why]=(why[r.why]||0)+1}ds.sort((a,b)=>a-b);R[y]={ok,why,med:ds[ds.length>>1]}}return R}
function fund(B,St,o,m=12,from=2023,to=2026){const ctx=St.init(B,o);let n=0,out=0,paid=0;for(let t0=Date.UTC(from,0,1);t0<Date.UTC(to,0,1);t0+=7*DAY){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>B.at(-1).t)continue;let i0=0;while(B[i0].t<t0)i0++;const oo={...o,payout:true};const x=phase(B,St,ctx,i0,tEnd,1e9,oo);n++;if(x.res===-1)out++;paid+=oo._paid||0}return {n,out:out/n,pm:paid/n/m}}
module.exports={phase,challenge,starts,evalS,fund,COSTS};
