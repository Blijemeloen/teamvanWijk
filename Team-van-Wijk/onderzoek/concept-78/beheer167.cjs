const {trade,setups,stats}=require('./zone166.cjs'),{CM}=require('./motor.cjs')
const assert=require('node:assert/strict')
console.log('cost timeframe method | before | after | annual R 2023..26 | better worse unchanged')
for(const cost of ['high','x3'])for(const tf of [15,30,60])for(const lim of [false,true]){
 const pairs=[]
 for(const s of setups){
  const a=trade(s,tf,lim,CM[cost]),b=trade(s,tf,lim,CM[cost],true)
  if(!Number.isFinite(a)){assert.equal(a,b);continue}
  assert(Number.isFinite(b))
  pairs.push({y:s.y,a,b})
 }
 const before=stats(pairs.map(p=>p.a)),after=stats(pairs.map(p=>p.b))
 console.log(cost,tf,lim?'limit':'market',JSON.stringify(before),JSON.stringify(after),
 [2023,2024,2025,2026].map(y=>stats(pairs.filter(p=>p.y===y).map(p=>p.b))[2]).join('/'),
 ...[1,-1,0].map(d=>pairs.filter(p=>Math.sign(p.b-p.a)===d).length))
}
