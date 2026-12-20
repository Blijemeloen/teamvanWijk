// Controleer of M5 van XAUUSD+ exact dezelfde biedprijzen geeft als M15 van XAUUSD.
const {load}=require('./mt5.cjs'),assert=require('node:assert/strict');
const M=load('M15'),F=load('M5'),step=300000;
for(const series of [M,F])for(let i=0;i<series.length;i++){
 const b=series[i];
 assert(!i||b.t>series[i-1].t);
 assert(b.h>=Math.max(b.o,b.c)&&b.l<=Math.min(b.o,b.c)&&b.sp>=0);
}
const five=new Map(F.map(b=>[b.t,b]));
const slots=new Set(M.map(b=>b.t));
for(let year=2023;year<=2026;year++){
 const inYear=b=>new Date(b.t).getUTCFullYear()===year;
 const rows=M.filter(inYear),sub=F.filter(inYear);
 const out={m15:rows.length,m5:sub.length,geenM15:0,onvolledig:0,afwijkend:0,spreadAnders:0,maxSlotverschil:0};
 for(const b of sub)if(!slots.has(Math.floor(b.t/(3*step))*3*step))out.geenM15++;
 for(const b of rows){
  const x=[0,1,2].map(n=>five.get(b.t+n*step));
  if(x.some(v=>!v)){out.onvolledig++;continue}
  if(b.o!==x[0].o||b.c!==x[2].c||b.h!==Math.max(...x.map(v=>v.h))||b.l!==Math.min(...x.map(v=>v.l)))out.afwijkend++;
  if(b.sp!==Math.min(...x.map(v=>v.sp)))out.spreadAnders++;
  out.maxSlotverschil=Math.max(out.maxSlotverschil,Math.abs(b.c-x[2].c));
 }
 out.maxSlotverschil=+out.maxSlotverschil.toFixed(4);
 console.log(year,JSON.stringify(out));
}
