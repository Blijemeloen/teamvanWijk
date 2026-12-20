// Hoe ver ligt de historische oefeninstap van de opening na het H1-signaal?
const {MK}=require('./mkt.cjs'),{gpt,U}=require('./stratG.cjs');
const B=MK.XAU.H(),M=MK.XAU.M(),G=gpt({M}),c=G.init(B);
const HR=3600000,DAY=24*HR,times=new Set(M.map(b=>b.t));
const years=Array.from({length:4},()=>({n:0,eerder:0,gelijk:0,later:0,geenOefenprijs:0,geenLaatsteKwartier:0,geenOpening:0}));
for(let i=0;i<B.length;i++){
 const h=B[i].t,t=h+HR,y=new Date(t).getUTCFullYear();
 if(y<2023||y>2026||!G.orders(B,i,c,{pos:[],target:5}).length)continue;
 const v=years[y-2023],d=Math.floor((U(h)+HR-1)/DAY),e=c.sig.get(d).tE;
 v.n++;
 if(!times.has(e))v.geenOefenprijs++;
 else if(e<t)v.eerder++;
 else if(e===t)v.gelijk++;
 else v.later++;
 if(!times.has(t-HR/4))v.geenLaatsteKwartier++;
 if(!times.has(t))v.geenOpening++;
}
years.forEach((v,i)=>console.log(2023+i,JSON.stringify(v)));
