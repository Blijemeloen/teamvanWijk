// Concept 188. Apply only to new gold trend plans, after normal budget allocation.
'use strict'
const assert=require('node:assert/strict')
function exposure(pos,mi,slip){
 let loss=0,count=0
 for(const p of pos)if(p.m===mi&&p.tag==='T'){
  assert(p.e>0&&p.sl>0&&p.u>0&&p.d===1)
  loss+=p.u*(p.e-p.sl*(1-slip))
  count++
 }
 return {loss,count}
}
function evaluate(ctx,stats){
 const {orders,markets,pos,C,t}=ctx
 assert.equal(markets[0].name,'XAU')
 for(const d of orders[0]){
  if(d._done||d.tag!=='T'||!d.plan||d.plan.t!==t)continue
  const {loss,count}=exposure(pos,0,C.slip)
  assert(d.plan.risk>0)
  stats.plans++
  if(!count)continue
  stats.adds++
  if(loss>d.plan.risk){
   d._done=true
   stats.rejected++
   stats.dates.add(t)
  }
 }
}
module.exports={evaluate,exposure}
if(require.main===module){
 const a={m:0,tag:'T',u:1,d:1,e:100,sl:99}
 const check=(pos,expected,slip=0)=>{
  const plan={risk:1,t:20},d={plan,tag:'T'},other={plan,tag:'A'},prior={plan:{risk:.1,t:10},tag:'T'}
  const stats={plans:0,adds:0,rejected:0,dates:new Set()}
  evaluate({orders:[[d,other,prior]],markets:[{name:'XAU'}],pos,C:{slip},t:20},stats)
  assert.equal(!!d._done,expected);assert(!other._done&&!prior._done)
 }
 check([],false);check([a],false);check([a],true,.00006)
 check([a,a],true);check([a,a,{...a,sl:102}],false)
 check([a,{...a,tag:'A'},{...a,m:1}],false)
 console.log('6 grenscontroles geslaagd')
}
