// Ronde 5: trend + Azië-fade op echte MT5-data met spread. Rooster fade-parameters × gewichten.
const {evalAll,fmt,minOk}=require('./all3.cjs'),{donH,fade,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))});
for(const b of [6,7])for(const c of [16,20])for(const e of [.3,.6,.9])for(const sk of [.5,.75,1])for(const tpR of [.75,1,1.5])for(const [tw,fw] of [[.7,1],[.5,1],[1,1],[0,1]]){if(j++%np!==part)continue;
 const parts=[wrap(fade({a:0,b,c,x:23,e,sk,tpR,tag:'F'}),fw)];if(tw)parts.unshift(wrap(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'}),tw));
 const R=evalAll(combo(parts),{r:.9,cost:'real'});out.push([minOk(R),`b${b} c${c} e${e} sk${sk} tp${tpR} trend${tw}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,15).forEach(x=>console.log(x[0],x[1].padEnd(36),x[2]));
