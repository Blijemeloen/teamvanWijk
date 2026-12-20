const {atrH}=require('./stratH.cjs');
const assert=require('node:assert/strict');
function retest(mode){
 assert(['long','short','both'].includes(mode));
 return {tag:'RT',init(B){
  const a=atrH(B,48),signals=new Map(),hr=3600000;
  let active;
  for(let i=48;i<B.length;i++){
   const b=B[i];
   if(b.t-B[i-1].t!==hr)active=null;
   if(active){
    const {dir,level,expiry}=active;
    if(i>expiry||dir*(b.c-level)<=0)active=null;
    else if(dir>0?b.l<=level:b.h>=level){
     const px=dir>0?b.h:b.l,dist=b.h-b.l+.25*a[i];
     if(dist>0&&dir*(b.c-b.o)>0&&(mode==='both'||mode===(dir>0?'long':'short')))
      signals.set(i,{dir,type:'stop',px,sl:px-dir*dist,tp:px+2*dir*dist,tag:'RT'});
     active=null;
    }
   }
   const prior=B.slice(i-24,i),hi=Math.max(...prior.map(x=>x.h)),lo=Math.min(...prior.map(x=>x.l));
   if(b.c>hi||b.c<lo)active={dir:b.c>hi?1:-1,level:b.c>hi?hi:lo,expiry:i+6};
  }
  return signals;
 },orders(B,i,s,acct){
  if(!s.has(i)||acct.pos.some(p=>p.tag==='RT'))return [];
  return [{...s.get(i)}];
 }};
}
module.exports={retest};
if(require.main===module){
 const B=Array.from({length:52},(_,i)=>({t:i*3600000,o:99,h:100,l:98,c:99}));
 Object.assign(B[48],{h:102,c:101});
 Object.assign(B[49],{o:100,h:102,l:99,c:101});
 const r=retest('long'),s=r.init(B);
 assert.equal(s.get(49).px,102);
 assert.deepEqual(s.get(49),r.init(B.slice(0,50)).get(49));
 assert(!retest('short').init(B).has(49));
 assert(!r.init(B.map((b,i)=>({...b,t:b.t+(i>=49?3600000:0)}))).has(49));
 assert(!r.init(B.map((b,i)=>({...b,c:i===49?99:b.c}))).has(49));
 console.log('Hertest, richting, onderbreking, afkapping en ongeldig slot OK');
}
