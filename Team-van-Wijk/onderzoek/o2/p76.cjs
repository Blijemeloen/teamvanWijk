const assert=require('node:assert/strict');
// Alleen reeds open trendposities op het H1-slot tellen.
function morning(s,mode){
 assert.equal(s.tag,'A');
 assert(['mee','tegen','vrij'].includes(mode));
 return {...s,orders(B,i,c,acct){
  const orders=s.orders(B,i,c,acct);
  const trend=acct.pos.filter(p=>p.tag==='T');
  if(!trend.length)return mode==='vrij'?orders:[];
  if(mode==='vrij')return [];
  return orders.filter(o=>trend.every(p=>(o.dir===p.d)===(mode==='mee')));
 }};
}
module.exports={morning};
if(require.main===module){
 for(const d of [-1,1])for(const dir of [-1,1]){
  const s={tag:'A',orders:()=>[{dir,risk:.8}]};
  const get=(mode,pos)=>morning(s,mode).orders([],0,null,{pos});
  const t={tag:'T',d},v={tag:'V',d:-d};
  for(const mode of ['mee','tegen','vrij']){
   assert.equal(get(mode,[t,t,v]).length,+(mode===(dir===d?'mee':'tegen')));
   assert.equal(get(mode,[v]).length,+(mode==='vrij'));
   assert.equal(get(mode,[t,{...t,d:-d}]).length,0);
  }
 }
 console.log('Trendrichting, meerdere posities en afwezigheid van trend OK');
}
