// Hoe vaak is de volgende opening ongeschikt voor de vooraf berekende stop of het doel?
const {MK}=require('./mkt.cjs'),{value}=require('./p59.cjs');
const H=MK.XAU.H(),M=MK.XAU.M(),HR=3600000;
for(const mode of ['terug','door']){
 const S=value(mode),signals=S.init(H);
 for(const cost of [1.6,2.5]){
  let j=0;
  const years=Array.from({length:4},()=>({n:0,gap:0,stop:0,doel:0}));
  for(const [i,o] of signals){
   const t=H[i].t+HR;
   if(t<Date.UTC(2023,0,1)||t>=Date.UTC(2026,11,19))continue;
   while(j<M.length&&M[j].t<t)j++;
   if(j===M.length)break;
   const b=M[j],p=b.o+(o.dir>0?cost*MK.XAU.sp(b):0);
   const v=years[new Date(t).getUTCFullYear()-2023];
   v.n++;
   if(t!==b.t)v.gap++;
   if((p-o.sl)*o.dir<=0)v.stop++;
   if((o.tp-p)*o.dir<=0)v.doel++;
  }
  console.log(mode,cost,JSON.stringify(years));
 }
}
