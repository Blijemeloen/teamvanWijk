// Concept 168. Offline XAU M5. Run from concept-78.
const fs=require('fs'),assert=require('node:assert/strict'),root='../../../Cas van Wijk/'
const {CM}=require('./motor.cjs'),cfg=require(root+'onderzoek/o2/mkt.cjs').MK.XAU
const B=require(root+'onderzoek/o2/mt5.cjs').load('M5'),M=300000,H=12*M,D=24*H
const iso=t=>new Date(t).toISOString().slice(0,10), month=t=>iso(t).slice(0,7)
const days=new Map(), years=[2023,2024,2025,2026]
let ema=B[0].c,atr=0,prev=B[0].o
for(const [i,b] of B.entries()){
 assert(b.t%M===0&&(!i||b.t>B[i-1].t)&&b.l<=Math.min(b.o,b.c)&&b.h>=Math.max(b.o,b.c)&&b.sp>=0)
 const t=b.t-b.t%D
 if(!days.has(t))days.set(t,[])
 days.get(t).push(i)
 ema+=2/13*(b.c-ema)
 atr+=(Math.max(b.h,prev)-Math.min(b.l,prev)-atr)/Math.min(i+1,14)
 b.ema=ema;b.atr=atr;prev=b.c
}
const first=Date.UTC(2023,0,1),last=[...days.keys()].at(-1)
const clock=zone=>new Intl.DateTimeFormat('en-GB',{timeZone:zone,hour:'2-digit',hourCycle:'h23'})
const ny=clock('America/New_York'),srv=clock('Europe/Helsinki')
function opening(t){
 const noon=t+12*H
 return t+(9.5+Number(srv.format(noon))-Number(ny.format(noon)))*H
}
assert.equal(opening(Date.UTC(2024,2,18))%D,15.5*H)
assert.equal(opening(Date.UTC(2024,3,2))%D,16.5*H)
function fx(sym){
 const out=new Map()
 for(const line of fs.readFileSync(root+'marktdata-extern/'+sym+'-dukascopy_M5_servertijd.csv','utf8').trim().split(/\r?\n/).slice(1)){
  const [day,time,,,,close]=line.split('\t')
  if(!['14:30','15:30','16:30'].includes(time.slice(0,5)))continue
  const t=Date.parse(day.replaceAll('.','-')+'T'+time+'Z')
  assert(+close>0&&!out.has(t)&&Number.isFinite(t));out.set(t,+close)
 }
 return out
}
const eu=fx('EURUSD'),jp=fx('USDJPY')
const hi=a=>Math.max(...a.map(b=>b.h)),lo=a=>Math.min(...a.map(b=>b.l))
const full=a=>a?.length===276&&a.every((i,j)=>B[i].t%D===(12+j)*M)
const count={bars:B.length,days:days.size,full:[...days.values()].filter(full).length,missing:0,fxMissing:0,missingWeekdays:0}
for(let t=first;t<=last;t+=D)if(new Date(t).getUTCDay()%6&&!days.has(t))count.missingWeekdays++
function signals(offset){
 const S=new Map()
 for(const [t,idx] of days){
  const u=opening(t)+offset*M,i=idx.find(i=>B[i].t===u)
  if(!i||i<48||B[i+1]?.t!==u+M||B[i-47].t!==u-47*M){if(!offset)count.missing++;continue}
  const b=B[i],d=Math.sign(b.c-b.ema)
  if(!d)continue
  const trend=[H,4*H].every(step=>{
   const end=Math.floor((u+M)/step)*step
   const x=idx.find(k=>B[k].t===end-step)
   return x!=null&&B[x+step/M-1]?.t===end-M&&d*(B[x+step/M-1].c-B[x].o)>0
  })
  const p=days.get(t-(new Date(t).getUTCDay()===1?3:1)*D),a=B.slice(i-11,i+1)
  let sweep=false
  if(full(p)){
   const y=p.map(k=>B[k]),L=lo(y),U=hi(y)
   sweep=b.c>L&&b.c<U&&(d>0?lo(a)<L&&hi(a)<U:hi(a)>U&&lo(a)>L)
  }
  const dollar=(eu.get(u)/eu.get(u-H)-jp.get(u)/jp.get(u-H))
  if(!offset&&!Number.isFinite(dollar))count.fxMissing++
  const prior=B.slice(i-12,i)
  const filter=d*dollar>0&&b.atr>B[i-12].atr&&
    (d>0?b.c>hi(prior):b.c<lo(prior))
  S.set(t,{i:i+1,d,A:true,B:trend,C:sweep,D:filter})
 }
 return S
}
// Precompute per-entry daily P&L in percentage points on a 100 account.
function path({i,d},cost,k){
 const C=CM[cost],L=d>0,sp=b=>cfg.sp(b)*C.k
 const e=(B[i].o+(L?sp(B[i]):0))*(1+d*C.slip)
 let stop=e-d*k*B[i-1].atr
 const fee=e*cfg.com*C.k,units=.90/(Math.abs(stop-e)+stop*C.slip+fee)
 const net=x=>units*(d*(x-e)-fee)
 assert(Math.abs(net(stop*(1-d*C.slip))+.90)<1e-8)
 let t0=-1,r,swap=0
 const rows=[]
 for(let j=i;j<B.length;j++){
  const b=B[j],t=b.t-b.t%D,s=L?0:sp(b)
  if(t!==t0){
   if(r)swap+=units*B[j-1].c*(L?cfg.swL:cfg.swS)*((t-t0)/D+(new Date(t).getUTCDay()===4?2:0))
   t0=t;r={t,swap,worst:Infinity};rows.push(r)
  }
  const bad=L?b.l:b.h+s,hit=d*(bad-stop)<=0
  const fill=(L?Math.min(stop,b.o):Math.max(stop,b.o+s))*(1-d*C.slip)
  r.worst=Math.min(r.worst,net(hit?fill:bad)-swap)
  r.mark=net(hit?fill:b.c+s)-swap
  if(hit){r.done=true;r.exit=b.t;break}
  // Ratchet after close only. No credit for the new stop inside this bar.
  stop=d*Math.max(d*stop,d*(b.c+s)-k*b.atr)
 }
 return rows
}
const round=x=>+x.toFixed(4)
function evaluate(S,v,cost,k,shift){
 const paths=new Map()
 for(const [t,s] of S)if(s[v])paths.set(t,path(s,cost,k))
 function run(start,end,target=Infinity,withdraw=false){
  let bal=100,equity=100,base=100,paid=0,n=0,wins=0,open=false,idx=0,rows
  const monthly={}
  for(let t=start;t<end;t+=D){
   if(withdraw&&!open&&bal>100&&month(t)!==month(t-D)){
    paid+=bal-100;equity=base=bal=100
   }
   if(!days.has(t))continue
   let ref=bal
   if(!open&&paths.has(t)){rows=paths.get(t);open=true;idx=0;n++}
   if(open){
    const r=rows[idx++];assert.equal(t,r.t)
    const worst=base+r.worst
    if(target&& (worst<=90||worst<=ref-5))return {status:worst<=90?'max':'daily',t,paid}
    bal=base-r.swap;equity=base+r.mark
    if(r.done){
     if(r.mark>0)wins++
     open=false;bal=base=equity
     if(n>=4&&bal>=100+target&&target)return {status:'pass',t,paid}
    }
   }
   monthly[month(t)]=equity

  }
  return {status:'time',monthly,n,wins,open,paid}
 }
 const x=run(first,last+D,0),m={},annual={}
 let old=100
 for(const [key,value] of Object.entries(x.monthly)){m[key]=round(100*(value/old-1));old=value}
 old=100
 const results={},fund={eligible:0,out:0,paid:0,short:0},noPay={out:0}
 for(const y of years){
  const close=x.monthly[y+'-12'];annual[y]=round(100*(close/old-1));old=close
  const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),last-90*D)
  const z=results[y]={pass:0,daily:0,max:0,time1:0,time2:0}
  for(let q=0;q<61;q++){
   const start=a+Math.round((b-a)/D*(q+shift)/(60+2*shift))*D,end=start+90*D
   const f=run(start,end,10),g=f.status==='pass'?run(f.t+D,end,5):null,r=g||f
   z[r.status==='time'?(g?'time2':'time1'):r.status]++
   if(r.status!=='pass')continue
   if(r.t+365*D>last){fund.short++;continue}
   fund.eligible++
   const funded=run(r.t+D,r.t+366*D,Infinity,true)
   fund.paid+=funded.paid
   if(funded.status!=='time')fund.out++
   if(run(r.t+D,r.t+366*D).status!=='time')noPay.out++
  }
  assert.equal(Object.values(z).reduce((a,b)=>a+b),61)
 }
 fund.paid=round(fund.paid)
 const independent=[]
 for(const payout of [false,true]){
  let n=0,out=0,paid=0
  for(let t=first;t+364*D<=last;t+=28*D){
   const f=run(t,t+365*D,Infinity,payout)
   n++;out+=Number(f.status!=='time');paid+=f.paid
  }
  independent.push({payout,n,out,avgPaid:round(paid/n)})
 }
 const total=Object.values(results).reduce((a,b)=>a+b.pass,0)
 const months=Object.values(m).slice(0,-1)
 return {v,cost,k,shift,signals:paths.size,trades:x.n,open:x.open,wins:x.wins,annual,total,results,fund,noPay,independent,
  negative:months.filter(x=>x<0).length,five:months.filter(x=>x>=5).length,mean:round(months.reduce((a,b)=>a+b)/months.length),monthly:m}
}
const S=signals(0)
assert([...S.values()].some(s=>s.C));console.log(JSON.stringify(count))
for(const v of 'ABCD')for(const [cost,k,s] of [['high',8,0],['x3',8,0],['high',8,.5],['high',7,0],['high',9,0]]){
 console.log(JSON.stringify(evaluate(S,v,cost,k,s)))
}
for(const offset of [-12,12])console.log(JSON.stringify({offset,...evaluate(signals(offset),'A','high',8,0)}))
