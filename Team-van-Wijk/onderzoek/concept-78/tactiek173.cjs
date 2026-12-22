// Concept 173. XAU only. No live execution.
const assert=require('node:assert/strict'),root='../../../Cas van Wijk/onderzoek/o2/'
const B=require(root+'mt5.cjs').load('M5'),cfg=require(root+'mkt.cjs').MK.XAU,{CM}=require('./motor.cjs')
const M=300000,H=12*M,D=24*H,iso=t=>new Date(t).toISOString().slice(0,10)
const month=t=>iso(t).slice(0,7),day=t=>t-t%D,first=Date.UTC(2023,0,1),last=day(B.at(-1).t)
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,sq=x=>x*x,round=x=>+x.toFixed(5)
const clock=z=>new Intl.DateTimeFormat('en-GB',{timeZone:z,hour:'2-digit',hourCycle:'h23'})
const ny=clock('America/New_York'),eu=clock('Europe/Helsinki')
const map=new Map(),used=new Set()
B.forEach((b,i)=>{
 assert((!i||b.t>B[i-1].t)&&b.l>0&&b.l<=Math.min(b.o,b.c)&&b.h>=Math.max(b.o,b.c)&&b.sp>=0)
 map.set(b.t,i)
})
const history=Array.from({length:6},()=>[]),pairs=[],signals=[]
let sx=0,sy=0,sxx=0,sxy=0,missing=0,noEntry=0,ready
for(let t=first;t<=last;t+=D){
 if(new Date(t).getUTCDay()%6===0)continue
 const u=t+(9.5+Number(eu.format(t+12*H))-Number(ny.format(t+12*H)))*H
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
  // Signal before inspecting any subsequent bar.
  if(width&&prev&&sigma&&Math.abs(prev.z)>=1){
   if(i==null)noEntry++
   else signals.push({t,start,i,prev,m:prev.z,sigma,w:width(prev.z),width,bank})
  }
  if(i==null||B[i+11]?.t!==start+11*M){missing++;prev=null;continue}
  const bars=B.slice(i,i+12)
  bars.forEach(b=>used.add(b.t))
  const r=Math.log(bars[11].c/bars[0].o)
  hist.push(r)
  if(!sigma){prev=null;continue}
  if(prev)batch.push({t,m:prev.z,y:r/sigma,sigma,bars})
  prev={z:r/sigma,b:bars[11]}
 }
 for(const p of batch){
  const x=sq(p.m),y=sq(p.y)
  sx+=x;sy+=y;sxx+=x*x;sxy+=x*y;pairs.push(p)
 }
}
assert.equal(pairs.length,4759)
console.log(JSON.stringify({bars:B.length,used:used.size,missing,noEntry,pairs:pairs.length,ready:iso(ready),signals:signals.length}))
// Price path in signed distance from executable entry. Historical replays
// rescale bid moves to current volatility and apply prior known spread.
function trade(s,C,mode,ratio,delay){
 const d=(mode==='trend'?1:-1)*Math.sign(s.m),L=d>0,sp=b=>cfg.sp(b)*C.k
 const i=s.i+delay,b=B[i],p=s.prev.b.c
 if(b.t!==s.start+delay*M)return null
 const dist=.75*p*(mode==='fixed'?Math.abs(Math.log(p/B[s.i-12].o)):s.sigma*(mode==='normal'?1:s.w))
 const goal=dist*ratio
 let forecast=null
 if(mode==='filter'){
  const fee=p*cfg.com*C.k,friction=sp(s.prev.b)+p*C.slip
  let sum=0,hits=0,n=0
  for(const q of s.bank){
   if(Math.abs(q.m)<1)continue
   n++
   const sign=-Math.sign(q.m),scale=p*s.sigma*s.w/(q.sigma*s.width(q.m)),base=q.bars[0].o
   const move=x=>sign*scale*Math.log(x/base)-friction
   for(const [k,x] of q.bars.entries()){
    if(move(sign>0?x.l:x.h)<=-dist){sum-=dist+p*C.slip+fee;break}
    if(move(sign>0?x.h:x.l)>=goal){sum+=goal-fee;hits++;break}
    if(k===11)sum+=move(x.c)-p*C.slip-fee
   }
  }
  if(n<60||sum<=0)return null
  forecast=hits/n
 }
 const e=(b.o+(L?sp(b):0))*(1+d*C.slip),sl=e-d*dist,tp=e+d*goal
 const fee=e*cfg.com*C.k,units=.90/(dist+sl*C.slip+fee)
 const net=x=>units*(d*(x-e)-fee),close=x=>net(x*(1-d*C.slip))
 assert(Math.abs(close(sl)+.9)<1e-8)
 let worst=0,gap=false
 for(let k=i;k<B.length;k++){
  const x=B[k],ask=L?0:sp(x),open=x.o+ask
  if(k>i&&x.t!==B[k-1].t+M)gap=true

  const result=(pnl,why,both=false)=>{
   // Diagnostic only. Never used in the decision, sizing or account path.
   const full=B[s.i+11]?.t===s.start+11*M
   const touch=full&&B.slice(i,s.i+12).some(y=>d*((L?y.h:y.l+sp(y))-tp)>=0)
   return {t:s.t,start:s.start,exit:x.t,pnl,worst:Math.min(worst,pnl),why,both,gap,forecast,full,touch}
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
  if(a.length>=3||a.at(-1)?.exit>s.start||a.reduce((z,x)=>z+x.pnl,0)<=-1.8)continue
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
 const months=Object.values(monthly).slice(0,-1),active=months.slice(9)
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
 return {mode,omit,cost,ratio,delay,n:list.length,complete:list.filter(x=>x.full).length,touched:list.filter(x=>x.touch).length,tpFull:list.filter(x=>x.full&&x.why==="tp").length,tp:freq('tp'),sl:freq('sl'),time:freq('time'),both:list.filter(x=>x.both).length,
  gaps:list.filter(x=>x.gap).length,pred:mode==='filter'?round(mean(list.map(x=>x.forecast))):null,
  annual,...c,late:challenge(0,true).stats,shift:challenge(.5).stats,independent,months:summary(months),active:summary(active),
  monthly:Object.fromEntries(Object.entries(monthly).map(([m,v])=>[m,round(v)]))}
}
for(const mode of ['fixed','normal','model','filter','trend']){
 console.log(JSON.stringify(evaluate(mode,'high',2,0,true)))
 for(const cost of ['high','x3'])console.log(JSON.stringify(evaluate(mode,cost)))
 if(['filter','model'].includes(mode))for(const [r,d] of [[1.5,0],[2.5,0],[2,1]])console.log(JSON.stringify(evaluate(mode,'high',r,d)))
}
