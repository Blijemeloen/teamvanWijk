const assert=require('node:assert/strict');
const {failed}=require('./p84.cjs');
// Bij nieuwe T-series kracht bepalen op het moment van de orderaanvraag.
// Aanvullende posities erven de oorspronkelijke sterkte.
function strength(s,mode){
 assert(['sterk','half'].includes(mode));
 const base=failed(s,'meting');
 return {...base,orders(B,i,c,acct){
  return base.orders(B,i,c,acct).flatMap(o=>{
   if(o.group.strong)return [o];
   return mode==='sterk'?[]:[{...o,risk:o.risk/2}];
  });
 }};
}
module.exports={strength};
if(require.main===module){
 const S={tag:'T',orders:()=>[{px:105,risk:.7}]};
 const run=(mode,close,pos=[])=>strength(S,mode).orders([{c:100},...Array(5),{c:close,t:36000000}],6,{a:Array(7).fill(2)},{pos});
 assert.equal(run('sterk',102).length,1);
 assert.equal(run('sterk',101).length,0);
 assert.equal(run('half',101)[0].risk,.35);
 const group={strong:false,start:0,level:105};
 const B=Array.from({length:7},(_,i)=>({c:100+i,t:i*3600000}));
 const x=strength(S,'half').orders(B,6,{a:Array(7).fill(2)},{pos:[{tag:'T',group}]});
 assert.equal(x[0].risk,.35);
 assert.equal(x[0].group,group);
 console.log('Grens, risicofactor en overerving OK');
}
