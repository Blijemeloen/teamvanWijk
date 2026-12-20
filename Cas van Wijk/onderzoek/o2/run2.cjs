const {bars}=require('./bars.cjs'),{evalYears}=require('./engine.cjs'),{donch}=require('./strat.cjs');
const B=bars();const fmt=R=>Object.entries(R).map(([y,x])=>`${y} ${String(x.ok).padStart(2)}`).join(' ');
const out=[];let n=0;
for(const N of [5,10,20,30,55])for(const X of [3,5,10,20])for(const k of [.5,.75,1,1.5,2,3])for(const U of [1,2,4,6,8])for(const step of [.25,.5,1])for(const dirs of ['both','long'])for(const cap of [0,4.5]){if(U==1&&step!=.5)continue;
 const p={N,X,k,U,step,dirs};const R=evalYears(B,donch(p),{r:.9,cap:cap||undefined});n++;const v=Object.values(R).map(x=>x.ok);out.push([Math.min(v[0],v[1]),Math.min(...v),JSON.stringify(p)+' cap'+cap,fmt(R)])}
console.log('configs',n);console.log('--- beste op 2023-24 (min), met 2025-26 erbij');out.sort((a,b)=>b[0]-a[0]).slice(0,12).forEach(x=>console.log(x[0],x[2],x[3]));
console.log('--- beste op alle 4 (min)');out.sort((a,b)=>b[1]-a[1]).slice(0,12).forEach(x=>console.log(x[1],x[2],x[3]));
