// Concept. Half risk after 72h since last fill on the same market.
'use strict'
const D=86400000,assert=require('node:assert/strict')
function reduce({orders,o,t},stats){
 for(const [m,list] of orders.entries()){
  if(!list.length)continue
  const last=o.book.findLast(p=>p.m===m)
  if(!last||t-last.t<3*D)continue
  for(const d of list)if(!d._done&&!d.plan&&!d.reduced190){
   d.risk=(d.risk??1)*.5
   d.reduced190=true
   stats.reduced[m]++
  }
 }
}
module.exports=reduce
if(require.main===module){
 const ctx={orders:[[{risk:.6},{plan:{}}],[{}]],o:{book:[{m:0,t:0}]},t:3*D-1}
 const s={reduced:[0,0]}
 reduce(ctx,s);assert.equal(ctx.orders[0][0].risk,.6)
 ctx.t++;reduce(ctx,s);reduce(ctx,s)
 assert.equal(ctx.orders[0][0].risk,.3)
 assert.deepEqual(s.reduced,[1,0])
 ctx.o.book.push({m:0,t:3*D});ctx.orders[0]=[{}]
 reduce(ctx,s);assert.deepEqual(s.reduced,[1,0])
}
