const {bars}=require('./bars.cjs'),{evalYears}=require('./engine.cjs'),{donch}=require('./strat.cjs');
const B=bars();const fmt=R=>Object.entries(R).map(([y,x])=>`${y} ${String(x.ok).padStart(2)}/${x.n}`).join('  ');
const grid=[];for(const N of [10,20,40])for(const X of [5,10,20])for(const k of [1,1.5,2,3])for(const U of [1,3,5])for(const dirs of ['both','long'])grid.push({N,X,k,U,step:.5,dirs});
const out=[];for(const p of grid){const R=evalYears(B,donch(p),{r:.9});const mn=Math.min(...Object.values(R).map(x=>x.ok));out.push([mn,JSON.stringify(p),fmt(R)])}
out.sort((a,b)=>b[0]-a[0]).slice(0,15).forEach(x=>console.log(x[0],x[1],x[2]));
