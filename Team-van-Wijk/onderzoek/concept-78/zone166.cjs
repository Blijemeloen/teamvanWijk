// Concept 166. First intraday rejection of a prior day's extreme, server time.
const {CM}=require('./motor.cjs'), root='../../../Cas van Wijk/onderzoek/o2/'
const cfg=require(root+'mkt.cjs').MK.XAU,B=require(root+'mt5.cjs').load('M5')
const assert=require('node:assert/strict'), D=86400000, M=300000, days=new Map()
let prev=-1
for(const b of B){
 assert(b.t>prev && b.t%M===0 && b.h>=Math.max(b.o,b.c)&&b.l<=Math.min(b.o,b.c)&&b.sp>=0)
 prev=b.t
 const d=Math.floor(b.t/D)
 if(!days.has(d))days.set(d,[])
 days.get(d).push(b)
}
const full=a=>a.length===276&&a.every((b,i)=>b.t%D===(12+i)*M)
const hi=a=>Math.max(...a.map(b=>b.h)),lo=a=>Math.min(...a.map(b=>b.l))
const setups=[]
let pairs=0
for(const [d,a] of days){
 const p=days.get(d-(new Date(d*D).getUTCDay()===1?3:1))
 if(!p||!full(p)||!full(a))continue
 pairs++
 const H=hi(p),L=lo(p)
 // First touch only, 04:00 to before 16:00. No later retry.
 const i=a.findIndex(b=>b.h>H||b.l<L)
 if(i<36||i>=180)continue
 const b=a[i]
 if((b.h>H&&b.l<L)||b.c>=H||b.c<=L)continue
 setups.push({a,i,dir:b.l<L?1:-1,y:new Date(b.t).getUTCFullYear()})
}
console.log('M5',B.length,'days',days.size,'full',[...days.values()].filter(full).length,'pairs',pairs,'setups',setups.length)
function trade({a,i,dir:d},tf,retest,C,be=false){
 const long=d>0,sp=b=>cfg.sp(b)*C.k
 let k=i+1,level=null
 if(tf){
  const n=tf/5, start=i-i%n
  const prior=a.slice(start-2*n,start)
  level=long?hi(prior):lo(prior)
  // Require a close after the sweep, within four hours.
  k=start+n
  while(k<=i+1||d*(a[k-1].c-level)<=0){
   k+=n
   if(k>i+1+48)return 'geenBreuk'
  }
 }
 const extremes=a.slice(i,k)
 const stop=long?lo(extremes)-sp(a[k-1]):hi(extremes)+sp(a[k-1])
 if(retest){
  const expiry=k+24
  while(k<expiry){
   const b=a[k],s=sp(b)
   if(long?b.o+s<=stop:b.o>=stop)return 'ongeldig'
   if(long?b.l+s<level:b.h>level)break
   k++
  }
  if(k===expiry)return 'geenRetest'
 }
 const open=a[k].o+(long?sp(a[k]):0)
 const entry=retest?level:open*(1+d*C.slip)
 if(d*(entry-stop)<=0)return 'ongeldig'
 const fee=entry*cfg.com*C.k
 const risk=d*(entry-stop)+stop*C.slip+fee
 const target=entry+2*(entry-stop)
 // R normalised by planned cost-inclusive risk. No position sizing or compounding.
 const net=x=>(d*(x-entry)-fee)/risk
 assert(k<264)
 let active=stop
 for(let j=k;j<=264;j++){
  const b=a[j],s=sp(b),o=b.o+(long?0:s)
  if(j===264)return net(o*(1-d*C.slip)) // 23:00
  if(long?b.l<=active:b.h+s>=active)return net((long?Math.min(o,active):Math.max(o,active))*(1-d*C.slip))
  if(j>k&&(long?b.h>target:b.l+s<target))return net(target)
  // Only after a completed M5 bar, never on a limit fill bar.
  if(be&&j>k&&d*((long?b.c:b.c+s)-entry)>=Math.abs(entry-stop))active=entry
 }
}
function stats(v){
 const r=v.filter(Number.isFinite),sum=r.reduce((x,y)=>x+y,0)
 return [r.length,r.filter(x=>x>0).length,+sum.toFixed(2),r.length?+(sum/r.length).toFixed(3):null]
}
module.exports={setups,trade,stats}
if(require.main===module){
console.log('cost tf entry | total [trades,positive,netR,meanR] | 2023..26 | unfilled')
for(const cost of ['high','x3'])for(const tf of [0,15,30,60])for(const limit of tf?[false,true]:[false]){
 const v=setups.map(s=>trade(s,tf,limit,CM[cost]))
 const miss={}
 for(const x of v)if(typeof x==='string')miss[x]=(miss[x]||0)+1
 assert.equal(stats(v)[0]+Object.values(miss).reduce((a,b)=>a+b,0),v.length)
 console.log(cost,tf,limit?'limit':'market',JSON.stringify(stats(v)),...[2023,2024,2025,2026].map(y=>JSON.stringify(stats(v.filter((_,i)=>setups[i].y===y)))),JSON.stringify(miss))
}
}
