// Afgewezen uitbraak van goud. Alleen een stoporder voor het volgende handelsuur.
const {atrH}=require('./stratH.cjs');
function rejection(mode){
 if(!['kort','lang','beide','kort2'].includes(mode))throw Error(mode);
 return {tag:'J',init:B=>atrH(B,48),
 orders(B,i,a,acct){
  if(i<48||!(a[i]>0)||acct.pos.some(p=>p.tag==='J'))return [];
  const b=B[i],prior=B.slice(i-48,i);
  const hi=Math.max(...prior.map(x=>x.h)),lo=Math.min(...prior.map(x=>x.l));
  if(b.h>hi&&b.l<lo)return [];
  const mid=(b.h+b.l)/2;
  let d=0;
  if(mode!=='lang'&&b.h>hi&&b.c<hi&&b.c<mid)d=-1;
  if((mode==='lang'||mode==='beide')&&b.l<lo&&b.c>lo&&b.c>mid)d=1;
  if(!d)return [];
  const px=d>0?b.h:b.l,dist=b.h-b.l+.25*a[i];
  return [{tag:'J',dir:d,type:'stop',px,sl:px-d*dist,tp:px+d*dist*(mode==='kort2'?2:1)}];
 }};
}
module.exports={rejection};
if(require.main===module){
 const assert=require('node:assert/strict'),B=Array.from({length:48},()=>({h:102,l:100,c:101}));
 const run=(mode,b,pos=[])=>{
  const s=rejection(mode),H=B.concat(b);
  return s.orders(H,48,s.init(H),{pos});
 };
 const b={h:103,l:101,c:101.5};
 assert.equal(run('kort',b)[0].dir,-1);
 assert.equal(run('lang',{h:101,l:99,c:100.5})[0].dir,1);
 assert.deepEqual(run('kort',b,[{tag:'J'}]),[]);
 assert.deepEqual(run('beide',{...b,l:99}),[]);
 assert.deepEqual(run('kort',{...b,c:102.5}),[]);
 console.log('Afwijzing, richting, dubbele uitbraak en open positie OK');
}
