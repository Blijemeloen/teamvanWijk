// Portefeuille-motor: meerdere markten op één FTMO-account. Beslissen per markt op het H1-slot, uitvoeren op M15. Dagverlies 5% / max 10% over het hele account.
const DAY=864e5,HR=36e5;
const CM={real:{k:1,slip:.00002},high:{k:1.6,slip:.00006},x3:{k:2.5,slip:.0001},spreadOnly:{k:1.6,sp:2.5,slip:.00006},commissionOnly:{k:1.6,fee:2.5,slip:.00006},slipOnly:{k:1.6,slip:.0001},entryOnly:{k:1.6,slip:.00006,entry:.0001},exitOnly:{k:1.6,slip:.0001,entry:.00006}};
function prep(markets){// markets: [{name,H,M,cfg,S,w}]
 for(const m of markets){const H=m.H,M=m.M;m.hIdx=new Int32Array(M.length);m.last=new Uint8Array(M.length);let j=0;for(let k=0;k<M.length;k++){const ht=Math.floor(M[k].t/HR)*HR;while(j+1<H.length&&H[j+1].t<=ht)j++;m.hIdx[k]=H[j].t===ht?j:-1}
  for(let k=0;k<M.length;k++){m.last[k]=(k+1>=M.length||Math.floor(M[k+1].t/HR)!==Math.floor(M[k].t/HR))?1:0}m.ctx=m.S.init(H,{})}
 const T=[...new Set(markets.flatMap(m=>m.M.map(b=>b.t)))].sort((a,b)=>a-b);const ptr=markets.map(m=>{const a=new Int32Array(T.length).fill(-1);let j=0;for(let k=0;k<T.length;k++){while(j<m.M.length&&m.M[j].t<T[k])j++;if(j<m.M.length&&m.M[j].t===T[k])a[k]=j}return a});return {T,ptr,markets}}
