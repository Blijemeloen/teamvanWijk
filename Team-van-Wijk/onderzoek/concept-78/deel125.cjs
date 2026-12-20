// Concept 125. Laat de saldotrede afhangen van geboekte resultaten per markt.
// Geen gebruik van actuele koersen of toekomstige sluitingen.
const assert=require('node:assert/strict');
const tier=b=>b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1;
function scale(o,s){
 return {...o,book:[],local:true,sz:input=>{
  const {bal,own}=input;
  const shared=tier(bal);
  const individual=tier(own);
  const next=bal<96?Math.min(shared,individual):individual;
  if(next!==shared)s.changed=(s.changed||0)+1;
  return o.sz(input)*(next/shared);
 }};
}
function ledger(book,bal){
 const sums=[0,0];
 for(const p of book){
  sums[p.m]+=p.net;
  if(p.close!=null)sums[p.m]+=p.d*p.u*(p.close-p.e);
 }
 assert(Math.abs(100+sums[0]+sums[1]-bal)<1e-7);
 return sums.map(x=>100+x);
}
module.exports={ledger,scale};
if(require.main===module){
 const trades=[{m:0,net:-.25,d:1,u:1,e:10,close:12},{m:1,net:-.125,d:-1,u:2,e:10}];
 assert.deepEqual(ledger(trades,101.625),[101.75,99.875]);
 trades[1].close=11;
 assert.deepEqual(ledger(trades,99.625),[101.75,97.875]);
 assert.throws(()=>ledger(trades,100));
 const s={},f=scale({sz:({bal})=>tier(bal)*.5},s).sz;
 assert.equal(f({bal:95,own:102}),.125);
 assert.equal(f({bal:101,own:97}),.2);
 assert.equal(f({bal:98,own:101}),.5);
 assert.equal(s.changed,2);
 console.log('Resultaat per markt, kosten, korte positie, open positie en rekeningrem OK');
}
