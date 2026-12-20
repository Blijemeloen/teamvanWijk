// FTMO 2-Step op uurbalken. Fase 1 +10%, fase 2 +5%, samen binnen 90 kalenderdagen. Dagverlies 5% (t.o.v. max(saldo,equity) bij begin servertijd-dag), max 10% statisch.
// Min. 4 handelsdagen per fase. Fase 2 begint de dag na het halen van fase 1.
const HR=36e5,DAY=864e5;
const COST={base:{rt:.00012,slip:0,swL:.0002,swS:.00005},high:{rt:.00025,slip:.0001,swL:.0003,swS:.0001},x3:{rt:.0004,slip:.0002,swL:.0004,swS:.0002}};
function phase(B,S,ctx,i0,tEnd,target,o){const C=COST[o.cost||'base'];let bal=100,pos=[],days=new Set(),orders=[],ref=100,cur=-1,stopDay=-1;
 for(let i=i0;i<B.length&&B[i].t<tEnd;i++){const b=B[i],dy=Math.floor(b.t/DAY);
  if(dy!==cur){if(cur>=0){const ndays=dy-cur;for(const p of pos){const tri=(new Date(b.t).getUTCDay()===4)?2:0;bal-=p.u*B[i-1].c*(p.d>0?C.swL:C.swS)*(ndays+tri)}}if(o.payout&&cur>=0){o._last=o._last??dy;const pb=100+(o.pbuf||0);if(dy-o._last>=14&&bal>pb){o._paid=(o._paid||0)+(bal-pb);bal=pb;o._last=dy}}cur=dy;ref=Math.max(bal,bal+pos.reduce((s,p)=>s+p.u*(B[i-1].c-p.e)*p.d,0))}
  if(i===i0)orders=S.orders(B,i-1,ctx,{bal,eq:bal,pos,ph:target})||[];
  for(const od of (stopDay===dy?[]:orders)){let px=null;if(od.type==='mkt')px=b.o;else if(od.type==='stop'){if(od.dir>0&&b.h>=od.px)px=Math.max(od.px,b.o);if(od.dir<0&&b.l<=od.px)px=Math.min(od.px,b.o)}else if(od.type==='limit'){const lt=(o.lt||0)*od.px;if(od.dir>0&&b.l<=od.px-lt)px=Math.min(od.px,b.o);if(od.dir<0&&b.h>=od.px+lt)px=Math.max(od.px,b.o)}
   if(px==null)continue;const dist=Math.abs(px-od.sl);if(!(dist>0)||(od.dir>0?od.sl>=px:od.sl<=px))continue;
   const open=pos.reduce((t,p)=>t+Math.max(0,p.u*(p.e-p.sl)*p.d),0);let f=1;if(o.brake&&bal<100-o.brake)f=o.bf??.5;if(o.brake2&&bal<100-o.brake2)f=o.bf2??.25;if(o.ds&&ref-bal>=o.ds)continue;if(o.am){f=Math.min(f,Math.max(o.am[0],Math.min(1,o.am[0]+(1-o.am[0])*(bal-100)/o.am[1])))}if(o.land){const need=100+target-bal;f=Math.min(f,Math.max(o.landMin??.3,need/o.land))}const rr0=(target===5&&o.r2)?o.r2:o.r;let rk=Math.min(.9,(od.risk??1)*rr0*f)*bal/100;if(o.cap)rk=Math.min(rk,o.cap-open);if(rk<=.05)continue;
   const u=rk/dist;bal-=u*px*C.rt;pos.push({d:od.dir,e:px,sl:od.sl,tp:od.tp,u,i,t:b.t,tag:od.tag,ent:px,x:od.x||{}});days.add(dy)}
  let worst=bal;for(const p of pos){const adv=p.d>0?Math.max(b.l,p.sl):Math.min(b.h,p.sl);worst+=p.u*(adv-p.e)*p.d}
  if(o.dg&&worst<=ref-o.dg&&pos.length&&!(o.gapOK===false)){// equity-bewaking: alles dicht op ref-dg met extra slip, rest van de dag niet handelen
   let eqOpen=bal+pos.reduce((s,p)=>s+p.u*(b.o-p.e)*p.d,0);const lvl=Math.min(eqOpen,ref-o.dg)-(o.dgSlip??.15);if(lvl>ref-5&&lvl>90){bal=lvl;pos=[];stopDay=dy;orders=[];continue}}
  if(!o.noLimit&&(worst<=ref-5||worst<=90))return {res:-1,t:b.t,why:worst<=90?"max":"dag"};
  const keep=[];for(const p of pos){const hitSL=p.d>0?b.l<=p.sl:b.h>=p.sl,hitTP=p.tp&&(p.d>0?b.h>=p.tp:b.l<=p.tp);
   if(hitSL){const x=p.d>0?Math.min(p.sl,b.o)*(1-C.slip):Math.max(p.sl,b.o)*(1+C.slip);bal+=p.u*(x-p.e)*p.d;continue}
   if(hitTP){bal+=p.u*(p.tp-p.e)*p.d;continue}keep.push(p)}pos=keep;
  const eq=bal+pos.reduce((s,p)=>s+p.u*(b.c-p.e)*p.d,0);
  if(eq>=100+target){for(const p of pos)bal+=p.u*(b.c*(1-C.slip*p.d)-p.e)*p.d;pos=[];if(bal>=100+target){const extra=Math.max(0,4-days.size);return {res:1,t:b.t+extra*1.4*DAY}}}
  if(S.manage)for(const p of pos){const ns=S.manage(B,i,p,ctx);if(ns!=null)p.sl=p.d>0?Math.max(p.sl,ns):Math.min(p.sl,ns)}
  if(S.exit)pos=pos.filter(p=>{if(S.exit(B,i,p,ctx)){bal+=p.u*(b.c*(1-C.slip*p.d)-p.e)*p.d;return false}return true});
  orders=S.orders(B,i,ctx,{bal,eq,pos,ph:target,ref})||[]}
 return {res:0,bal,eq:bal}}
