const {evalAll,fmt,minOk}=require('./all.cjs'),{donF}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
for(const base of [{N:36,X:24,sk:4,U:4,step:.5},{N:48,X:24,sk:4,U:4,step:1}])for(const ern of [24,48,120])for(const thr of [0,.15,.25,.35])for(const [h0,h1] of [[null,null],[8,20],[3,22],[9,17]]){if(j++%np!==part)continue;
 const R=evalAll(donF({...base,tf:0,ern,thr,h0,h1}),{r:.9});out.push([minOk(R),`${JSON.stringify(base)} er${ern}>${thr} uren${h0}-${h1}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,8).forEach(x=>console.log(x[0],x[1].padEnd(64),x[2]));
