'use strict'
// Regels van TVW-ORB (Team van Wijk – Opening Range Breakout M15). Zelfde regels als de EA TVW-ORB.mq5 en het onderzoek (onderzoek/orb).
// Alles in milliseconden UTC en in bied-prijzen. Dit bestand plaatst geen orders en bewaart niets.
const MIN=60000,HR=3600000,DAG=86400000,M15=15*MIN
const STATUS={wacht:'WACHTEN OP SESSIE',bouw:'RANGE OPBOUWEN',klaar:'WACHTEN OP BREAKOUT',bevestigd:'BREAKOUT BEVESTIGD',open:'TRADE GEOPEND',dicht:'TRADE GESLOTEN',afgewezen:'TRADE AFGEWEZEN',af:'SESSIE AFGEROND'}
// ---- tijdzones: Tokio kent geen zomertijd, Londen en New York volgen hun eigen regels
const weekdag=t=>new Date(t).getUTCDay()
const zondag=(jaar,maand,n)=>{const eerste=Date.UTC(jaar,maand,1);return eerste+((7-weekdag(eerste))%7+7*(n-1))*DAG}
const laatsteZondag=(jaar,maand)=>{const einde=Date.UTC(jaar,maand+1,0);return einde-weekdag(einde)*DAG}
function newYork(t){const j=new Date(t).getUTCFullYear();return t>=zondag(j,2,2)+7*HR&&t<zondag(j,10,1)+6*HR?-4:-5}
function londen(t){const j=new Date(t).getUTCFullYear();return t>=laatsteZondag(j,2)+HR&&t<laatsteZondag(j,9)+HR?1:0}
const zones={Tokio:()=>9,Londen:londen,'New York':newYork}
const SESSIES={
 azie:{naam:'Aziatische sessie',zone:'Tokio',start:540,eind:1020},
 londen:{naam:'London Open',zone:'Londen',start:480,eind:990},
 newyork:{naam:'New York Open',zone:'New York',start:480,eind:1020},
 beurs:{naam:'Aandelenopening 09:30 New York',zone:'New York',start:570,eind:960}
}
const VERSCHUIVING=[-60,-30,0,30,60]
// Plaatselijke tijd op een kalenderdag (middernacht UTC van die datum) naar UTC.
function plaatselijk(zone,dag,minuut){const wand=dag+minuut*MIN;return wand-zones[zone](wand-zones[zone](wand)*HR)*HR}
function tijden(id,dag,schuif=0,instelling=SESSIES[id]){const s=instelling,open=plaatselijk(s.zone,dag,s.start+schuif);return {open,range:open+2*M15,eind:plaatselijk(s.zone,dag,s.eind)}}
// Kalenderdag in de zone van de sessie op moment t.
function lokaleDag(id,t){const u=t+zones[SESSIES[id].zone](t)*HR;return Math.floor(u/DAG)*DAG}
const serverdag=t=>Math.floor((t+(newYork(t)+7)*HR)/DAG)
function nachten(van,tot){let n=0;for(let d=serverdag(van)+1;d<=serverdag(tot);d++){const w=((d+4)%7+7)%7;n+=w===0||w===6?0:w===4?3:1}return n}
// ---- sessie als toestandsmachine: voer gesloten M15-kaarsen in tijdvolgorde
function nieuweSessie(id,dag,schuif=0,instelling){return {id,dag,schuif,...tijden(id,dag,schuif,instelling),status:STATUS.wacht,kaarsen:[],hoog:null,laag:null,reden:''}}
function voerKaars(s,k){
 if(k.t<s.open||s.status===STATUS.af&&s.hoog==null)return null
 if(k.t<s.range){
  s.kaarsen.push(k);s.status=STATUS.bouw
  if(k.t===s.open+M15){
   if(s.kaarsen.length===2&&s.kaarsen[0].t===s.open){s.hoog=Math.max(s.kaarsen[0].h,k.h);s.laag=Math.min(s.kaarsen[0].l,k.l)}
   if(s.hoog!=null&&s.hoog>s.laag)s.status=STATUS.klaar
   else{s.hoog=s.laag=null;s.status=STATUS.af;s.reden='De eerste twee M15-candles zijn niet volledig.'}
  }
  return null
 }
 if(s.hoog==null){s.status=STATUS.af;s.reden=s.reden||'De eerste twee M15-candles zijn niet volledig.';return null}
 const slot=k.t+M15
 if(slot>=s.eind){s.status=STATUS.af;return null}
 const richting=k.c>s.hoog?1:k.c<s.laag?-1:0
 return richting?{richting,t:slot,kaars:k,stop:richting>0?s.laag:s.hoog}:null
}
// ---- winstdoel als prijsafstand in dollars per ounce (nooit in brokerpunten)
const DOELEN=[...[1,2,3,5,7.5,10,15,20].map(waarde=>({soort:'dollar',waarde})),...[.5,1,1.5,2,3].map(waarde=>({soort:'rr',waarde})),...[1,2,3].map(waarde=>({soort:'atr',waarde})),...[.5,1,2].map(waarde=>({soort:'range',waarde}))]
const getal=x=>String(x).replace('.',',')
const doelNaam=d=>d.soort==='dollar'?'$'+(d.waarde%1?d.waarde.toFixed(2).replace('.',','):d.waarde)+({10:' (A)',15:' (B)',20:' (C)'}[d.waarde]||''):d.soort==='rr'?'1:'+getal(d.waarde)+(d.waarde===1?' (D)':''):d.soort==='atr'?getal(d.waarde)+'x ATR':getal(d.waarde)+'x range'
function doelAfstand(doel,{risico,atr,range}){const a=doel.waarde*(doel.soort==='dollar'?1:doel.soort==='rr'?risico:doel.soort==='atr'?atr:range);return Number.isFinite(a)&&a>0?a:null}
// ---- lotgrootte uit de contractgegevens van MT5; commissie telt mee in het risico, altijd naar beneden afgerond
function lots({vermogen,risicoPct,afstand,tickSize,tickValue,commissiePerLot=0,minLot,maxLot,lotStap}){
 if(![vermogen,risicoPct,afstand,tickSize,tickValue,minLot,maxLot,lotStap].every(x=>Number.isFinite(x)&&x>0)||!(commissiePerLot>=0))return {lots:0,reden:'De contractgegevens zijn niet compleet.'}
 const budget=vermogen*risicoPct/100,perLot=afstand/tickSize*tickValue+commissiePerLot,ruw=budget/perLot
 const n=Math.min(maxLot,Math.floor(ruw/lotStap+1e-9)*lotStap),af=+n.toFixed(8)
 if(af<minLot)return {lots:0,budget,perLot,risico:minLot*perLot,reden:'Het kleinste lot kost meer dan het ingestelde risico.'}
 return {lots:af,budget,perLot,risico:af*perLot,reden:''}
}
// ---- kaarsen en kenmerken (alleen gesloten kaarsen)
function naarM15(balken){const r=[];for(const b of balken){const t=Math.floor(b.t/M15)*M15,k=r.at(-1);if(!k||k.t!==t)r.push({t,o:b.o,h:b.h,l:b.l,c:b.c,v:b.v||0,s:b.s});else{k.h=Math.max(k.h,b.h);k.l=Math.min(k.l,b.l);k.c=b.c;k.v+=b.v||0}}return r}
const mediaan=a=>[...a].sort((x,y)=>x-y)[Math.floor(a.length/2)]
function kenmerken(K){
 const TR=K.map((k,i)=>i?Math.max(k.h,K[i-1].c)-Math.min(k.l,K[i-1].c):k.h-k.l),uit=[],atr=[]
 const lijn=()=>({n:0,ema:0,kant:0,slot(c){this.ema=this.n?this.ema+2/51*(c-this.ema):c;this.n++;this.kant=this.n<50?0:c>this.ema?1:-1}})
 const h1=lijn(),h4=lijn();let e50=0,e200=0,som=0,vol=0
 const groep=(t,uren)=>uren===1?Math.floor(t/HR):Math.floor((t+(newYork(t)+7)*HR)/(4*HR))
 K.forEach((k,i)=>{
  let s=0;for(let j=Math.max(0,i-13);j<=i;j++)s+=TR[j]
  atr.push(s/Math.min(14,i+1));som+=atr[i];if(i>=1840)som-=atr[i-1840]
  e50=i?e50+2/51*(k.c-e50):k.c;e200=i?e200+2/201*(k.c-e200):k.c
  // een uur- of 4-uurskaars telt pas als hij dicht is: laatste M15 van de groep, of de volgende groep is begonnen
  for(const [l,u] of [[h1,1],[h4,4]]){if(i&&groep(K[i-1].t,u)!==groep(k.t,u)&&!l.klaar)l.slot(K[i-1].c);l.klaar=groep(k.t,u)!==groep(k.t+M15,u);if(l.klaar)l.slot(k.c)}
  uit.push({atr:atr[i],atrGem:i>=1840?som/1840:null,ema50:e50,ema200:i>=600?e200:null,volGem:i>=20?vol/20:null,h1:h1.kant,h4:h4.kant})
  vol+=k.v||0;if(i>=20)vol-=K[i-20].v||0
 })
 return uit
}
// ---- één trade naspelen op fijne balken (M5 of M15). Raken stop en doel dezelfde balk, dan telt de stop.
const KOSTEN={echt:{k:1,slip:.00002},hoog:{k:1.6,slip:.00006},x3:{k:2.5,slip:.0001}}
function speelTrade(B,i0,{d,in:prijs,stop,doel,eind,beheer={},vers=false,atr=0},kost,lengte){
 const koop=d>0,risico=Math.abs(prijs-stop),erger=(p,q)=>koop?p<=q:p>=q,beter=(p,q)=>koop?p>q:p<q,beste=(p,q)=>koop?Math.max(p,q):Math.min(p,q)
 let s=stop,top=prijs,helft=null
 const klaar=(i,p,reden,slip)=>{const x=slip?p*(1-d*kost.slip):p;return {i,t:B[i].t+lengte-1000,uit:x,winst:d*(x-prijs)*(helft==null?1:.5)+(helft==null?0:.5*d*(helft-prijs)),reden}}
 for(let i=i0;i<B.length;i++){
  const b=B[i],sp=b.s*kost.k,ask=koop?0:sp,open=b.o+ask,slecht=koop?b.l:b.h+ask,goed=koop?b.h:b.l+ask,slot=b.c+ask
  if(i>i0&&erger(open,s))return klaar(i,open,'stop',true)
  if(erger(slecht,s))return klaar(i,s,'stop',true)
  if(!(vers&&i===i0)){
   const eenR=prijs+d*risico
   if(beheer.helft&&helft==null&&beter(goed,eenR)&&beter(doel,eenR))helft=eenR
   if(beter(goed,doel))return klaar(i,doel,'doel',false)
   top=beste(top,goed);const mee=d*(top-prijs)
   if(beheer.be&&mee>=beheer.be*risico)s=beste(s,prijs)
   if(beheer.trail&&mee>=risico)s=beste(s,top-d*risico)
   if(beheer.trailAtr)s=beste(s,top-d*beheer.trailAtr*atr)
   if(helft!=null)s=beste(s,prijs)
  }
  if(beheer.slot&&b.t+lengte>=eind)return klaar(i,slot,'sessie-einde',true)
 }
 const l=B.at(-1),x=l.c+(koop?0:l.s*kost.k);return {i:B.length-1,t:l.t+lengte-1000,uit:x,winst:d*(x-prijs)*(helft==null?1:.5)+(helft==null?0:.5*d*(helft-prijs)),reden:'einde koersen'}
}
// Hele reeks naspelen: één trade per sessie, één positie tegelijk. opties: {id,schuif,doel,tweede,filter(e),beheer,retest,kosten,van,tot,commissie}
function naspelen(balken,o,voor={}){
 const B=balken,K=voor.K||naarM15(B),F=voor.F||kenmerken(K),lengte=voor.lengte||5*MIN,kost={...KOSTEN[o.kosten||'echt']},com=(o.commissie??.00003)*kost.k,ix=voor.ix||(voor.ix=new Map(K.map((k,i)=>[k.t,i])))
 const fijn=t=>{let a=0,z=B.length;while(a<z){const m=(a+z)>>1;if(B[m].t<t)a=m+1;else z=m}return a}
 const uit=[],ranges=[];let vrij=-1
 for(let dag=Math.floor((o.van??K[0].t)/DAG)*DAG;dag<=(o.tot??K.at(-1).t);dag+=DAG){
  if(weekdag(dag)%6===0)continue
  const s=nieuweSessie(o.id,dag,o.schuif||0);let i=ix.get(s.open);if(i==null)continue
  const vorige=ranges.length>=20?mediaan(ranges.slice(-20)):null;let wacht=0,aantal=0,gemeten=false
  for(;i<K.length&&K[i].t<s.eind;i++){
   const e=voerKaars(s,K[i])
   if(!gemeten&&s.hoog!=null){gemeten=true;ranges.push(s.hoog-s.laag)}
   if(s.status===STATUS.af)break
   if(!e||e.t<=wacht)continue
   const range=s.hoog-s.laag,f=F[i],deel=K[i].h>K[i].l?(e.richting>0?K[i].c-s.hoog:s.laag-K[i].c)/(K[i].h-K[i].l):0
   const info={...e,...f,range,rangeMediaan:vorige,deel,volume:K[i].v,sessie:s,index:i}
   let j=fijn(e.t),prijs,vers=false
   if(o.retest){const rand=e.richting>0?s.hoog:s.laag;for(;j<B.length&&B[j].t<s.eind;j++){const sp=B[j].s*kost.k;if(e.richting>0?B[j].l+sp<rand:B[j].h>rand){prijs=e.richting>0?Math.min(rand,B[j].o+sp):Math.max(rand,B[j].o);break}}vers=true}
   else if(j<B.length&&B[j].t<e.t+M15)prijs=e.richting>0?(B[j].o+B[j].s*kost.k)*(1+kost.slip):B[j].o*(1-kost.slip)
   const risico=prijs==null?0:e.richting*(prijs-e.stop)
   if(!(risico>0))break
   if(e.t<=vrij||(aantal===0&&o.filter&&!o.filter(info)))break
   const afstand=doelAfstand(o.doel,{risico,atr:f.atr,range}),r=speelTrade(B,j,{d:e.richting,in:prijs,stop:e.stop,doel:prijs+e.richting*afstand,eind:s.eind,beheer:o.beheer,vers,atr:f.atr},kost,lengte)
   const commissie=prijs*com,rente=nachten(B[j].t,r.t)*prijs*(e.richting>0?.0002:.00005),netto=r.winst-commissie-rente
   uit.push({in:B[j].t,uit:r.t,richting:e.richting,hoog:s.hoog,laag:s.laag,prijs,stop:e.stop,slot:r.uit,reden:r.reden,netto,risico:risico+commissie,R:netto/(risico+commissie),nummer:++aantal,signaal:e.t})
   vrij=r.t
   if(o.tweede&&aantal===1&&r.reden==='stop'&&r.t<s.eind){wacht=r.t;continue}
   break
  }
 }
 return uit
}
module.exports={MIN,HR,DAG,M15,STATUS,SESSIES,VERSCHUIVING,DOELEN,KOSTEN,doelNaam,doelAfstand,newYork,londen,zones,plaatselijk,tijden,lokaleDag,nachten,nieuweSessie,voerKaars,lots,naarM15,kenmerken,mediaan,speelTrade,naspelen}
