// F2 verfijnd: bredere stops, meer eenheden, stapgrootte
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
for(const N of [24,36,48,72])for(const X of [12,18,24,36])for(const sk of [3,4,5,6,8])for(const U of [3,4,5,6,8])for(const step of [.5,1,2]){if(X>N)continue;if(j++%np!==part)continue;
 const St=donH({N,X,sk,U,step,tf:0});const R=evalAll(St,{r:.9});out.push([minOk(R),`N${N} X${X} sk${sk} U${U} st${step}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,12).forEach(x=>console.log(x[0],x[1].padEnd(26),x[2]));
