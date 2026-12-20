// Beschikbare eerste uitbraken, vóór rekening- en positiefilters.
const {MK}=require('./mkt.cjs'),{donH}=require('./stratH.cjs'),{confirm}=require('./p67.cjs');
const assert=require('node:assert/strict');
const H=MK.XAU.H(),M=MK.XAU.M(),HR=3600000;
const S=confirm(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),'eerste');
const c=S.init(H),times=new Set(M.map(b=>b.t));
const years=Array.from({length:4},()=>({n:0,missing:0,delay:0,roll:0,none:0,invalid:0}));
let j=0;
for(let i=0;i<H.length;i++){
 const h=H[i],y=new Date(h.t).getUTCFullYear();
 if(y<2023||y>2026||h.t>=Date.UTC(2026,11,19))continue;
 const [o]=S.orders(H,i,c,{pos:[]});
 if(!o)continue;
 const v=years[y-2023];v.n++;
 assert(h.c>Math.max(...H.slice(i-48,i).map(x=>x.h)));
 if([0,1,2,3].some(k=>!times.has(h.t+k*HR/4)))v.missing++;
 while(j<M.length&&M[j].t<h.t+HR)j++;
 if(!M[j]){v.none++;continue}
 if(M[j].t!==h.t+HR)v.delay++;
 if(Math.floor(h.t/864e5)!==Math.floor(M[j].t/864e5))v.roll++;
 if((M[j].o+1.6*MK.XAU.sp(M[j]))*(1+.00006)<=o.sl)v.invalid++;
}
years.forEach((v,i)=>console.log(2023+i,JSON.stringify(v)));
