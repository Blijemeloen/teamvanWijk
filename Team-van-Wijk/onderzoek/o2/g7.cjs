const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,donC,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const B0={N:36,X:24,sk:4,U:4,step:.5,tf:0};
const cfgs=[];
cfgs.push(['long-only',()=>donH({...B0,both:false})]);
for(const tf of [20,50,100,200])cfgs.push(['trendfilter D1 EMA'+tf,()=>donH({...B0,tf})]);
for(const set of [[24,36,48],[36,48,72],[24,48,96],[36,72,144],[24,36,48,72,96]])for(const U of [1,2,4])cfgs.push(['ensemble N'+set.join('/')+' U'+U,()=>combo(set.map((N,k)=>{const s=donH({N,X:Math.round(N*2/3),sk:4,U,step:.5,tf:0,tag:'E'+k});return s}))]);
for(const m of [2,3,4,6])for(const X of [0,24])for(const tpR of [0,3,6])cfgs.push([`chandelier m${m} X${X} tpR${tpR}`,()=>donC({...B0,m,X:X||24,tpR,useX:X>0,...(X?{}:{})})]);
for(const [n,f] of cfgs){if(j++%np!==part)continue;const R=evalAll(f(),{r:.9});out.push([minOk(R),n,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.forEach(x=>console.log(x[0],x[1].padEnd(36),x[2]));
