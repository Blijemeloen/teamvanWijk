const vooraf=require('./vooraf89.cjs');
const {ruimte}=require('./bescherming.cjs');
// Portefeuille-motor: meerdere markten op één FTMO-account. Beslissen per markt op het H1-slot, uitvoeren op M15. Dagverlies 5% / max 10% over het hele account.
const DAY=864e5,HR=36e5;
const CM={real:{k:1,slip:.00002},high:{k:1.6,slip:.00006},x3:{k:2.5,slip:.0001},spreadOnly:{k:1.6,sp:2.5,slip:.00006},commissionOnly:{k:1.6,fee:2.5,slip:.00006},slipOnly:{k:1.6,slip:.0001},entryOnly:{k:1.6,slip:.00006,entry:.0001},exitOnly:{k:1.6,slip:.0001,entry:.00006}};
function prep(markets){// markets: [{name,H,M,cfg,S,w}]
 for(const m of markets){const H=m.H,M=m.M;m.hIdx=new Int32Array(M.length);m.last=new Uint8Array(M.length);let j=0;for(let k=0;k<M.length;k++){const ht=Math.floor(M[k].t/HR)*HR;while(j+1<H.length&&H[j+1].t<=ht)j++;m.hIdx[k]=H[j].t===ht?j:-1}
  for(let k=0;k<M.length;k++){m.last[k]=(k+1>=M.length||Math.floor(M[k+1].t/HR)!==Math.floor(M[k].t/HR))?1:0}m.ctx=m.S.init(H,{})}
 const T=[...new Set(markets.flatMap(m=>m.syncUntil?m.M.flatMap(b=>b.t<m.syncUntil?[b.t,b.t+900000]:[b.t]):m.M.map(b=>b.t)))].sort((a,b)=>a-b);const ptr=markets.map(m=>{const a=new Int32Array(T.length).fill(-1);let j=0;for(let k=0;k<T.length;k++){while(j<m.M.length&&m.M[j].t<T[k])j++;if(j<m.M.length&&m.M[j].t===T[k])a[k]=j}return a});return {T,ptr,markets}}
