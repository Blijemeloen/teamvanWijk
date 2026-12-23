// Ronde 108: TVW-ORB als onderdeel in de challenge-motor (o2/engP.cjs, M15, servertijd). Signalen vooraf uit gesloten kaarsen met de regels van het kantoor.
// p: {M, sessies:[['londen',0],...], doel:{soort,waarde}, trend:true = alleen met EMA50/200 mee}
const O=require('../../kantoor/Programma/orb-motor.cjs');
const utc=t=>t-(O.newYork(t-2*O.HR)+7)*O.HR;
function orb(p){const K=p.M.map(b=>({t:utc(b.t),o:b.o,h:b.h,l:b.l,c:b.c,v:b.v||0,s:0})),F=O.kenmerken(K),ix=new Map(K.map((k,i)=>[k.t,i])),S=new Map();
 for(const [id,schuif] of p.sessies)for(let dag=Math.floor(K[0].t/O.DAG)*O.DAG;dag<=K.at(-1).t;dag+=O.DAG){if(new Date(dag).getUTCDay()%6===0)continue;const s=O.nieuweSessie(id,dag,schuif);let i=ix.get(s.open);if(i==null)continue;
  for(;i<K.length&&K[i].t<s.eind;i++){const e=O.voerKaars(s,K[i]);if(s.status===O.STATUS.af)break;if(!e)continue;const f=F[i],d=e.richting;if(p.trend&&!(f.ema200!=null&&d*(K[i].c-f.ema200)>0&&d*(f.ema50-f.ema200)>0))break;
   const risico=d*(K[i].c-e.stop),a=O.doelAfstand(p.doel,{risico,atr:f.atr,range:s.hoog-s.laag});(S.get(i)||S.set(i,[]).get(i)).push({type:'mkt',dir:d,sl:e.stop,tp:K[i].c+d*a,tag:'O'+id+schuif});break}}
 return {tag:'O',init(){return {}},orders(){return []},manage(){return null},exit(){return false},sub(M,j,c,a){return (S.get(j)||[]).filter(o=>!a.pos.some(q=>q.tag===o.tag)).map(o=>({...o}))}}}
module.exports={orb};
