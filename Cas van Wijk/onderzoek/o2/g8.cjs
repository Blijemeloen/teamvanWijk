// anti-martingaal: risico start op fractie a van 0,9% en groeit lineair tot 0,9% bij +g% winst (per fase)
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,donC}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
for(const [n,p] of [['T1',{N:36,X:24,sk:4,U:4,step:.5,tf:0}],['T2',{N:36,X:24,sk:6,U:6,step:.5,tf:0}],['T3',{N:48,X:24,sk:4,U:4,step:1,tf:0}],['L',{N:36,X:24,sk:4,U:4,step:.5,tf:0,both:false}]])
 for(const a of [.3,.5,.7])for(const g of [2,4,6])for(const U of [p.U,p.U+2]){if(j++%np!==part)continue;const R=evalAll(donH({...p,U}),{r:.9,am:[a,g]});out.push([minOk(R),`${n} U${U} start${a} vol bij +${g}%`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(x[0],x[1].padEnd(30),x[2]));
