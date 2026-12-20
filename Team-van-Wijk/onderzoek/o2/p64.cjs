// Uitvoerbare signalen, onafhankelijk van open posities, rem en challenge.
const {MK}=require('./mkt.cjs'),{load}=require('./mt5.cjs');
const {patient}=require('./p63.cjs'),assert=require('node:assert/strict');
const H=MK.XAU.H(),HR=3600000;
for(const tf of ['M15','M5']){
 const M=load(tf);
 for(const fraction of [.25,.5]){
  const S=patient(fraction),signals=S.init(H);
  for(const cost of [1.6,2.5]){
   let j=0;
   const years=Array.from({length:4},()=>({n:0,miss:0,fill:0,incomplete:0,stopOnFill:0,gap:0}));
   for(const [i] of signals){
    const t=H[i].t+HR;
    if(t<Date.UTC(2023,0,1)||t>=Date.UTC(2026,11,19))continue;
    const v=years[new Date(t).getUTCFullYear()-2023];
    const [o]=S.orders(H,i,signals,{pos:[]}),long=o.dir>0;
    while(j<M.length&&M[j].t<t)j++;
    let bars=0,filled=false;
    for(let k=j;k<M.length&&M[k].t<t+HR;k++){
     bars++;
     const b=M[k],s=cost*MK.XAU.sp(b);
     if(filled||!(long?b.l+s<o.px:b.h>o.px))continue;
     const px=long?Math.min(o.px,b.o+s):Math.max(o.px,b.o);
     if(o.dir*(px-o.sl)<=0){v.gap++;break}
     filled=true;
     if(long?b.l<=o.sl:b.h+s>=o.sl)v.stopOnFill++;
    }
    v.n++;
    if(filled)v.fill++;else v.miss++;
    if(bars!==(tf==='M5'?12:4))v.incomplete++;
   }
   const total=Object.fromEntries(Object.keys(years[0]).map(k=>[k,years.reduce((a,b)=>a+b[k],0)]));
   assert.equal(total.n,535);
   console.log(tf,fraction,cost,JSON.stringify(total),years.map(y=>y.fill).join('/'));
  }
 }
}
