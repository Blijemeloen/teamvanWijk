// Uurreeksen: R = echte XAU (t/m 2025-06-05), P = PAXG gefilterd op goud-handelsuren (ma 01:00 - vr 23:00 servertijd), H = R daarna P (geschaald).
const {paxg,xau,HR,DAY}=require('./paxg.cjs');
const goldHour=t=>{const d=new Date(t),w=d.getUTCDay(),h=d.getUTCHours();if(w===0||w===6)return false;if(h===0)return w!==1?true:false;return true};
function P(){return paxg().filter(b=>goldHour(b.t)&&!(new Date(b.t).getUTCDay()===1&&new Date(b.t).getUTCHours()<1))}
function R(){return xau()}
function H(){const r=R(),cut=Date.UTC(2025,5,6);const a=r.filter(b=>b.t<cut);const p=P();const m=new Map(p.map(b=>[b.t,b]));const ratios=[];for(const b of a.slice(-500)){const q=m.get(b.t);if(q)ratios.push(q.c/b.c)}ratios.sort((x,y)=>x-y);const k=ratios[ratios.length>>1];
 return a.concat(p.filter(b=>b.t>=cut).map(b=>({t:b.t,o:b.o/k,h:b.h/k,l:b.l/k,c:b.c/k,src:'P'})))}
module.exports={R,P,H,HR,DAY};
