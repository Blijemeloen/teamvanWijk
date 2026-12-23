'use strict'
// Register van TVW-ORB: van elke uitbraak één regel met kenmerken, verloop en de uitkomst van alle 19 winstdoelen.
// Zelfde code voor de historie uit het onderzoek (onderzoek/orb/boek.cjs) en voor nieuwe uitbraken in het kantoor. Plaatst geen orders.
const O=require('./orb-motor.cjs')
const {MIN,DAG,M15,DOELEN,KOSTEN}=O
// De vier sessies op hun gewone starttijd, plus Azië een uur later: de enige opzet uit ronde 108 die nog gevolgd wordt.
const OPZET=[
 {id:'azie',schuif:0,naam:'Azië'},{id:'londen',schuif:0,naam:'Londen'},{id:'newyork',schuif:0,naam:'New York'},
 {id:'beurs',schuif:0,naam:'Aandelenopening'},{id:'azie',schuif:60,naam:'Azië een uur later'}
]
const VAST=['dag','opzet','richting','minutenNa','range','rangeBp','rangeX','rangeAtr','atrX','volX','deel','ema','h1','h4','nieuws','vals','gedraaid','mfe','mae','extra']
const KOP=[...VAST,...DOELEN.map(O.doelNaam),'hoog','laag','instap','signaal']
const WACHT=28*DAG
const rond=(x,n)=>x==null||!Number.isFinite(x)?null:Math.round(x*n)/n
const datum=t=>+new Date(t).toISOString().slice(0,10).replace(/-/g,'')
// Kaarsen B (M5 of M15, bied, met spread s in dollars) → regels. nieuws: gesorteerde tijden in ms; nieuwsGaten: [van,tot] zonder agenda.
function maak(B,{lengte=M15,van,tot,nieuws=null,nieuwsGaten=[],opzetten=OPZET.map((x,i)=>i)}={}){
 const K=lengte===M15?B:O.naarM15(B),F=O.kenmerken(K),ix=new Map(K.map((k,i)=>[k.t,i])),uit=[]
 if(!K.length)return uit
 const fijn=t=>{let a=0,z=B.length;while(a<z){const m=(a+z)>>1;if(B[m].t<t)a=m+1;else z=m}return a}
 const nieuwsBij=t=>{if(!nieuws||nieuwsGaten.some(g=>t>=g[0]&&t<g[1]))return null;let a=0,z=nieuws.length;while(a<z){const m=(a+z)>>1;if(nieuws[m]<t-15*MIN)a=m+1;else z=m}return a<nieuws.length&&nieuws[a]<=t+30*MIN?1:0}
 const einde=K.at(-1).t+M15
 for(const n of opzetten){
  const {id,schuif}=OPZET[n],ranges=[]
  for(let dag=O.lokaleDag(id,K[0].t);dag<=O.lokaleDag(id,einde);dag+=DAG){
   if(new Date(dag).getUTCDay()%6===0)continue
   const s=O.nieuweSessie(id,dag,schuif);let i=ix.get(s.open);if(i==null)continue
   let e=null
   for(;i<K.length&&K[i].t<s.eind;i++){e=O.voerKaars(s,K[i]);if(e||s.status===O.STATUS.af)break}
   if(s.hoog==null)continue
   const range=s.hoog-s.laag,med=ranges.length>=20?O.mediaan(ranges.slice(-20)):null;ranges.push(range)
   // Pas vastleggen als de sessie helemaal voorbij is en alle doelen zijn uitgespeeld. Loopt een ver doel na vier weken nog, dan telt de koers van dat moment.
   if(!e||s.eind>einde||van!=null&&dag<van||tot!=null&&dag>=tot)continue
   const j=fijn(e.t);if(j>=B.length||B[j].t>=e.t+M15)continue
   const d=e.richting,k=K[i],f=F[i],kost=KOSTEN.echt,prijs=d>0?(B[j].o+B[j].s)*(1+kost.slip):B[j].o*(1-kost.slip),risico=d*(prijs-e.stop);if(!(risico>0))continue
   // verloop tot de stop of het einde van de sessie, op de koers waarop de positie sluit
   let top=0,tegen=0,tegenBijTop=0,gedraaid=0,vals=0
   for(let q=j;q<B.length&&B[q].t<s.eind;q++){const b=B[q],a=d>0?0:b.s,slecht=d>0?prijs-b.l:b.h+a-prijs,goed=d>0?b.h-prijs:prijs-b.l-a
    tegen=Math.max(tegen,Math.min(slecht,risico));if(slecht>=risico){gedraaid=1;break}
    if(goed>top){top=goed;tegenBijTop=tegen}}
   for(let q=i+1;q<=i+4&&q<K.length;q++)if(d>0?K[q].c<=s.hoog:K[q].c>=s.laag){vals=1;break}
   const R=[];let extra=0,af=true
   for(const doel of DOELEN){const u={}
    for(const [naam,c] of [['echt',KOSTEN.echt],['hoog',KOSTEN.hoog]]){const p=d>0?(B[j].o+B[j].s*c.k)*(1+c.slip):B[j].o*(1-c.slip),r=d*(p-e.stop),t=O.speelTrade(B,j,{d,in:p,stop:e.stop,doel:p+d*O.doelAfstand(doel,{risico:r,atr:f.atr,range}),eind:s.eind,atr:f.atr},c,lengte),com=p*.00003*c.k
     if(t.reden==='einde koersen'&&einde-e.t<WACHT)af=false
     u[naam]=(t.winst-com-O.nachten(B[j].t,t.t)*p*(d>0?.0002:.00005))/(r+com)}
    R.push(rond(u.echt,100));extra+=(u.echt-u.hoog)/DOELEN.length}
   if(!af)continue
   const mee=x=>x?x===d?1:-1:0,trend=f.ema200==null?null:d*(k.c-f.ema200)>0&&d*(f.ema50-f.ema200)>0?1:d*(k.c-f.ema200)<0&&d*(f.ema50-f.ema200)<0?-1:0
   uit.push({dag:datum(dag),opzet:n,richting:d,minutenNa:(e.t-s.range)/MIN,range:rond(range,100),rangeBp:rond(range/k.c*1e4,10),rangeX:med?rond(range/med,100):null,rangeAtr:rond(range/f.atr,100),
    atrX:f.atrGem?rond(f.atr/f.atrGem,100):null,volX:f.volGem&&k.v?rond(k.v/f.volGem,100):null,deel:rond(k.h>k.l?(d>0?k.c-s.hoog:s.laag-k.c)/(k.h-k.l):0,100),ema:trend,h1:mee(f.h1),h4:mee(f.h4),
    nieuws:nieuwsBij(e.t),vals,gedraaid,mfe:rond(top/risico,100),mae:rond((top>0?tegenBijTop:tegen)/risico,100),extra:rond(extra,1000),R,hoog:rond(s.hoog,100),laag:rond(s.laag,100),instap:rond(prijs,100),signaal:e.t})
  }
 }
 return uit.sort((a,b)=>a.signaal-b.signaal)
}
const cel=x=>x==null?'':String(x)
const regel=(r,prijzen=true)=>[...VAST.map(k=>cel(r[k])),...r.R.map(cel),...(prijzen?[r.hoog,r.laag,r.instap,r.signaal]:[null,null,null,null]).map(cel)].join(';')
// Tekst → regels. Een kapotte of dubbele regel telt niet mee en stopt de rest niet.
function lees(tekst){
 const uit=[],gezien=new Set()
 for(const l of String(tekst||'').split(/\r?\n/)){
  const x=l.split(';');if(x.length!==KOP.length||!/^20\d{6}$/.test(x[0]))continue
  const v=x.map(y=>y===''?null:+y);if(v.some(y=>y!=null&&!Number.isFinite(y)))continue
  const r=Object.fromEntries(VAST.map((k,i)=>[k,v[i]]));r.R=v.slice(VAST.length,VAST.length+DOELEN.length)
  if(!OPZET[r.opzet]||Math.abs(r.richting)!==1||r.extra==null||r.R.some(y=>y==null))continue
  const sleutel=r.dag+'-'+r.opzet;if(gezien.has(sleutel))continue
  gezien.add(sleutel);[r.hoog,r.laag,r.instap,r.signaal]=v.slice(-4);uit.push(r)
 }
 return uit
}
module.exports={OPZET,VAST,KOP,maak,regel,lees}