// Ronde 110: nachten swap zoals een broker ze rekent (woensdag 3, zaterdag en zondag 0). Zonder o.sw7 telt goud 9 in plaats van 7 nachten per week, zoals in alle eerdere rondes.
// Ronde 112: w = wat de woensdag kost, in nachten (minder dan 3 als goud vóór middernacht dichtgaat en daarna weer open).
const nachten=(a,b,w=3)=>{let n=0;for(let d=a;d<b;d++)n+=[1,1,w,1,1,0,0][(d+3)%7];return n};
function phase(P,k0,tEnd,target,o){const C=CM[o.cost||'real'];const {T,ptr,markets}=P;let bal=100,pos=[],days=new Set(),ref=100,cur=-1;const locks=[];const orders=markets.map(()=>[]);const lastC=markets.map(()=>null);
 // Ronde 110: o.snap = per dag de open posities bij het begin van die dag, o.mee = zulke posities die een nieuwe rekening op de eerste koers overneemt (stop en ladder van de resultaatlijn, risico over minstens de afstand van de eerste instap),
 // o.dagR = plafond op open risico vanaf het begin van de dag: 'winst' telt de winst van vandaag erbij, 'beide' ook het verlies eraf.
 if(o.mee)for(const p of o.mee)orders[p.m].push({dir:p.d,type:'mkt',sl:p.sl,tag:p.tag,risk:p.rw,ent:p.ent,d0:p.d0});
 const spread=(m,b)=>(m.cfg.sp?m.cfg.sp(b):m.cfg.sf*b.c)*(C.sp??C.k);
 // Ronde 106, praktijk (o2/praktijk.cjs): o.uit(t) = kantoor staat stil (geen instap, stop opschuiven, plafond of doel), o.poll = instap pas als het kantoor kijkt,
 // o.spMax = de EA weigert als de spread meer dan dit deel van de stopafstand is, o.lot = hele loten, o.dstop = geen instap onder dit dagverlies, o.capF = plafond x remfactor, o.eqb = risico over vermogen in plaats van saldo.
 // Ronde 111: o.bd = uitbetalen mag alleen als de beste dag hoogstens dit deel van de winst is (FTMO Instant: 0,3; samen met o.one voor de meeschuivende verliesgrens). o.over = na uitbetalen blijft er minstens zoveel procent ruimte tot die grens.
 // Ronde 116: o.strak = na het afronden op hele loten nooit boven de ruimte van het idee, zoals het kantoor (V27.49).
 // Ronde 116: o.kijk = zoals het kantoor kijkt, zonder orders die een uur blijven staan: een order voor een extra eenheid vervalt als de eerdere eenheden intussen dicht zijn, en een instap die nu niet past (ruimte per idee, dagverlies, te klein lot) mag een kwartier later opnieuw.
 // Ronde 118: o.schuif(pos,mi,od) zet vóór een bijkoop de stops van de eerdere eenheden hoger (geeft een functie terug die dat ongedaan maakt als de bijkoop niet doorgaat), o.azMax = open risico dat het Azië-deel hoogstens mag hebben (%), o.azVrij = geen Azië zolang de goudtrend open staat.
 // Ronde 121: o.klaar = als het kantoor uit staat blijven de laatst berekende trendorders bij de broker werken (1 = de eerstvolgende, 2 = ook de bijkopen erboven, stop 3 ATR, 4 eenheden goud en 3 BTC).
 // Ronde 107 (o2/p107.cjs): o.mt = meter voor risico per idee en marge, o.dl = dagverlies in %, o.dagbal = dagverlies vanaf het saldo om middernacht (letterlijke tekst van FTMO), o.op = plan geeft de rekening zelf op (res -2),
 // o.wknd = alles dicht vóór een marktpauze van meer dan 2 uur (weekend, feestdag), zoals verplicht op een funded Standard-rekening.
 for(let k=k0;k<T.length&&T[k]<tEnd;k++){const t=T[k],dy=Math.floor(t/DAY),uit=!!o.uit&&o.uit(t);
  if(dy!==cur){if(cur>=0){const nd=dy-cur,tri=new Date(t).getUTCDay()===4?2:0;for(const p of pos){const m=markets[p.m];const n=o.sw7&&!/^(BTC|ETH)/.test(m.name)?nachten(cur,dy,o.woe):m.name==='XAU'?nd+tri:nd;const swap=p.u*(lastC[p.m]??p.e)*(p.d>0?m.cfg.swL:m.cfg.swS)*n*(o.swK||1);bal-=swap;if(o.book)p.net-=swap}
    if(o.bij){const b0=bal;for(let d=cur+1;d<=dy;d++)bal+=b0*o.bij(d,b0,target)}   // Ronde 120: dagwinst van een los onderdeel, geboekt om middernacht
    if(o.payout){o._last=o._last??dy;const pb=100+(o.pbuf||0);if(dy-o._last>=14&&bal>pb&&!(o.bd&&(o._best??0)>o.bd*(bal-100))){const w=Math.min(bal-pb,o.over?bal-Math.max(100,o._hb??100,bal)+10-o.over:1e9);if(w>0){o._paid=(o._paid||0)+w;if(o._wref!=null)o._wref-=w;bal=o.over?bal-w:pb;o._last=dy;if(o.bd)o._best=0}}}}
   // 1-Step (o.one): dagwinst gesloten saldo bijhouden, hoogste middernachtsaldo voor de meeschuivende verliesgrens, daggrens vanaf middernachtsaldo.
   if(o.one){if(o._ds!=null)o._best=Math.max(o._best??0,bal-o._ds);o._ds=bal;o._hb=Math.max(o._hb??100,bal)}
   cur=dy;o._b0=bal;ref=o.one||o.dagbal?bal:Math.max(bal,bal+pos.reduce((s,p)=>s+p.u*((lastC[p.m]??p.e)-p.e)*p.d-(p.d<0?p.u*p.sp0:0),0));if(o.rec)o.rec.push([dy,ref,o._wmin??ref,bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0)]);o._wmin=ref;
   // Weekgrens (o.wk in %): na zoveel verlies sinds maandag 00:00 servertijd geen nieuwe instap meer tot de volgende maandag. o.wkDicht sluit dan ook alles.
   if(o.wk){const w=Math.floor((dy+3)/7);if(w!==o._week){o._week=w;o._wref=ref;o._wstop=false}}
   if(o.snap)o.snap.set(dy,pos.map(p=>({m:p.m,d:p.d,sl:p.sl,tag:p.tag,rw:p.rw,ent:p.ent,d0:p.d0})));
   if(o.op&&o.op({eq:bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0),target,left:(tEnd-t)/DAY,t}))return {res:-2,t}}
  let worstAdj=0;const touched=[];
  for(let mi=0;mi<markets.length;mi++){const j=ptr[mi][k];if(j<0)continue;const m=markets[mi],b=m.M[j],s=spread(m,b);touched.push(mi);
   if(m._hNext!=null&&j===0)continue;
   if(m.groupExit&&pos.length)pos=pos.filter(p=>{
    if(p.m!==mi||!p.exitNext)return true;
    if(m.reentry)locks[mi]={day:dy,peak:p.group.peak};
    if(o.book)p.group.exited=t;
    const x=b.o*(1-C.slip);
    bal+=p.u*(x-p.e)*p.d;
    if(o.book)p.tc=t,p.close=x;
    if(o.events)o.events.push([target,t,"terugval",p.tag,x]);
    return false;
   });
   if(locks[mi]&&m.reentry==='dag'&&dy>locks[mi].day)locks[mi]=null;
   if(m.ready&&!m.ready[j])orders[mi]=[];
   for(const od of orders[mi]){if(od._done||(od.ladder&&!uit)||(locks[mi]&&od.tag==='T')||(o.kijk&&od.bij&&!pos.some(p=>p.m===mi&&p.tag===od.tag)))continue;const later=()=>{if(o.kijk&&od.type==='stop')od._done=false};if(uit&&!(o.klaar&&od.type==='stop'&&/^[TB]$/.test(od.tag))){if(od.type==='mkt')od._done=true;continue}let px=null;const L=od.dir>0;
    if(od.type==="confirmed")px=(L?b.o+s:b.o)*(1+od.dir*(C.entry??C.slip));else if(od.type==='mkt')px=L?b.o+s:b.o;else if(od.type==='stop'&&o.poll)px=o.poll(m,b,od,s);else if(od.type==='stop'){if(L&&b.h+s>=od.px)px=Math.max(od.px,b.o+s)*(1+(C.entry??C.slip));if(!L&&b.l<=od.px)px=Math.min(od.px,b.o)*(1-(C.entry??C.slip))}
    else if(od.type==='limit'){if(L&&b.l+s<od.px)px=Math.min(od.px,b.o+s);if(!L&&b.h>od.px)px=Math.max(od.px,b.o)}
    if(px==null)continue;if(o.spMax&&s/(C.sp??C.k)>o.spMax*Math.abs(px-od.sl)){o.breed&&o.breed(od);if(od.type==='mkt')od._done=true;continue}od._done=true;if(o._stopDay===dy||o._wstop)continue;const dist=Math.max(Math.abs(px-od.sl),od.d0||0);if(!(dist>0)||(L?od.sl>=px:od.sl<=px))continue;
    if(o.skip&&m.name==="XAU"&&o.skip(od,pos,mi))continue;
    let f=1;if(o.brake&&bal<100-o.brake)f=o.bf??.5;if(o.sz)f*=o.sz({bal,ref,eqNow:()=>bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0),target,el:(t-T[k0])/DAY,left:(tEnd-t)/DAY,n:pos.length,t,tag:od.tag,dir:od.dir});const rr=(target===5&&o.r2)?o.r2:o.r;let rk=Math.min(.9,(od.risk??1)*m.w*rr*f)*(o.eqb?bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0):bal)/100;if(o.floor!=null)rk=Math.min(rk,bal-o.floor);const oud=o.schuif&&od.bij?o.schuif(pos,mi,od):null;if(o.mt)rk=o.mt.ruimte(mi,od.dir,t,rk);if(o.azMax&&od.tag==='A'){const q=pos.reduce((s,p)=>s+(p.m===mi&&p.tag==='A'?p.u*Math.max(0,(p.e-p.sl)*p.d):0),0);rk=Math.min(rk,Math.max(0,o.azMax-q))}if(o.azVrij&&od.tag==='A'&&pos.some(p=>p.m===mi&&p.tag==='T'))rk=0;if(rk<=.02){if(oud)oud();later();continue}
    if(o.dstop&&bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0)-o._b0-rk<-o.dstop*o._b0/100){o._dstop=(o._dstop||0)+1;later();continue}
    if(o.riskCap){const open=pos.reduce((q,p)=>q+p.u*Math.max(0,((lastC[p.m]??p.e)-p.sl)*p.d),0);if(open+rk>o.riskCap*bal/100){o._capped=(o._capped||0)+1;continue}}
    // Vooraf begrote stopafwijking en instapcommissie. Geen garantie bij koerssprongen.
    const extra=o.netRisk?Math.abs(od.sl)*C.slip+px*m.cfg.com*(C.fee??C.k):0;
    let u=rk/(dist+extra);if(o.maxU&&m.name==='XAU')u=Math.min(u,o.maxU);if(o.lot&&o.lot[m.name]){const e=o.lot[m.name]*100/o.lot.acc,top=Math.min(.9*bal/100,o.strak?o.mt.T.over:1e9)/(dist+extra)/e;let n=Math.floor(u/e+(o.lot.rond||0)+1e-9);if(o.lot.rond)n=Math.min(n,Math.floor(top+1e-9));if(n<1&&o.lot.min&&u/e>=o.lot.min&&top>=1)n=1;o._lotN=(o._lotN||0)+1;if(n<1){o._klein=(o._klein||0)+1;later();continue}u=n*e}if(o.mt&&!o.mt.past(u*px,m.name,pos,bal,markets,p=>lastC[p.m]??p.e))continue;bal-=u*px*m.cfg.com*(C.fee??C.k);pos.push({m:mi,d:od.dir,e:px,sl:od.sl,tp:od.tp,u,t:b.t,tag:od.tag,ent:od.ent??px,x:{},fresh:b.t,sp0:0,plan:rk,ctx:o._ctx,rw:od.risk,d0:dist});
    if(od.group){
     const p=pos.at(-1);
     p.group=od.group.start==null?{...od.group,start:b.t}:od.group;
    }
    if(o.book){
     const p=pos.at(-1);
     p.bucket=p.tag==='T'?'T'+pos.filter(x=>x.tag==='T'&&x.m===mi).length:p.tag;
     p.net=-u*px*m.cfg.com*(C.fee??C.k);
     o.book.push(p);
     if(o.mt)o.mt.open(p,mi,t);
    }
    days.add(dy);if(o.events)o.events.push([target,t,"in",od.tag,px,u])}
   if(m.reentry)for(const p of pos)if(p.m===mi&&p.group)p.group.peak=Math.max(p.group.peak??p.group.level,b.h);
   lastC[mi]=b.c;m._b=b;m._s=s}
  // equity-dieptepunt over het hele account (open posities op markten zonder bar nu: laatste slot)
  let worst=bal;for(const p of pos){const m=markets[p.m],b=ptr[p.m][k]>=0?m._b:null,s=m._s||0;const adv=b?(p.d>0?Math.max(b.l,p.sl):Math.min(b.h+s,p.sl)):(lastC[p.m]+(p.d<0?s:0));worst+=p.u*(adv-p.e)*p.d}
  if(o.rec)o._wmin=Math.min(o._wmin??worst,worst);const DL=o.dl??(o.one?3:5),FL=o.one?Math.max(100,o._hb??100)-10:90;if(!o.noLimit&&(worst<=ref-DL||worst<=FL))return {res:-1,t,why:worst<=FL?'max':'dag'};
  const keep=[];for(const p of pos){const m=markets[p.m];if(ptr[p.m][k]<0){keep.push(p);continue}const b=m._b,s=m._s,L=p.d>0;const hitSL=L?b.l<=p.sl:b.h+s>=p.sl,hitTP=p.tp&&(L?b.h>p.tp:b.l+s<p.tp)&&p.fresh!==b.t;
   if(hitSL){const x=L?Math.min(p.sl,b.o)*(1-C.slip):Math.max(p.sl,b.o+s)*(1+C.slip);if(o.events)o.events.push([target,t,"stop",p.tag,x]);if(o.book)p.tc=t,p.close=x;bal+=p.u*(x-p.e)*p.d;continue}if(hitTP){if(o.events)o.events.push([target,t,"tp",p.tag,p.tp]);if(o.book)p.tc=t,p.close=p.tp;bal+=p.u*(p.tp-p.e)*p.d;continue}keep.push(p)}pos=keep;if(o.mt)o.mt.bar(t,pos,p=>{const b=ptr[p.m][k]>=0?markets[p.m]._b:null;return b?(p.d>0?b.l:b.h+(markets[p.m]._s||0)):lastC[p.m]??p.e},bal+pos.reduce((q,p)=>q+p.u*((lastC[p.m]??p.e)-p.e)*p.d,0),markets,p=>lastC[p.m]??p.e);
  if(o.eqStop&&pos.length&&worst<=ref*(1-o.eqStop/100)){bal=worst;pos=[];o._stopDay=dy;o._stops=(o._stops||0)+1;if(o.dbg&&o._stops<=6)console.log("STOP",new Date(t).toISOString(),"ref",ref.toFixed(2),"worst",worst.toFixed(2),"pos",pos.length);for(const q of orders)q.length=0}
  const eq=bal+pos.reduce((s,p)=>{const m=markets[p.m];return s+p.u*((p.d>0?lastC[p.m]:lastC[p.m]+(m._s||0))-p.e)*p.d},0);
  if(o.wk&&!o._wstop&&eq<=o._wref*(1-o.wk/100)){o._wstop=true;o._wn=(o._wn||0)+1;if(o.events)o.events.push([target,t,'weekgrens',eq,o._wref]);if(o.wkDicht){for(const p of pos){const m=markets[p.m],x=(p.d>0?lastC[p.m]:lastC[p.m]+(m._s||0))*(1-p.d*C.slip);bal+=p.u*(x-p.e)*p.d}pos=[];for(const q of orders)q.length=0}}
  if(o.audit){o.audit.laag=Math.min(o.audit.laag??100,eq);o.audit.eq=eq;o.audit.peak=Math.max(o.audit.peak??100,eq)}
  // Optionele onderzoekstoets: alleen slagen met vier feitelijke instapdagen.
  // Geen verzonnen dagen toevoegen. De portefeuille blijft tot dan doorhandelen.
  const quarter=(t+300000)%900000===0;
  if(!uit&&eq>=100+target&&o.strictDays&&days.size>=4&&(!o.quarterTarget||quarter)){
   if(o.events)o.events.push([target,t,"doel"]);
   return {res:1,t,days:days.size};
  }
  // 1-Step: slagen bij doel, mits de beste dag (gesloten) hoogstens de helft van de totale winst is; anders doorhandelen.
  if(o.one&&eq>=100+target){if(Math.max(o._best??0,eq-(o._ds??100))<=.5*(eq-100))return {res:1,t};}
  else if(!uit&&eq>=100+target&&!o.strictDays){const extra=Math.max(0,4-days.size);return {res:1,t:t+extra*1.4*DAY,kaal:t}}
  if(o.wknd)for(const mi of touched){const m=markets[mi],j=ptr[mi][k];if(m.M[j+1]&&m.M[j+1].t-m.M[j].t>81e5){pos=pos.filter(p=>{if(p.m!==mi)return true;const x=(p.d>0?m._b.c:m._b.c+m._s)*(1-p.d*C.slip);if(o.book)p.tc=t,p.close=x;bal+=p.u*(x-p.e)*p.d;return false});orders[mi]=[]}}
  // uurslot per markt: strategie
  if(!uit&&o.eqCap&&pos.length&&(!o.quarterCap||quarter)){const px=p=>lastC[p.m]+(p.d<0?(markets[p.m]._s||0):0);const open=pos.reduce((q,p)=>q+p.u*Math.max(0,(px(p)-p.sl)*p.d),0),cap=(o.lock&&eq>=100+target*o.lock?o.eqCap/2:o.eqCap)*(o.fixedBudget?Math.min(100,eq):eq)*(o.capF?o.capF(bal):1)/100+(o.dagR?Math.max(o.dagR==='winst'?0:-99,eq-ref):0);if(open>cap){if(o.events)o.events.push([target,t,"cap",cap/open]);const f=Math.max(0,cap/open);for(const p of pos){const dist=(px(p)-p.sl)*p.d;if(dist>0){p.sl=px(p)-p.d*dist*f}}o._tight=(o._tight||0)+1}}
  for(const mi of touched){const m=markets[mi],j=ptr[mi][k];if(!m.last[j])continue;const hi=m.hIdx[j];if(hi<0)continue;const H=m.H,b=H[hi],s=m._s;
   if(locks[mi]&&m.reentry==='top'&&b.c>locks[mi].peak)locks[mi]=null;
   const mine=pos.filter(p=>p.m===mi);
   if(m.S.manage&&!uit)for(const p of mine){const ns=m.S.manage(H,hi,p,m.ctx);if(ns!=null)p.sl=p.d>0?Math.max(p.sl,ns):Math.min(p.sl,ns)}
   if(m.S.exit&&!uit)pos=pos.filter(p=>{if(p.m!==mi)return true;if(m.S.exit(H,hi,p,m.ctx)){if(o.book)p.tc=t,p.close=p.d>0?b.c:b.c+s;bal+=p.u*((p.d>0?b.c:b.c+s)-p.e)*p.d;return false}return true});
   if(uit&&o.klaar)continue;   // Ronde 121: kantoor uit, de klaargezette orders blijven bij de broker staan
   orders[mi]=(m.S.orders(H,hi,m.ctx,{bal,eq,target,pos:pos.filter(p=>p.m===mi)})||[]);
   if(o.klaar===2)for(const od of orders[mi].filter(x=>x.type==='stop'&&/^[TB]$/.test(x.tag))){const a=(od.px-od.sl)/3,n=pos.filter(p=>p.m===mi&&p.tag===od.tag).length;for(let q=n+1;q<(od.tag==='T'?4:3);q++)orders[mi].push({...od,px:od.px+a*(q-n),sl:od.sl+a*(q-n),bij:true,ladder:true})}}
  for(const mi of touched){const m=markets[mi];if(!m.S.sub)continue;const add=m.S.sub(m.M,ptr[mi][k],m.ctx,{bal,eq,target,pos:pos.filter(p=>p.m===mi)});if(add&&add.length)orders[mi]=orders[mi].filter(x=>!x._done).concat(add)}}
 if(o.book)for(const p of pos)p.close=lastC[p.m]+(p.d<0?markets[p.m]._s:0);
 return {res:0}}
