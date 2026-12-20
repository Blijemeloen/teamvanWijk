// Beslissen op H1-slot, uitvoeren op M15-balken binnen het volgende uur (juiste volgorde van vulling/stop/doel). Echte spread per M15-bar.
const DAY=864e5,HR=36e5;const {COSTS}=require('./engS.cjs');
function subIndex(B,M){const idx=new Int32Array(B.length+1);let j=0;for(let i=0;i<B.length;i++){while(j<M.length&&M[j].t<B[i].t)j++;idx[i]=j}idx[B.length]=M.length;return idx}
function phase(B,M,SI,S,ctx,i0,tEnd,target,o){i0=Math.max(i0,1);const C=COSTS[o.cost||'real'];let bal=100,pos=[],days=new Set(),orders=[],ref=100,cur=-1,stopDay=-1;
 const spr=b=>Math.max(b.sp||0,o.minSp??8)/100*C.spx;orders=S.orders(B,i0-1,ctx,{bal,eq:bal,pos,ph:target,ref})||[];
 for(let i=i0;i<B.length&&B[i].t<tEnd;i++){const a0=SI[i],a1=SI[i+1];const subs=a1>a0&&M[a1-1].t<B[i].t+HR?M.slice(a0,a1):[B[i]];
  for(const b of subs){const dy=Math.floor(b.t/DAY),s=spr(b);
   if(dy!==cur){if(cur>=0){const nd=dy-cur,tri=new Date(b.t).getUTCDay()===4?2:0;for(const p of pos)bal-=p.u*b.o*(p.d>0?C.swL:C.swS)*(nd+tri);
     if(o.payout){o._last=o._last??dy;const pb=100+(o.pbuf||0);if(dy-o._last>=14&&bal>pb){o._paid=(o._paid||0)+(bal-pb);bal=pb;o._last=dy}}}
    cur=dy;ref=Math.max(bal,bal+pos.reduce((t,p)=>t+p.u*((p.d>0?b.o:b.o+s)-p.e)*p.d,0))}
   const filled=[];for(const od of orders){if(od._done)continue;let px=null;const L=od.dir>0;
    if(od.type==='mkt')px=L?b.o+s:b.o;else if(od.type==='stop'){if(L&&b.h+s>=od.px)px=Math.max(od.px,b.o+s)*(1+C.slip);if(!L&&b.l<=od.px)px=Math.min(od.px,b.o)*(1-C.slip)}
    else if(od.type==='limit'){if(L&&b.l+s<od.px)px=Math.min(od.px,b.o+s);if(!L&&b.h>od.px)px=Math.max(od.px,b.o)}
    if(px==null)continue;od._done=true;if(od.oco)orders.forEach(x=>{if(x.oco===od.oco)x._done=true});const dist=Math.abs(px-od.sl);if(!(dist>0)||(L?od.sl>=px:od.sl<=px))continue;
    let f=1;if(o.brake&&bal<100-o.brake)f=o.bf??.5;let rk=Math.min(.9,(od.risk??1)*((target===5&&o.r2)?o.r2:o.r)*f)*bal/100;if(rk<=.02)continue;
    const u=rk/dist;bal-=u*px*C.com;const p={d:od.dir,e:px,sl:od.sl,tp:od.tp,u,i,t:b.t,tag:od.tag,ent:px,x:od.x||{},fresh:b.t};pos.push(p);days.add(dy)}
   let worst=bal;for(const p of pos){const adv=p.d>0?Math.max(b.l,p.sl):Math.min(b.h+s,p.sl);worst+=p.u*(adv-p.e)*p.d}
   if(!o.noLimit&&(worst<=ref-5||worst<=90))return {res:-1,t:b.t,why:worst<=90?'max':'dag',bal};
   const keep=[];for(const p of pos){const L=p.d>0;const hitSL=L?b.l<=p.sl:b.h+s>=p.sl,hitTP=p.tp&&(L?b.h>p.tp:b.l+s<p.tp)&&p.fresh!==b.t;
    if(hitSL){const x=L?Math.min(p.sl,b.o)*(1-C.slip):Math.max(p.sl,b.o+s)*(1+C.slip);bal+=p.u*(x-p.e)*p.d;continue}
    if(hitTP){bal+=p.u*(p.tp-p.e)*p.d;continue}keep.push(p)}pos=keep;
   const eq=bal+pos.reduce((t,p)=>t+p.u*((p.d>0?b.c:b.c+s)-p.e)*p.d,0);
   if(eq>=100+target){const extra=Math.max(0,4-days.size);return {res:1,t:b.t+extra*1.4*DAY}}}
  const b=B[i],s=spr(subs.at(-1));const mark=p=>p.d>0?b.c:b.c+s;const eq=bal+pos.reduce((t,p)=>t+p.u*(mark(p)-p.e)*p.d,0);
  if(S.manage)for(const p of pos){const ns=S.manage(B,i,p,ctx);if(ns!=null)p.sl=p.d>0?Math.max(p.sl,ns):Math.min(p.sl,ns)}
  if(S.exit)pos=pos.filter(p=>{if(S.exit(B,i,p,ctx)){bal+=p.u*(mark(p)-p.e)*p.d;return false}return true});
  orders=S.orders(B,i,ctx,{bal,eq,pos,ph:target,ref})||[]}
 return {res:0,bal}}
function mk(B,M){const SI=subIndex(B,M);
 const challenge=(S,ctx,s,t0,o)=>{const tEnd=t0+90*DAY;const a=phase(B,M,SI,S,ctx,s,tEnd,10,o);if(a.res!==1)return {ok:false,why:a.res<0?'f1-'+a.why:'f1-tijd'};
  const t2=(Math.floor(a.t/DAY)+1)*DAY;let s2=s;while(s2<B.length&&B[s2].t<t2)s2++;if(s2>=B.length||B[s2].t>=tEnd)return {ok:false,why:'f1-laat'};const c=phase(B,M,SI,S,ctx,s2,tEnd,5,o);
  if(c.res!==1)return {ok:false,why:c.res<0?'f2-'+c.why:'f2-tijd'};return {ok:true,d:(c.t-t0)/DAY}};
 const starts=(y,n=61)=>{const a=Date.UTC(y,0,1),last=B.at(-1).t-90*DAY,b=Math.min(Date.UTC(y,11,31),last);const out=[];let j=0;for(let k=0;k<n;k++){const t0=a+Math.round((b-a)/DAY*k/(n-1))*DAY;while(j<B.length&&B[j].t<t0)j++;out.push({s:j,t0})}return out};
 const evalM=(St,o,years=[2023,2024,2025,2026])=>{const ctx=St.init(B,o);const R={};for(const y of years){let ok=0,why={},ds=[];for(const {s,t0} of starts(y)){const r=challenge(St,ctx,s,t0,o);if(r.ok){ok++;ds.push(r.d)}else why[r.why]=(why[r.why]||0)+1}ds.sort((a,b)=>a-b);R[y]={ok,why,med:ds[ds.length>>1]}}return R};
 const fundM=(St,o,m=12,from=2023,to=2026)=>{const ctx=St.init(B,o);let n=0,out=0,paid=0;for(let t0=Date.UTC(from,0,1);t0<Date.UTC(to,0,1);t0+=7*DAY){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>B.at(-1).t)continue;let i0=0;while(B[i0].t<t0)i0++;const oo={...o,payout:true};const x=phase(B,M,SI,St,ctx,i0,tEnd,1e9,oo);n++;if(x.res===-1)out++;paid+=oo._paid||0}return {n,out:out/n,pm:paid/n/m}};
 return {evalM,fundM}}
module.exports={mk};
