// Meet H1-dekking van daadwerkelijk gebruikte uitvoeringsreeksen.
const {MK}=require('./mkt.cjs'),{load}=require('./mt5c.cjs');
const assert=require('node:assert/strict');
const HR=3600000,from=Date.UTC(2023,0,1),end=Date.UTC(2026,11,1);
const used=b=>b.t>=from&&b.t<end;
for(const name of ['XAU','BTC5']){
 const H=MK[name].H().filter(used),M=MK[name].M(),subs=new Map();
 const cut=name==='BTC5'?load('BTCUSD','M15')[0].t:from;
 for(const bars of [H,M])for(let i=1;i<bars.length;i++)assert(bars[i].t>bars[i-1].t);
 for(const b of M.filter(used)){
  const h=Math.floor(b.t/HR)*HR;
  if(!subs.has(h))subs.set(h,[]);
  subs.get(h).push(b);
 }
 const hourly=new Set(H.map(b=>b.t));
 for(const y of [2023,2024,2025,2026]){
  const year=b=>new Date(b.t).getUTCFullYear()===y;
  const bars=H.filter(year);
  let onvolledig=0,afwijkend=0;
  for(const h of bars){
   const parts=subs.get(h.t)||[],step=h.t<cut?HR/2:HR/4;
   if(parts.length!==HR/step||parts.some((b,i)=>b.t!==h.t+i*step)){onvolledig++;continue}
   if(parts[0].o!==h.o||parts.at(-1).c!==h.c||Math.max(...parts.map(b=>b.h))!==h.h||Math.min(...parts.map(b=>b.l))!==h.l)afwijkend++;
  }
  console.log(name,y,JSON.stringify({uren:bars.length,onvolledig,afwijkend,zonderH1:M.filter(b=>used(b)&&year(b)&&!hourly.has(Math.floor(b.t/HR)*HR)).length,buitenEinddatum:M.filter(b=>year(b)&&b.t>=end).length}));
 }
}