function api(markets){const P=prep(markets);const T=P.T;const at=t0=>{let lo=0,hi=T.length;while(lo<hi){const mid=(lo+hi)>>1;if(T[mid]<t0)lo=mid+1;else hi=mid}return lo};
 const challenge=(t0,o)=>{const tEnd=t0+90*DAY;const a=phase(P,at(t0),tEnd,10,o);if(a.res!==1)return {ok:false,why:a.res<0?'f1-'+a.why:'f1-tijd'};const t2=(Math.floor(a.t/DAY)+1)*DAY;if(t2>=tEnd)return {ok:false,why:'f1-laat'};const c=phase(P,at(t2),tEnd,5,o);if(c.res!==1)return {ok:false,why:c.res<0?'f2-'+c.why:'f2-tijd'};return {ok:true,d:(c.t-t0)/DAY}};
 const evalP=(o,years=[2023,2024,2025,2026],endT)=>{const R={};const last=(endT||T.at(-1))-90*DAY;for(const y of years){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),last);let ok=0,why={};for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY;const r=challenge(t0,o);if(r.ok)ok++;else why[r.why]=(why[r.why]||0)+1}R[y]={ok,why}}return R};
 const fundP=(o,m=12,from=2023,to=2026,endT)=>{let n=0,out=0,paid=0;for(let t0=Date.UTC(from,0,1);t0<Date.UTC(to,0,1);t0+=7*DAY){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>(endT||T.at(-1)))continue;const oo={...o,payout:true};const x=phase(P,at(t0),tEnd,1e9,oo);n++;if(x.res===-1)out++;paid+=oo._paid||0}return {n,out:out/n,pm:paid/n/m}};
 return {evalP,fundP,P}}
module.exports={api,phase,prep};
