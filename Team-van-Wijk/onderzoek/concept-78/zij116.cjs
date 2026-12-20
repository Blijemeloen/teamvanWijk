// Concept 116. Meet de afgelegde weg en de wisselingen rond de gemiddelde slotprijs.
const H=3600000;
const middle=require('./midden118.cjs');
function band(B,i,times){
 if(i<47)return null;
 const from=i-47;
 let sum=0,path=0,lo=Infinity,hi=-Infinity;
 for(let j=from;j<=i;j++){
  const b=B[j];
  if(j>from){
   const prev=B[j-1],gap=b.t-prev.t;
   if(gap!==H&&!(gap===2*H&&new Date(b.t).getUTCHours()===1))return null;
   path+=Math.abs(b.c-prev.c);
  }
  for(let k=0;k<4;k++)if(!times.has(b.t+k*H/4))return null;
  sum+=b.c;lo=Math.min(lo,b.l);hi=Math.max(hi,b.h);
 }
 if(!(path>0)||Math.abs(B[i].c-B[from].c)>.15*path)return null;
 const mid=sum/48;
 let last=0,flips=0;
 for(let j=from;j<=i;j++){
  const side=Math.sign(B[j].c-mid);
  if(!side)continue;
  if(last&&side!==last)flips++;
  last=side;
 }
 return flips>=4?{mid,lo,hi}:null;
}
function apply(mode,list,acct,zone,bar,stats){
 if(mode==='middle')return middle.apply(list,acct,zone,bar,stats);
 if(mode==='keep'||!zone||acct.target!==10)return list;
 if(mode==='cap2'){
  return list.map(d=>{
   if(d.tag!=='A'||d.type!=='mkt'||!Number.isFinite(d.tp))return d;
   const risk=d.dir*(bar.c-d.sl);
   if(!(risk>0)||d.dir*(d.tp-bar.c)<=2*risk)return d;
   stats.edits++;
   return {...d,tp:bar.c+d.dir*2*risk};
  });
 }
 if(mode==='skip'){
  if(acct.pos.some(p=>p.tag==='T'))return list;
  return list.filter(d=>{
   if(d.tag!=='T')return true;
   stats.edits++;
   return false;
  });
 }
 throw Error('Onbekende variant');
}
function attach(m,mode,times,stats){
 const prior=m.S,zones=m.H.map((_,i)=>band(m.H,i,times));
 m.S={...prior,orders(B,i,c,acct){
  const list=prior.orders(B,i,c,acct);
  return apply(mode,list,acct,zones[i],B[i],stats());
 }};
 return zones;
}
module.exports={band,apply,attach};