function challenge(B,S,ctx,s,t0,o){const tEnd=t0+90*DAY;const a=phase(B,S,ctx,s,tEnd,10,o);if(a.res!==1)return {ok:false,why:a.res<0?'f1-limiet':'f1-tijd'};
 const t2=(Math.floor(a.t/DAY)+1)*DAY;const s2=B.findIndex(b=>b.t>=t2);if(s2<0||B[s2].t>=tEnd)return {ok:false,why:'f1-laat'};const c=phase(B,S,ctx,s2,tEnd,5,o);
 if(c.res!==1)return {ok:false,why:c.res<0?'f2-limiet':'f2-tijd'};return {ok:true,d:(c.t-t0)/DAY}}
function startsH(B,y,n=61){const a=Date.UTC(y,0,1),last=B.at(-1).t-90*DAY,b=Math.min(Date.UTC(y,11,31),last);if(b<a)return [];const out=[];let j0=0;
 for(let j=0;j<n;j++){const t0=a+Math.round((b-a)/DAY*j/(n-1))*DAY;while(j0<B.length&&B[j0].t<t0)j0++;if(j0>50)out.push({s:j0,t0})}return out}
function evalH(B,S,o,years){const ctx=S.init(B,o);const R={};for(const y of years){const st=startsH(B,y);let ok=0,why={},ds=[];for(const {s,t0} of st){const r=challenge(B,S,ctx,s,t0,o);if(r.ok){ok++;ds.push(r.d)}else why[r.why]=(why[r.why]||0)+1}
 ds.sort((a,b)=>a-b);R[y]={ok,n:st.length,why,med:ds[ds.length>>1]}}return R}
module.exports={phase,challenge,startsH,evalH,COST};
