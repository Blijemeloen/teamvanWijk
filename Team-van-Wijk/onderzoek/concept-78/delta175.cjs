// Concept 175. Binance flow and MT5 execution. No live execution.
const assert=require('node:assert/strict'),root='../../../Cas van Wijk/onderzoek/o2/'
const fs=require('node:fs'),{CM}=require('./motor.cjs'),{MK}=require(root+'mkt.cjs')
const H=3600000
function loadFlow(sym){
 const out=new Map()
 for(const row of fs.readFileSync(root+'../data/bin/'+sym+'USDT_1h.csv','utf8').trim().split(/\r?\n/)){
  const a=row.split(',').map(Number),scale=a[0]>1e14?1000:1,t=a[0]/scale
  assert(a.length===12&&t%H===0&&!out.has(t))
  if((a[6]+1)/scale!==t+H)continue
  assert(a[5]>=a[9]&&a[9]>=0&&a[7]>=a[10]&&a[10]>=0)
  if(a[5]>0)out.set(t,{v:a[5],delta:2*a[9]/a[5]-1})
 }
 return out
}
const btc=loadFlow('BTC'),eth=loadFlow('ETH')
for(const market of ['BTC','ETH','XAU']){
const gold=market==='XAU',cfg=MK[gold?'XAU':market+'5']
const B=gold?require(root+'mt5.cjs').load('M5'):require(root+'mt5c.cjs').load(market+'USD','M30')
const M=gold?300000:1800000,N=H/M,D=24*H,iso=t=>new Date(t).toISOString().slice(0,10)
const month=t=>iso(t).slice(0,7),day=t=>t-t%D,first=Date.UTC(2023,0,1),last=Math.min(day(B.at(-1).t),day([...btc.keys()].at(-1)),day([...eth.keys()].at(-1)))
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,sq=x=>x*x,round=x=>+x.toFixed(5)
const clock=z=>new Intl.DateTimeFormat('en-GB',{timeZone:z,hour:'2-digit',hourCycle:'h23'})
const ny=clock('America/New_York'),eu=clock('Europe/Helsinki')
const map=new Map(),used=new Set()
B.forEach((b,i)=>{
 assert((!i||b.t>B[i-1].t)&&b.l>0&&b.l<=Math.min(b.o,b.c)&&b.h>=Math.max(b.o,b.c)&&b.sp>=0)
 map.set(b.t,i)
})
let coverage=0,windows=0,shortHistory=0
const history=Array.from({length:6},()=>[]),pairs=[],signals=[]
let sx=0,sy=0,sxx=0,sxy=0,missing=0,noEntry=0,ready
for(let t=first;t<=last;t+=D){
 if(new Date(t).getUTCDay()%6===0)continue
 const u=t+(9+Number(eu.format(t+12*H))-Number(ny.format(t+12*H)))*H
 const n=pairs.length,bank=pairs.slice(-600)
 let width
 if(n>=600){
  const b=Math.max(0,Math.min((n*sxy-sx*sy)/(n*sxx-sx*sx),(sy-n*1e-8)/sx)),a=(sy-b*sx)/n
  width=m=>Math.sqrt(a+b*m*m)
  assert(bank.at(-1).t<t)
  ready??=t
 }
 let prev=null
 const batch=[]
 for(let j=0;j<6;j++){
  const start=u+j*H,i=map.get(start),hist=history[j]
  const sigma=hist.length>=60?Math.sqrt(mean(hist.slice(-60).map(sq))):0
  // Hour before entry confirms rejection during the preceding hour.
  if(width&&prev&&sigma){
   if(i==null)noEntry++
   else if(B[i-6*N]?.t!==start-6*H)shortHistory++
   else {
    const x=B.slice(i-2*N,i-N),y=B.slice(i-N,i),prior=B.slice(i-6*N,i-2*N)
    const hi=a=>Math.max(...a.map(z=>z.h)),lo=a=>Math.min(...a.map(z=>z.l))
    const d=Number(lo(x)<lo(prior))-Number(hi(x)>hi(prior))
    const c=x.at(-1).c,b=y.at(-1).c
    if(d&&c>lo(prior)&&c<hi(prior)&&d*(b-y[0].o)>0&&d*(b-c)>0){
     windows++
     const utc=start-(Number(eu.format(t+12*H))-12)*H
     const sources=gold?[btc,eth]:[market==='BTC'?btc:eth]
     const rows=sources.map(f=>Array.from({length:14},(_,k)=>f.get(utc-(14-k)*H)))
     if(rows.every(a=>a.every(Boolean))){
      coverage++
      const delta=k=>mean(rows.map(a=>a[k].delta))
      const active=mean(rows.map(a=>a[12].v/mean(a.slice(0,12).map(r=>r.v))))>=1
      const flip=d*delta(12)<0&&d*delta(13)>0
      signals.push({t,start,i,d,flip,active,strict:flip&&active&&Math.abs(delta(12))>=.25,
       agree:d*delta(13)>0,sigma,w:width(prev.z),edge:d>0?lo(x.concat(y)):hi(x.concat(y))})
     }
    }
   }
  }
  if(i==null||B[i+N-1]?.t!==start+(N-1)*M){missing++;prev=null;continue}
  const bars=B.slice(i,i+N)
  bars.forEach(b=>used.add(b.t))
  const r=Math.log(bars[N-1].c/bars[0].o)
  hist.push(r)
  if(!sigma){prev=null;continue}
  if(prev)batch.push({t,m:prev.z,y:r/sigma,sigma,bars})
  prev={z:r/sigma,b:bars[N-1]}
 }
 for(const p of batch){
  const x=sq(p.m),y=sq(p.y)
  sx+=x;sy+=y;sxx+=x*x;sxy+=x*y;pairs.push(p)
 }
}
console.log(JSON.stringify({market,bars:B.length,used:used.size,missing,noEntry,pairs:pairs.length,ready:iso(ready),windows,shortHistory,coverage,btc:btc.size,eth:eth.size,first:iso(B[0].t),last:iso(last),lastFlow:iso([...btc.keys()].at(-1))}))
function trade(s,C,mode,ratio,delay){
 if(mode!=='base'&&!s[mode])return null
 const d=s.d,L=d>0,sp=b=>cfg.sp(b)*C.k,i=s.i+delay,b=B[i]
 if(b.t!==s.start+delay*M)return null
 const e=(b.o+(L?sp(b):0))*(1+d*C.slip)
 const width=B[s.i-1].c*s.sigma*(mode==='normal'?1:s.w)
 const dist=Math.max(.5*width,d*(e-s.edge)+sp(B[s.i-1]))
 const sl=e-d*dist,tp=e+d*ratio*dist
 const fee=e*cfg.com*C.k,units=.90/(dist+sl*C.slip+fee)
 const net=x=>units*(d*(x-e)-fee),close=x=>net(x*(1-d*C.slip))
 assert(Math.abs(close(sl)+.9)<1e-8)
 let worst=0,gap=false
 for(let k=i;k<B.length;k++){
  const x=B[k],ask=L?0:sp(x),open=x.o+ask
  if(k>i&&x.t!==B[k-1].t+M)gap=true

  const result=(pnl,why,both=false)=>{
   // Diagnostic only. Never used in the decision, sizing or account path.
   const full=B[s.i+N-1]?.t===s.start+(N-1)*M
   const touch=full&&B.slice(i,s.i+N).some(y=>d*((L?y.h:y.l+sp(y))-tp)>=0)
   return {t:s.t,start:s.start,exit:x.t,pnl,worst:Math.min(worst,pnl),why,both,gap,full,touch}
  }
  if(gap||day(x.t)!==s.t)return {...result(close(sl),'unknown'),gap:true,exit:s.start+H}
  if(x.t>=s.start+H)return result(close(open),'time')
  const bad=(L?x.l:x.h)+ask,good=(L?x.h:x.l)+ask
  const stop=d*(bad-sl)<=0,take=d*(good-tp)>=0
  if(stop)return result(close(L?Math.min(open,sl):Math.max(open,sl)),'sl',take)
  worst=Math.min(worst,net(bad))
  if(take)return result(net(tp),'tp')
 }
 throw Error('missing close')
}

function evaluate(mode,cost='high',ratio=2,delay=0,omit=false){
 const trades=new Map(),list=[]
 for(const s of signals){
  const r=trade(s,CM[cost],mode,ratio,delay)
  if(!r||omit&&r.gap)continue
  if(!trades.has(s.t))trades.set(s.t,[])
  const a=trades.get(s.t)
  if(a.length>=3||a.at(-1)?.exit>=s.start||a.reduce((z,x)=>z+x.pnl,0)<=-1.8)continue
  a.push(r);list.push(r)
 }
 function run(start,end,target=Infinity,pay=false){
  let bal=100,paid=0,count=0
  for(let t=start;t<end;t+=D){
   if(pay&&month(t)!==month(t-D)&&bal>100){paid+=bal-100;bal=100}
   const dayTrades=trades.get(t)
   if(!dayTrades)continue
   const ref=bal
   count++
   for(const r of dayTrades){
    if(bal+r.worst<=90||bal+r.worst<=ref-5)return {t,status:bal+r.worst<=90?'max':'daily',paid}
    bal+=r.pnl
    if(count>=4&&bal>=100+target)return {t,status:'pass',paid}
   }
  }
  return {status:'time',paid}
 }
 const monthly={}
 for(let t=first;t<=last;t+=D)monthly[month(t)]=0
 for(const x of list)monthly[month(x.t)]+=x.pnl
 const years=[2023,2024,2025,2026],annual=years.map(y=>round(Object.entries(monthly).reduce((s,[k,v])=>s+(k.startsWith(y)?v:0),0)))
 const months=Object.values(monthly),active=months.slice(9)
 function challenge(shift,late=false){
  const R={},fund={full:0,short:0,out:0,outPaid:0},stats={pass:0,max:0,daily:0,time1:0,time2:0,warm:0}
  for(const y of years){
   const a=Math.max(late?ready:0,Date.UTC(y,0,1)),b=Math.min(Date.UTC(y,11,31),last-90*D)
   const z=R[y]={pass:0,max:0,daily:0,time1:0,time2:0,warm:0}
   for(let q=0;q<61;q++){
    const start=a+Math.round((b-a)/D*(q+shift)/(60+2*shift))*D,end=start+90*D
    if(start<ready)z.warm++
    const f=run(start,end,10),g=f.status==='pass'?run(f.t+D,end,5):null,r=g||f
    z[r.status==='time'?(g?'time2':'time1'):r.status]++
    if(r.status!=='pass')continue
    if(r.t+365*D>last){fund.short++;continue}
    fund.full++
    for(const pay of [false,true])if(run(r.t+D,r.t+366*D,Infinity,pay).status!=='time')fund[pay?'outPaid':'out']++
   }
   for(const k in stats)stats[k]+=z[k]
  }
  assert.equal(Object.values(stats).reduce((a,b)=>a+b)-stats.warm,244)
  return {R,stats,fund}
 }
 const independent=[false,true].map(pay=>{
  let out=0,n=0
  for(let t=ready;t+364*D<=last;t+=28*D){
   n++
   if(run(t,t+365*D,Infinity,pay).status!=='time')out++
  }
  return {pay,n,out}
 })
 const summary=a=>({n:a.length,avg:round(mean(a)),negative:a.filter(x=>x<0).length,five:a.filter(x=>x>=5).length})
 const freq=k=>list.filter(x=>x.why===k).length
 const c=challenge(0)
 return {market,mode,omit,cost,ratio,delay,n:list.length,complete:list.filter(x=>x.full).length,touched:list.filter(x=>x.touch).length,tpFull:list.filter(x=>x.full&&x.why==="tp").length,tp:freq('tp'),sl:freq('sl'),time:freq('time'),both:list.filter(x=>x.both).length,
  gaps:list.filter(x=>x.gap).length,
  annual,...c,late:challenge(0,true).stats,shift:challenge(.5).stats,independent,months:summary(months),active:summary(active),
  monthly:Object.fromEntries(Object.entries(monthly).map(([m,v])=>[m,round(v)]))}
}
for(const mode of ['base','agree','flip','strict']){
 for(const cost of ['high','x3'])console.log(JSON.stringify(evaluate(mode,cost)))
 if(mode==='flip'||mode==='base')console.log(JSON.stringify(evaluate(mode,'high',2,1)))
}
}