function phase(P,k0,tEnd,target,o){const C=CM[o.cost||'real'];const {T,ptr,markets}=P;let closing=false,bal=100,pos=[],days=new Set(),ref=100,cur=-1;const locks=[];const orders=markets.map(()=>[]);const lastC=markets.map(()=>null);
 // Concept 111. Bewaar het BTC-dieptepunt tot het tweede goudkwartier.
 let carryTime=-1,carryBTC=-1,carryLoss=0,carryBalance=0;
 const spread=(m,b)=>(m.cfg.sp?m.cfg.sp(b):m.cfg.sf*b.c)*(C.sp??C.k);
 for(let k=k0;k<T.length&&T[k]<tEnd;k++){const t=T[k],dy=Math.floor(t/DAY);
  const fine=t<P.fineUntil,early=fine&&t%1800000===0;
  const late=fine&&t===carryTime;
  if(dy!==cur){if(cur>=0){const nd=dy-cur,tri=new Date(t).getUTCDay()===4?2:0;for(const p of pos){const m=markets[p.m];const n=m.name==='XAU'?nd+tri:nd;const swap=p.u*(lastC[p.m]??p.e)*(p.d>0?m.cfg.swL:m.cfg.swS)*n*(o.swK||1);bal-=swap;if(o.book)p.net-=swap}
    if(o.payout){o._last=o._last??dy;const pb=100+(o.pbuf||0);if(dy-o._last>=14&&bal>pb){
     if(o.flatOnly&&pos.length){o.deferred=(o.deferred||0)+1}
     else{
      if(o.flatOnly)for(const list of orders)for(const d of list)if(!d._done){
       d._done=true;o.cancelled=(o.cancelled||0)+1;
      }
      if(o.pays)o.pays.push({dy,amount:bal-pb,open:pos.length,interval:dy-o._last});
      o._paid=(o._paid||0)+(bal-pb);bal=pb;o._last=dy}}}}
   cur=dy;ref=Math.max(bal,bal+pos.reduce((s,p)=>s+p.u*((lastC[p.m]??p.e)-p.e)*p.d-(p.d<0?p.u*p.sp0:0),0));if(o.rec)o.rec.push([dy,ref,o._wmin??ref]);o._wmin=ref}
  if(closing){
   pos=pos.filter(p=>{
    const j=ptr[p.m][k];
    if(j<0)return true;
    const m=markets[p.m],b=m.M[j];
    const px=(b.o+(p.d<0?spread(m,b):0))*(1-p.d*C.slip);
    bal+=p.u*(px-p.e)*p.d;
    if(o.book){p.close=px;if(o.restart)p.settledAt=t}
    return false;
   });
   if(!pos.length){
    closing=false;
    if(bal<100+target)o.stats.shortfall++;
    else if((!o.protect132||days.size>=4)&&bal>ref-5&&bal>90)return {res:1,t,days:days.size,settled:bal};
   }
  }
  // Laat bij een gemist uurslot geen oude uurorders doorlopen.
  if(P.hourAudit)for(const list of orders)for(const d of list){
   if(!d._done&&t>=d.expires){d._done=true;if(o.stats)o.stats.clockExpired=(o.stats.clockExpired||0)+1}
  }
  if(o.expireGold)for(const d of orders[0]){
   if(!d._done&&d.plan&&d.type==='stop'&&t>=(Math.floor(d.plan.t/HR)+2)*HR){
    d._done=true;o.stats.expired++;
   }
  }
  let worstAdj=0;const touched=[];
  for(let mi=0;mi<markets.length;mi++){const j=ptr[mi][k];if(j<0)continue;const m=markets[mi],b=m.M[j],s=spread(m,b);touched.push(mi);
   if(early&&mi===1)carryBalance=bal;
   if(m._hNext!=null&&j===0)continue;
   if(m.groupExit&&pos.length)pos=pos.filter(p=>{
    if(p.m!==mi||!p.exitNext)return true;
    if(m.reentry)locks[mi]={day:dy,peak:p.group.peak};
    if(o.book)p.group.exited=t;
    const x=b.o*(1-C.slip);
    bal+=p.u*(x-p.e)*p.d;
    if(o.book)p.close=x;
    if(o.events)o.events.push([target,t,"terugval",p.tag,x]);
    return false;
   });
   if(locks[mi]&&m.reentry==='dag'&&dy>locks[mi].day)locks[mi]=null;
   if(m.ready&&!m.ready[j])orders[mi]=[];
   for(const od of orders[mi]){if(od._done||(locks[mi]&&od.tag==='T'))continue;
    if(o.wait144&&od.tag==='A'&&!o.wait144.ready(od,t,o.stats))continue;
    if(o.delayTrend&&od.tag==='T'){
     const first=(Math.floor(od.plan.t/HR)+1)*HR;
     if(t<first+900000){
      o.stats.skippedBars++;
      if(o.noChase&&t===first){
       od.observed=true;
       if(b.h+s>=od.px){od._done=true;o.stats.missed++}
      }
      continue;
     }
     if(o.noChase&&!od.observed){od._done=true;o.stats.missing++;continue}
    }
    let px=null;const L=od.dir>0;
    if(od.type==="confirmed")px=(L?b.o+s:b.o)*(1+od.dir*(C.entry??C.slip));else if(od.type==='mkt')px=L?b.o+s:b.o;else if(od.type==='stop'){if(L&&b.h+s>=od.px)px=Math.max(od.px,b.o+s)*(1+(C.entry??C.slip));if(!L&&b.l<=od.px)px=Math.min(od.px,b.o)*(1-(C.entry??C.slip))}
    else if(od.type==='limit'){if(L&&b.l+s<od.px)px=Math.min(od.px,b.o+s);if(!L&&b.h>od.px)px=Math.max(od.px,b.o)}
    if(px==null)continue;od._done=true;if(o._stopDay===dy)continue;const dist=Math.abs(px-od.sl);if(!(dist>0)||(L?od.sl>=px:od.sl<=px))continue;
    if(od.london149&&(t!==od.london149||od.dir*(od.tp-px)<=0))continue;
    if(o.omit143&&o.omit143(b.t,od.tag,od.dir))continue;
    if(o.skip&&m.name==="XAU"&&o.skip(od,pos,mi))continue;
    let rk;
    if(!o.preplan){
    const sizing=late&&carryBTC>=0&&mi===0?carryBalance:bal;
    let f=1;if(o.brake&&bal<100-o.brake)f=o.bf??.5;if(o.sz)f*=o.sz({tag:od.tag,mi,bal,ref,eqNow:()=>bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0),target,el:(t-T[k0])/DAY,left:(tEnd-t)/DAY,n:pos.length,t});const rr=(target===5&&o.r2)?o.r2:o.r;rk=Math.min(.9,(od.risk??1)*m.w*rr*f)*sizing/100;if(o.floor!=null)rk=Math.min(rk,bal-o.floor);if(rk<=.02)continue;
    if(o.guard){
     const left=ruimte(bal,ref,pos,C.slip);
     if(rk>left){rk=left;o.stats.beperkt++}
     if(rk<=.02)continue;
     o.stats.maxRisico=Math.max(o.stats.maxRisico,100*rk/bal);
    }
    if(o.riskCap){const open=pos.reduce((q,p)=>q+p.u*Math.max(0,((lastC[p.m]??p.e)-p.sl)*p.d),0);if(open+rk>o.riskCap*bal/100){o._capped=(o._capped||0)+1;continue}}
    }
    // Vooraf begrote stopafwijking en instapcommissie. Geen garantie bij koerssprongen.
    const extra=o.netRisk?Math.abs(od.sl)*C.slip+px*m.cfg.com*(C.fee??C.k):0;
    if(o.wait144&&od.tag==='A'&&!o.wait144.fit(od,px,dist+extra,o.stats))continue;
    let u=o.preplan?vooraf.fill(od,dist+extra,t,o.stats):rk/(dist+extra);if(o.maxU&&m.name==='XAU')u=Math.min(u,o.maxU);bal-=u*px*m.cfg.com*(C.fee??C.k);pos.push({m:mi,d:od.dir,e:px,sl:od.sl,tp:od.tp,u,t:b.t,tag:od.tag,ent:px,x:{},fresh:b.t,sp0:0});
    if(od.tag==='A')pos.at(-1).initial141=dist;
    if(od.catchup)pos.at(-1).catchup=true;
    if(od.restart)pos.at(-1).restart=true;
    if(od.extension){pos.at(-1).extension=true;pos.at(-1).margin=od.margin}
    if(od.group){
     const p=pos.at(-1);
     p.group=od.group.start==null?{...od.group,start:b.t}:od.group;
    }
    if(o.book){
     const p=pos.at(-1);
     if(o.trace121){
      p.stopSource='initial';
      const v=od.plan.bal;
      p.tier=v<94?.1:v<96?.25:v<98?.4:v<99.5?.7:1;
     }
     p.bucket=p.tag==='T'?'T'+pos.filter(x=>x.tag==='T'&&x.m===mi).length:p.tag;
     p.net=-u*px*m.cfg.com*(C.fee??C.k);
     o.book.push(p);
    }
    days.add(dy);if(o.events)o.events.push([target,t,"in",od.tag,px,u])}
   if(m.reentry)for(const p of pos)if(p.m===mi&&p.group)p.group.peak=Math.max(p.group.peak??p.group.level,b.h);
   lastC[mi]=b.c;m._b=b;m._s=s}
  // equity-dieptepunt over het hele account (open posities op markten zonder bar nu: laatste slot)
  if(early){carryTime=t+900000;carryBTC=ptr[1][k];carryLoss=0}
  let worst=bal;for(const p of pos){const m=markets[p.m],b=ptr[p.m][k]>=0?m._b:null,s=m._s||0;const adv=b?(p.d>0?Math.max(b.l,p.sl):Math.min(b.h+s,p.sl)):(lastC[p.m]+(p.d<0?s:0));let execution=adv;
   if(o.gaps&&b&&(p.d>0?b.l<=p.sl:b.h+s>=p.sl)){
    const raw=p.d>0?Math.min(p.sl,b.o):Math.max(p.sl,b.o+s);
    execution=raw*(1-p.d*C.slip);
    if(raw!==p.sl)o.stats.gaps++;
   }
   // BTC heeft hier alleen longposities met stop en zonder koersdoel.
   // Gesloten stops zijn al in het saldo van kwartier twee verwerkt.
   if(early&&p.m===1&&b){
    if(p.d!==1||p.tp)throw Error('Alleen BTC-trend zonder winstdoel ondersteund');
    if(b.l>p.sl)carryLoss+=p.u*(b.c-execution);
   }
   worst+=p.u*(execution-p.e)*p.d}
  if(late)worst-=carryLoss;
  if(o.stats){
   o.stats.dag=Math.max(o.stats.dag,ref-worst);
   o.stats.totaal=Math.max(o.stats.totaal,100-worst);
  }
  if(o.rec)o._wmin=Math.min(o._wmin??worst,worst);if(!o.noLimit&&(worst<=ref-5||worst<=90))return {res:-1,t,why:worst<=90?'max':'dag'};
  const keep=[];for(const p of pos){const m=markets[p.m];if(ptr[p.m][k]<0){keep.push(p);continue}const b=m._b,s=m._s,L=p.d>0;const hitSL=L?b.l<=p.sl:b.h+s>=p.sl,hitTP=p.tp&&(L?b.h>p.tp:b.l+s<p.tp)&&p.fresh!==b.t;
   if(hitSL){const x=L?Math.min(p.sl,b.o)*(1-C.slip):Math.max(p.sl,b.o+s)*(1+C.slip);if(o.events)o.events.push([target,t,"stop",p.tag,x]);if(o.trace121)p.exit161=t;if(o.book)p.close=x;bal+=p.u*(x-p.e)*p.d;continue}if(hitTP){if(o.events)o.events.push([target,t,"tp",p.tag,p.tp]);if(o.trace121){p.stopSource='tp';p.exit161=t}if(o.book)p.close=p.tp;bal+=p.u*(p.tp-p.e)*p.d;continue}keep.push(p)}pos=keep;
  if(o.eqStop&&pos.length&&worst<=ref*(1-o.eqStop/100)){bal=worst;pos=[];o._stopDay=dy;o._stops=(o._stops||0)+1;if(o.dbg&&o._stops<=6)console.log("STOP",new Date(t).toISOString(),"ref",ref.toFixed(2),"worst",worst.toFixed(2),"pos",pos.length);for(const q of orders)q.length=0}
  const eq=bal+pos.reduce((s,p)=>{const m=markets[p.m];return s+p.u*((p.d>0?lastC[p.m]:lastC[p.m]+(m._s||0))-p.e)*p.d},0);
  if(early)continue;
  // Geef de BTC-uurbalk pas vrij bij het gezamenlijke tijdstip.
  if(late&&carryBTC>=0)touched.push(1);
  const decisionIndex=mi=>late&&mi===1?carryBTC:ptr[mi][k];
  if(o.measure)o.measure(t,eq,o._paid||0);
  if(o.audit){o.audit.eq=eq;o.audit.peak=Math.max(o.audit.peak??100,eq)}
  if(closing)continue;
  // Optionele onderzoekstoets: alleen slagen met vier feitelijke instapdagen.
  // Geen verzonnen dagen toevoegen. De portefeuille blijft tot dan doorhandelen.
  const quarter=(t+300000)%900000===0;
  // Alleen voor de fase 2-proef. Eenmalig sluiten vóór dag vier geeft geen vrijstelling.
  const earlyGoal=o.protect132&&!o.protect132.triggered&&target===5&&days.size<4;
  if(!o.continueAfterTarget&&eq>=100+target&&o.strictDays&&(days.size>=4||earlyGoal)&&(!o.quarterTarget||quarter)){
   if(o.settle){
    const sync=P.aligned||t>=o.m15from||t%1800000===900000;
    const reserve=o.reserve?pos.reduce((v,p)=>v+p.u*lastC[p.m]*C.slip,0):0;
    if(sync&&eq>=100+target+reserve){
     if(earlyGoal){
      o.protect132.triggered=true;
      o.protect132.days=days.size;
      for(const list of orders)list.length=0;
      if(!pos.length)continue;
     }else if(!pos.length)return {res:1,t,days:days.size,settled:bal};
     closing=true;o.stats.attempts++;
     for(const list of orders)list.length=0;
     continue;
    }
   }else{
   if(o.events)o.events.push([target,t,"doel"]);
   return {res:1,t,days:days.size};
   }
  }
  if(eq>=100+target&&!o.strictDays){const extra=Math.max(0,4-days.size);return {res:1,t:t+extra*1.4*DAY}}
  // uurslot per markt: strategie
  if(o.eqCap&&pos.length&&(!o.quarterCap||quarter)){const px=p=>lastC[p.m]+(p.d<0?(markets[p.m]._s||0):0);const open=pos.reduce((q,p)=>q+p.u*Math.max(0,(px(p)-p.sl)*p.d),0),cap=(o.lock&&eq>=100+target*o.lock?o.eqCap/2:o.eqCap)*(o.fixedBudget?Math.min(100,eq):eq)/100;if(open>cap){if(o.events)o.events.push([target,t,"cap",cap/open]);if(o.divide)o.divide(pos,px,cap,o.stats);else{const f=cap/open;for(const p of pos){const dist=(px(p)-p.sl)*p.d;if(dist>0){p.sl=px(p)-p.d*dist*f;if(o.trace121)p.stopSource='budget'}}}o._tight=(o._tight||0)+1}}
  for(const mi of touched){const m=markets[mi],j=decisionIndex(mi);if(!m.last[j])continue;const hi=m.hIdx[j];if(hi<0)continue;const H=m.H,b=H[hi],s=m._s;
   if(locks[mi]&&m.reentry==='top'&&b.c>locks[mi].peak)locks[mi]=null;
   const mine=pos.filter(p=>p.m===mi);
   if(m.S.manage)for(const p of mine){const ns=m.S.manage(H,hi,p,m.ctx);if(o.trace121&&ns!=null&&p.d*(ns-p.sl)>0)p.stopSource='trail';if(ns!=null)p.sl=p.d>0?Math.max(p.sl,ns):Math.min(p.sl,ns)}
   if(m.S.exit)pos=pos.filter(p=>{if(p.m!==mi)return true;if(m.S.exit(H,hi,p,m.ctx)){if(o.trace121){p.stopSource='time';p.exit161=t}if(o.book)p.close=p.d>0?b.c:b.c+s;bal+=p.u*((p.d>0?b.c:b.c+s)-p.e)*p.d;return false}return true});
   orders[mi]=(m.S.orders(H,hi,m.ctx,{bal,eq,target,pos:pos.filter(p=>p.m===mi)})||[])
   if(P.hourAudit)for(const d of orders[mi])d.expires=(Math.floor(t/HR)+2)*HR;
  }
  for(const mi of touched){const m=markets[mi];if(!m.S.sub)continue;const add=m.S.sub(m.M,decisionIndex(mi),m.ctx,{bal,eq,target,pos:pos.filter(p=>p.m===mi)});if(add&&add.length)orders[mi]=orders[mi].filter(x=>!x._done).concat(add)}
  if(o.preplan&&touched.some(mi=>markets[mi].last[decisionIndex(mi)]))vooraf.plan({orders,markets,lastC,bal,ref,pos,C,o,t,target});
 }
 if(o.trace121)for(const p of pos)p.stopSource='end';
 if(o.book)for(const p of pos)p.close=lastC[p.m]+(p.d<0?markets[p.m]._s:0);
 return {res:0}}
