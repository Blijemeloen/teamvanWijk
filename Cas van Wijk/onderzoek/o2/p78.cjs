// Scheid de richting van de aanwezigheid van de trendpositie (T koopt alleen).
const assert=require('node:assert/strict');
function bias(s,mode){
 assert.equal(s.tag,'A');
 assert(['koop','verkoop','geenHedge'].includes(mode));
 return {...s,orders(B,i,c,acct){
  const orders=s.orders(B,i,c,acct);
  if(mode==='geenHedge'&&!acct.pos.some(p=>p.tag==='T'))return orders;
  return orders.filter(o=>o.dir===(mode==='verkoop'?-1:1));
 }};
}
module.exports={bias};
if(require.main===module){
 const s={tag:'A',orders:()=>[{dir:1},{dir:-1}]};
 for(const pos of [[],[{tag:'T',d:1}],[{tag:'V',d:-1}]]){
  const dirs=m=>bias(s,m).orders([],0,null,{pos}).map(o=>o.dir);
  assert.deepEqual(dirs('koop'),[1]);
  assert.deepEqual(dirs('verkoop'),[-1]);
  assert.deepEqual(dirs('geenHedge'),pos[0]?.tag==='T'?[1]:[1,-1]);
 }
 console.log('Richting met en zonder trend gecontroleerd');
}
