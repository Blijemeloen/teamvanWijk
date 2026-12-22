// Concept 171. Offline XAU M5. Run from concept-78.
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
const hi=a=>Math.max(...a.map(b=>b.h)),lo=a=>Math.min(...a.map(b=>b.l))
const full=a=>a?.length===276&&a.every((i,j)=>B[i].t%D===(12+j)*M)
const count={bars:B.length,days:days.size,full:[...days.values()].filter(full).length,missing:0,missingWeekdays:0}
for(let t=first;t<=last;t+=D)if(new Date(t).getUTCDay()%6&&!days.has(t))count.missingWeekdays++
const median=a=>{const x=a.slice().sort((a,b)=>a-b);return (x[x.length>>1]+x[(x.length-1)>>1])/2}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length
for(const b of B)assert(Number.isFinite(b.v)&&b.v>=0)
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
// Fixed session rules. Every reference window ends before the decision.
const setups=[],history=[]
Object.assign(count,{history:0,incomplete:0,noFX:0,neutral:0,noConfirm:0})
for(const [t,idx] of days){
 const u=opening(t),i=idx.find(j=>B[j].t===u)
 if(i==null){count.missing++;continue}
 const b=B[i],body=Math.abs(b.c-b.o)
 const ref=history.slice(-20)
 history.push({body,v:b.v})
 if(ref.length<20){count.history++;continue}
 // Server 10 = London 08. Asia proxy from start of gold day.
 const pre=idx.filter(j=>j<i).map(j=>B[j])
 if(pre.length!==(u-t-H)/M||pre.some((x,j)=>x.t!==t+H+j*M)){count.incomplete++;continue}
 const asia=pre.slice(0,108),lon=pre.slice(108)
 assert(lon[0].t===t+10*H)
 const U=hi(asia),L=lo(asia),A=hi(lon),Z=lo(lon),mid=(A+Z)/2
 const price=lon.at(-1).c
 const vwap=pre.reduce((s,x)=>s+x.v*(x.h+x.l+x.c)/3,0)/pre.reduce((s,x)=>s+x.v,0)
 const fxMove=eu.get(u)/eu.get(u-H)-jp.get(u)/jp.get(u-H)
 if(!Number.isFinite(fxMove))count.noFX++
 const trend=price>U&&price>mid?1:price<L&&price<mid?-1:0
 const turn=price>L&&price<U?Number(Z<L)-Number(A>U):0
 const d=trend||turn
 if(!d){count.neutral++;continue}
 const active=b.v>=median(ref.map(x=>x.v))
 const small=body<=median(ref.map(x=>x.body))
 // First close outside the opening bar, even if opposite (no retry).
 let j=i+1
 for(;j<i+6;j++){
  const x=B[j]
  if(!x||x.t!==u+(j-i)*M||x.c>b.h||x.c<b.l)break
 }
 if(j===i+6||B[j]?.t!==u+(j-i)*M||B[j+1]?.t!==B[j].t+M||
   d*(B[j].c-(d>0?b.h:b.l))<=0){count.noConfirm++;continue}
 const range=B.slice(i,j+1)
 setups.push({t,i:j+1,d,edge:d>0?lo(range):hi(range),until:u+2*H,
   type:trend?'trend':'turn',weighted:d*(price-vwap)>0,
   active,shape:trend?!small:small,covered:Number.isFinite(fxMove),agree:d*fxMove>0})
}
assert.equal(count.days,count.missing+count.history+count.incomplete+count.neutral+count.noConfirm+setups.length)
function path({i,d,edge,until},cost,k){
 const C=CM[cost],L=d>0,sp=b=>cfg.sp(b)*C.k
 const e=(B[i].o+(L?sp(B[i]):0))*(1+d*C.slip)
 // Mirror original fill-to-stop distance using entry quote under same costs.
 const original=(B[i].o+(L?0:sp(B[i])))*(1-d*C.slip)
 const dist=-d*(original-edge-(L?sp(B[i-1]):0)),stop=e-d*dist
 if(dist<=0||d*(B[i].o+(L?0:sp(B[i]))-stop)<=0)return null
 const fee=e*cfg.com*C.k,units=.90/(dist+stop*C.slip+fee)
 const net=x=>units*(d*(x-e)-fee),target=e+d*k*dist
 assert(Math.abs(net(stop*(1-d*C.slip))+.90)<1e-8)
 const r={t:B[i].t-B[i].t%D,worst:0,done:true,gap:false,both:false}
 for(let j=i;j<B.length;j++){
  const b=B[j],s=L?0:sp(b)
  assert(b.t<r.t+D,'overnight data gap')
  if(j>i&&b.t!==B[j-1].t+M)r.gap=true
  const open=b.o+s,bad=L?b.l:b.h+s,good=L?b.h:b.l+s
  const hit=d*(bad-stop)<=0,take=d*(good-target)>=0
  const close=x=>net(x*(1-d*C.slip))
  if(b.t>=until){r.mark=close(open);r.worst=Math.min(r.worst,r.mark);return [r]}
  if(hit){
   r.both=take
   r.mark=close(L?Math.min(open,stop):Math.max(open,stop))
   r.worst=Math.min(r.worst,r.mark);return [r]
  }
  r.worst=Math.min(r.worst,net(bad))
  if(take){r.mark=net(target);return [r]}
 }
 throw Error('missing exit')
}
const round=x=>+x.toFixed(4)
function evaluate(S,v,cost,k,shift){
 const paths=new Map()
 for(const [t,s] of S){const p=path(s,cost,k);if(p)paths.set(t,p)}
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
 for(const [key,value] of Object.entries(x.monthly)){m[key]=round(value-old);old=value}
 old=100
 const results={},fund={eligible:0,out:0,paid:0,short:0},noPay={out:0}
 for(const y of years){
  const close=x.monthly[y+'-12'];annual[y]=round(close-old);old=close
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
 const pnl=[...paths.values()].map(p=>p[0].mark)
 const byPeriod=[2023,2025].map(y=>{
  const z=[...paths].filter(([t])=>t>=Date.UTC(y,0,1)&&t<Date.UTC(y+2,0,1)).map(([,p])=>p[0].mark)
  return {y,n:z.length,avgR:round(mean(z)/.9)}
 })
 return {v,withoutTop3:round(pnl.slice().sort((a,b)=>b-a).slice(3).reduce((a,b)=>a+b,0)),byPeriod,avgR:round(mean(pnl)/.9),gaps:[...paths.values()].filter(p=>p[0].gap).length,both:[...paths.values()].filter(p=>p[0].both).length,cost,k,shift,signals:paths.size,trades:x.n,open:x.open,wins:x.wins,annual,total,results,fund,noPay,independent,
  negative:months.filter(x=>x<0).length,five:months.filter(x=>x>=5).length,mean:round(months.reduce((a,b)=>a+b)/months.length),monthly:m}
}
console.log(JSON.stringify({count,candidates:setups.length}))
const rules={
 main:s=>s.weighted&&s.active&&s.shape&&s.agree,
 matched:s=>s.weighted&&s.active&&s.shape&&s.covered,
 noDollar:s=>s.weighted&&s.active&&s.shape,
 noVolume:s=>s.weighted&&s.shape&&s.agree,
 noShape:s=>s.weighted&&s.active&&s.agree,
 noVWAP:s=>s.active&&s.shape&&s.agree,
 context:s=>s.weighted,
 trend:s=>rules.main(s)&&s.type==='trend',
 turn:s=>rules.main(s)&&s.type==='turn',
 absorption:s=>s.type==='turn'&&s.active&&s.shape,
 otherTurn:s=>s.type==='turn'&&!(s.active&&s.shape)
}
for(const [v,rule] of Object.entries(rules)){
 const S=new Map(setups.filter(rule).map(s=>[s.t,{...s,d:-s.d}]))
 for(const [cost,k,shift] of ['main','absorption'].includes(v)?[['high',2,0],['high',2,.5],['x3',2,0],['high',1.5,0],["high",2.5,0],["x3",1.5,0],["x3",2.5,0]]:[['high',2,0]]){
  const a=evaluate(S,v,cost,k,shift)
  assert(!a.open&&a.trades===a.signals)
  console.log(JSON.stringify({...a,skipped:S.size-a.trades}))
 }
}