function api(markets){const P=prep(markets);const T=P.T;const at=t0=>{let lo=0,hi=T.length;while(lo<hi){const mid=(lo+hi)>>1;if(T[mid]<t0)lo=mid+1;else hi=mid}return lo};
 const challenge=(t0,o)=>{const tEnd=t0+90*DAY;const a=phase(P,at(t0),tEnd,10,o);if(a.res!==1)return {ok:false,why:a.res<0?'f1-'+a.why:'f1-tijd'};const t2=(Math.floor(a.t/DAY)+1)*DAY;if(t2>=tEnd)return {ok:false,why:'f1-laat'};const c=phase(P,at(t2),tEnd,5,o);if(c.res!==1)return {ok:false,why:c.res<0?'f2-'+c.why:'f2-tijd'};return {ok:true,d:(c.t-t0)/DAY}};
 const evalP=(o,years=[2023,2024,2025,2026],endT)=>{const R={};const last=(endT||T.at(-1))-90*DAY;for(const y of years){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),last);let ok=0,why={};for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY;const r=challenge(t0,o);if(r.ok)ok++;else why[r.why]=(why[r.why]||0)+1}R[y]={ok,why}}return R};
 const fundP=(o,m=12,from=2023,to=2026,endT)=>{let n=0,out=0,paid=0;for(let t0=Date.UTC(from,0,1);t0<Date.UTC(to,0,1);t0+=7*DAY){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>(endT||T.at(-1)))continue;const oo={...o,payout:true};const x=phase(P,at(t0),tEnd,1e9,oo);n++;if(x.res===-1)out++;paid+=oo._paid||0}return {n,out:out/n,pm:paid/n/m}};
 return {evalP,fundP,P}}
module.exports={api,phase,prep,CM};
