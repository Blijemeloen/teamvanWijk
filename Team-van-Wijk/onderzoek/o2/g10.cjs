// trend (T1) + fade samen, met risicofracties
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,fade,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))});
for(const e of [0,.25,.5])for(const sk of [.75,1])for(const tpR of [.5,1,1.5])for(const tw of [1,.7,.5])for(const fw of [1,.7,.5]){if(j++%np!==part)continue;
 const St=combo([wrap(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'}),tw),wrap(fade({a:0,b:7,c:20,x:23,e,sk,tpR,tag:'F'}),fw)]);
 const R=evalAll(St,{r:.9});out.push([minOk(R),`fade e${e} sk${sk} tp${tpR} | trend×${tw} fade×${fw}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,12).forEach(x=>console.log(x[0],x[1].padEnd(40),x[2]));
