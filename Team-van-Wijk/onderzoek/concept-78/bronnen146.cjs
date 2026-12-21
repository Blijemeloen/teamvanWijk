// Concept 146. Bestaande MT5- en dagbestanden. Geen prijzen bijschrijven.
const fs=require('node:fs'),assert=require('node:assert/strict');
const src='../../../Cas van Wijk/onderzoek/o2/';
const {DATA}=require(src+'paden.cjs');
const {load}=require(src+'mt5.cjs');
const H=3600000,D=24*H,M=300000;
function daily(name,summary){
 const fx=name.startsWith('USD')||name==='EURUSD';
 const rows=fs.readFileSync(DATA+(fx?'av/'+name+'_d1':'fred/'+name)+'.csv','utf8').trim().split(/\r?\n/).slice(1);
 const arr=[];let blanks=0;
 for(const line of rows){
  const cells=line.split(','),t=Date.parse(cells[0]+'T00:00:00Z'),v=cells[fx?4:1]?.trim();
  assert(Number.isFinite(t));
  if(!v||v==='.'){blanks++;continue}
  assert(Number.isFinite(+v)&&(name==='DFII10'||+v>0));
  arr.push({t,v:+v});
 }
 arr.sort((a,b)=>a.t-b.t);
 assert(arr.every((b,i)=>!i||b.t>arr[i-1].t));
 summary[name]={rows:arr.length,blanks,from:new Date(arr[0].t).toISOString().slice(0,10),until:new Date(arr.at(-1).t).toISOString().slice(0,10)};
 return new Map(arr.map(r=>[r.t,r.v]));
}
// Vergelijk de laatste zes gezamenlijke waarnemingen. Geen onbeperkt hergebruik.
function windowAt(list,day,lag){
 const a=[];
 for(let t=day-lag*D;t>=day-(lag+13)*D&&a.length<6;t-=D){
  if(list.every(m=>m.has(t)))a.push({t,values:list.map(m=>m.get(t))});
 }
 if(a.length<6||a[0].t<day-(lag+4)*D)return null;
 return a[0].values.map((v,i)=>v-a[5].values[i]);
}
function dailySignals(list,day,extra=0){
 const f=windowAt(list.slice(0,3),day,2+extra);
 const r=windowAt(list.slice(3,4),day,4+extra);
 const v=windowAt(list.slice(4),day,4+extra);
 const fx=f?[Math.sign(f[0]),-Math.sign(f[1]),-Math.sign(f[2])]:[];
 const dollar=f?(fx.every(x=>x===fx[0])?fx[0]:0):null;
 return {dollar,
  real:dollar==null||!r?null:(-Math.sign(r[0])===dollar?dollar:0),
  calm:v?v[0]<0&&v[1]>=0:null};
}
function pressure(sub,b){
 if(sub.length!==12||sub.some((r,i)=>r.t!==b.t+i*M||!(r.v>0)))return null;
 if(sub[0].o!==b.o||sub[11].c!==b.c||Math.max(...sub.map(x=>x.h))!==b.h||
   Math.min(...sub.map(x=>x.l))!==b.l||sub.reduce((s,x)=>s+x.v,0)!==b.v)return false;
 const score=(r)=>r.h>r.l?(r.c-r.o)/(r.h-r.l):0;
 return {plain:Math.sign(sub.reduce((s,x)=>s+score(x),0)),
         ticks:Math.sign(sub.reduce((s,x)=>s+x.v*score(x),0))};
}
function build(extra=0){
 const summary={},days=new Map(),table=new Map();
 const list=['EURUSD','USDJPY','USDCHF','DFII10','GVZ','VIX'].map(x=>daily(x,summary));
 const M5=load('M5'),hours=new Map();
 const audit={bars:M5.length,full:0,partial:0,mismatch:0,unmatched:0,opposite:0,days:0,noFX:0,noReal:0,noVol:0};
 for(const [i,b] of M5.entries()){
  assert(!(b.t%M)&&(!i||b.t>M5[i-1].t)&&b.h>=Math.max(b.o,b.c)&&b.l<=Math.min(b.o,b.c));
  const h=Math.floor(b.t/H)*H;
  if(!hours.has(h))hours.set(h,[]);
  hours.get(h).push(b);
 }
 for(const b of load('H1')){
  const p=pressure(hours.get(b.t)||[],b);
  hours.delete(b.t);
  if(p===null)audit.partial++;
  else if(!p)audit.mismatch++;
  else {audit.full++;if(p.plain*p.ticks<0)audit.opposite++}
  const when=b.t+H,day=Math.floor(when/D)*D;
  if(!days.has(day)){
   const d=dailySignals(list,day,extra);
   days.set(day,d);audit.days++;
   if(d.dollar==null)audit.noFX++;
   if(d.real==null)audit.noReal++;
   if(d.calm==null)audit.noVol++;
  }
  table.set(when,{...days.get(day),...(p||{})});
 }
 for(const rows of hours.values())audit.unmatched+=rows.length;
 return {summary,audit,table};
}
module.exports={build,pressure,windowAt,dailySignals};
if(require.main===module){
 const t=Date.UTC(2025,0,15);
 const sample=new Map(Array.from({length:15},(_,j)=>[t-j*D,j]));
 assert.deepEqual(windowAt([sample],t,4),[-5]);
 for(let j=0;j<4;j++)sample.set(t-j*D,8000);
 assert.deepEqual(windowAt([sample],t,4),[-5]);
 for(let j=4;j<=8;j++)sample.delete(t-j*D);
 assert.equal(windowAt([sample],t,4),null);
 const sub=Array.from({length:12},(_,i)=>({t:t+i*M,o:5,h:6,l:4,c:i?6:4,v:i?1:20}));
 const hour={t,o:5,h:6,l:4,c:6,v:31};
 assert.deepEqual(pressure(sub,hour),{plain:1,ticks:-1});
 assert.equal(pressure(sub.slice(1),hour),null);
 assert.equal(pressure(sub,{...hour,v:30}),false);
 const {summary,audit}=build();
 console.log(JSON.stringify({summary,audit},null,2));
}
