// Concept. Preserve original sizing only if halving crosses the planner minimum.
const reduce=require('./herstart190.cjs')
function cross(full,half){return full>.02 && half<=.02}
module.exports=function(ctx,stats,restore){
 const {orders,markets,o,t,target,bal}=ctx
 const fresh=[]
 for(const [m,list] of orders.entries())for(const d of list)
  if(!d._done&&!d.plan&&!d.reduced190)fresh.push([m,d,d.risk])
 reduce(ctx,stats)
 for(const [m,d,old] of fresh){
  if(!d.reduced190)continue
  const want=r=>Math.min(.9,(r??1)*markets[m].w*(target===5?o.r2:o.r)*o.sz({bal,t}))*bal/100
  if(!cross(want(old),want(d.risk)))continue
  stats.cross[m]++
  o.cross191.add(Math.floor(t/86400000))
  if(restore)d.risk=old
 }
}
if(require.main===module){
 const assert=require('node:assert/strict')
 assert(cross(.04,.02));assert(!cross(.02,.01));assert(!cross(.041,.0205))
 for(const restore of [false,true]){
  const d={risk:.4},ctx={orders:[[d]],markets:[{w:1}],o:{book:[{t:0,m:0}],cross191:new Set(),r:1,sz:()=>.1},t:4*86400000,target:10,bal:93}
  module.exports(ctx,{cross:[0],reduced:[0]},restore)
  assert.equal(d.risk,restore?.4:.2)
  assert.equal(ctx.o.cross191.size,1)
 }
}
