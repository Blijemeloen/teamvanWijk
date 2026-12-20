// F2 met lager risico en rem
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const P=[{N:36,X:24,sk:4,U:4,step:.5},{N:36,X:24,sk:6,U:6,step:.5},{N:48,X:24,sk:4,U:4,step:1},{N:36,X:24,sk:5,U:5,step:.5},{N:48,X:24,sk:5,U:6,step:1}];
for(const p of P)for(const r of [.4,.5,.6,.75,.9])for(const [brake,bf] of [[0,1],[3,.5],[5,.5],[3,.3]])for(const cap of [0,2.7]){if(j++%np!==part)continue;
 const R=evalAll(donH({...p,tf:0}),{r,brake,bf,cap:cap||undefined});out.push([minOk(R),`${JSON.stringify(p)} r${r} rem${brake}/${bf} cap${cap}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(x[0],x[1].padEnd(60),x[2]));
