// Concept 172. Next-hour forecasts, no trading or broker access.
const fs=require('node:fs'),assert=require('node:assert/strict')
const root='../../../Cas van Wijk/',M=300000,H=12*M,D=24*H
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,sq=x=>x*x,rms=a=>Math.sqrt(mean(a.map(sq)))
const date=t=>new Date(t).toISOString().slice(0,10)
function es(){
 return fs.readFileSync(root+'marktdata-extern/US500-fut_M5_servertijd.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>{
  const [day,time,o,h,lw,c]=l.split('\t')
  return {t:Date.parse(day.replaceAll('.','-')+'T'+time+'Z'),o:+o,h:+h,l:+lw,c:+c}
 })
}
const clock=z=>new Intl.DateTimeFormat('en-GB',{timeZone:z,hour:'2-digit',hourCycle:'h23'})
const ny=clock('America/New_York'),eu=clock('Europe/Helsinki')
function pairs(B,sym){
 const bars=new Map(),used=new Set(),days=new Set()
 for(const b of B){
  assert(b.t%M===0&&!bars.has(b.t)&&b.l>0&&b.l<=Math.min(b.o,b.c)&&b.h>=Math.max(b.o,b.c))
  bars.set(b.t,b);days.add(b.t-b.t%D)
 }
 const hist=Array.from({length:6},()=>[]),out=[]
 let missing=0,weekdays=0
 for(let d=B[0].t-B[0].t%D;d<=B.at(-1).t;d+=D){
  if(new Date(d).getUTCDay()%6===0)continue
  weekdays++
  const offset=sym==='ES'?7:Number(eu.format(d+12*H))-Number(ny.format(d+12*H))
  const hours=hist.map((a,j)=>{
   const u=d+(9.5+offset+j)*H
   const x=Array.from({length:12},(_,i)=>bars.get(u+i*M))
   if(x.some(b=>!b)){missing++;return null}
   x.forEach(b=>used.add(b.t))
   const r=Math.log(x[11].c/x[0].o),sigma=a.length>=60?rms(a.slice(-60)):0
   a.push(r)
   return {z:sigma?r/sigma:null,sigma,x}
  })
  for(let j=1;j<6;j++){
   const p=hours[j-1],q=hours[j]
   if(p?.z==null||q?.z==null)continue
   const price=p.x.at(-1).c,rel=v=>Math.log(v/price)/q.sigma
   out.push({day:date(d),j,m:p.z,y:q.z,end:rel(q.x.at(-1).c),
    up:rel(Math.max(...q.x.map(b=>b.h))),down:-rel(Math.min(...q.x.map(b=>b.l)))})
  }
 }
 const x=out.map(p=>p.m),y=out.map(p=>p.y),mx=mean(x),my=mean(y)
 const corr=mean(out.map(p=>(p.m-mx)*(p.y-my)))/rms(x.map(v=>v-mx))/rms(y.map(v=>v-my))
 const quiet=out.filter(p=>Math.abs(p.m)<.5),big=out.filter(p=>Math.abs(p.m)>=2)
 return {out,info:{sym,first:date(B[0].t),last:date(B.at(-1).t),bars:B.length,used:used.size,weekdays,missing,pairs:out.length,corr,
  quiet:quiet.length,big:big.length,quietRms:rms(quiet.map(p=>p.y)),bigRms:rms(big.map(p=>p.y))}}
}
// Daily expanding OLS on previous sessions only. All comparison forecasts
// use the same past 600 pairs. Levels in units of normal next-hour RMS.
const levels=[.25,.5,.75,1,1.5,2],cap=x=>Math.min(1,Math.max(0,x))
function test(out){
 let n=0,sx=0,sy=0,sxx=0,sxy=0,clipped=0,boundary=0
 const rows=[],fits=[]
 for(let i=0;i<out.length;i++){
  const p=out[i]
  while(n<i&&out[n].day<p.day){
   const q=out[n++],x=sq(q.m),y=sq(q.y)
   sx+=x;sy+=y;sxx+=x*x;sxy+=x*y
  }
  if(n<600)continue
  const raw=(n*sxy-sx*sy)/(n*sxx-sx*sx)
  const b=Math.max(0,Math.min(raw,(sy-n*1e-8)/sx)),a=(sy-b*sx)/n
  if(b!==raw)boundary++
  assert(a>0&&b>=0)
  const width=q=>Math.sqrt(a+b*sq(q.m)),w=width(p)
  const bank=out.slice(n-600,n)
  assert(bank.at(-1).day<p.day)
  const residual=bank.map(q=>q.y/width(q))
  fits.push({day:p.day,a,b,w})
  for(const k of levels)for(const d of [1,-1]){
   const finish=residual.filter(e=>d*e*w>=k).length/600
   const hit=q=>(d===1?q.up:q.down)
   const base=bank.filter(q=>hit(q)>=k).length/600
   const direct=bank.filter(q=>hit(q)*w/width(q)>=k).length/600
   if(2*finish>1)clipped++
   rows.push({day:p.day,j:p.j,k,d,finish,pred:cap(2*finish),base,direct,
    close:Number(d*p.end>=k),touch:Number(hit(p)>=k)})
  }
 }
 return {rows,boundary,clipped,first:fits[0].day,last:fits.at(-1).day,latest:fits.at(-1)}
}
function score(r){
 const avg=f=>mean(r.map(f)),brier=f=>avg(p=>sq(p.touch-f(p)))
 const close=avg(p=>p.close),touch=avg(p=>p.touch)
 return {n:r.length,close,touch,ratio:touch/close,pred:avg(p=>p.pred),direct:avg(p=>p.direct),
  brier:brier(p=>p.pred),baseline:brier(p=>p.base),empirical:brier(p=>p.direct)}
}
for(const [sym,B] of [['ES',es()],['XAU',require(root+'onderzoek/o2/mt5.cjs').load('M5')]]){
 const {out,info}=pairs(B,sym),{rows,...meta}=test(out)
 const groups={all:rows,at1130:rows.filter(p=>p.j===2),near24:rows.filter(p=>p.pred>=.22&&p.pred<.26)}
 for(const k of levels)groups['k'+k]=rows.filter(p=>p.k===k)
 for(const y of [2023,2024,2025,2026])groups[y]=rows.filter(p=>p.day.startsWith(String(y)))
 for(const d of [1,-1])groups['side'+d]=rows.filter(p=>p.d===d)
 console.log(JSON.stringify({info,meta}))
 for(const [name,r] of Object.entries(groups))if(r.length)console.log(JSON.stringify({sym,name,...score(r)}))
}
