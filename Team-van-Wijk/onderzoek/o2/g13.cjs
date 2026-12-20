const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,fakeout,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))});
for(const [a,b,c,x] of [[0,7,20,23],[0,7,16,22]])for(const e of [0,.25,.5])for(const m of [.25,.5,1])for(const tpR of [1,1.5,2,3])for(const tw of [0,.7]){if(j++%np!==part)continue;
 const F=wrap(fakeout({a,b,c,x,e,m,tpR,tag:'V'}),1);const St=tw?combo([wrap(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'}),tw),F]):F;
 const R=evalAll(St,{r:.9});out.push([minOk(R),`valse uitbraak ${a}-${b}/${c}/${x} e${e} m${m} tp${tpR} trend×${tw}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(x[0],x[1].padEnd(50),x[2]));
