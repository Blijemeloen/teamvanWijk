// Concept 189. Only trades opened on the current server day count.
'use strict'
const assert=require('node:assert/strict'),D=86400000,Q=900000
function pressure(book,start,mark){
 const result=[0,0]
 for(let i=book.length-1;i>=0;i--){
  const p=book[i]
  if(p.t<start)break
  const px=p.close??mark(p)
  assert(Number.isFinite(px)&&Number.isFinite(p.net))
  result[p.m]+=p.net+p.u*p.d*(px-p.e)
 }
 return result[0]<0&&result[1]<0&&result[0]+result[1]<=-1
}
function stop(ctx,stats){
 const {o,t,markets,lastC,orders}=ctx
 const start=Math.floor(t/D)*D
 if(t+Q>=start+D)return // next order window is on a new day
 if(o.pause189!==start){
  if(!pressure(o.book,start,p=>lastC[p.m]+(p.d<0?markets[p.m]._s:0)))return
  o.pause189=start
  stats.triggers++
  stats.days.add(start)
 }
 for(const list of orders)for(const d of list){
  if(d._done||!d.plan)continue
  d._done=true
  stats.cancelled++
  stats.times.add(t)
 }
}
module.exports=stop
if(require.main===module){
 const a={t:D,m:0,e:10,u:1,d:1,net:-.05,close:9.55}
 const b={...a,m:1}
 const mark=()=>10
 assert(pressure([{...a,close:9.5},b],D,mark))
 assert(!pressure([{...a,close:8}],D,mark))
 assert(!pressure([{...a,t:0},{...b,close:7}],D,mark))
 assert(!pressure([{...a,close:8},{...b,close:11}],D,mark))
 assert(pressure([a,{...b,d:-1,close:undefined}],D,()=>10.6))
 const st={triggers:0,days:new Set(),cancelled:0,times:new Set()}
 const ctx={o:{book:[{...a,close:9},b]},t:D,orders:[[{plan:{}}]]}
 stop(ctx,st);assert(ctx.orders[0][0]._done)
 ctx.o.book=[];ctx.orders=[[{plan:{}}]];ctx.t+=4*Q
 stop(ctx,st);assert(ctx.orders[0][0]._done)
 ctx.orders=[[{plan:{}}]];ctx.t=2*D-Q;stop(ctx,st);assert(!ctx.orders[0][0]._done)
 ctx.t=2*D;stop(ctx,st);assert(!ctx.orders[0][0]._done)
 assert.equal(st.triggers,1)
 console.log('Daggrens en verliesvoorwaarden OK')
}
