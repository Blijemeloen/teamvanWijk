// Concept 109. Eis de echte laatste deelbalk voor uurorders en uurbeheer.
const HR=3600000;
function audit(P,m15from,until){
 return P.markets.map(m=>{
  const byTime=new Map(m.H.map(b=>[b.t,b]));
  const hours=new Map(),stats={name:m.name,observed:0,absent:0,incomplete:0,early:0,mismatch:0,overlap:0};
  const since=Date.UTC(2023,0,1);
  let prevEnd=0;
  for(let j=0;j<m.M.length;j++){
   const b=m.M[j],h=Math.floor(b.t/HR)*HR;
   const step=b.step??(m.name==='BTC5'&&b.t<m15from?HR/2:HR/4);
   if(b.t>=since&&b.t<until){
    if(prevEnd>b.t)stats.overlap++;
    const info=hours.get(h)||{duration:0};
    info.duration+=step;info.last=b.t+step;info.close=b.c;
    hours.set(h,info);
   }
   prevEnd=b.t+step;
   m.last[j]=prevEnd===h+HR&&byTime.has(h)?1:0;
  }
  for(const [t,h] of byTime)if(t>=since&&t<until){
   const info=hours.get(t);
   if(!info){stats.absent++;continue}
   stats.observed++;
   if(info.duration!==HR)stats.incomplete++;
   if(info.last<t+HR)stats.early++;
   if(info.close!==h.c)stats.mismatch++;
  }
  return stats;
 });
}
module.exports={audit};
if(require.main===module){
 const a=require('node:assert/strict'),t=Date.UTC(2023,0,2);
 const m={name:'XAU',H:[{t,c:1},{t:t+HR,c:1}],M:[0,15,30,60,75,90,105].map(v=>({t:t+v*60000,c:1})),last:[]};
 const [s]=audit({markets:[m]},0,t+2*HR);
 a.equal(s.early,1);
 a.deepEqual(m.last,[0,0,0,0,0,0,1]);
 console.log('Onvolledig einde geeft geen uurtrigger');
}
