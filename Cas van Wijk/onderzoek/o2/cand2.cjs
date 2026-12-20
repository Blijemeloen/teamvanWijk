// Kandidaat K2: trend (N36 X24 4×ATR, 4 eenh. ×0,7) + Azië-fade (range 0-6, limiet ±0,6 ATR buiten de range tot 20:00, stop 1 ATR, doel 0,75R, sluit 23:00)
const {donH,fadeF,combo}=require('./stratH.cjs');
const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk})),...(s.sub?{sub:(M,j,c,a)=>(s.sub.call(s,M,j,c,a)||[]).map(o=>({...o,risk:rk}))}:{})});
const K2=(tw=.7,f={})=>combo([wrap(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'}),tw),wrap(fadeF({a:0,b:6,c:20,x:23,e:.6,sk:1,tpR:.75,tag:'F',...f}),1)]);
module.exports={K2,wrap};
if(require.main===module){const {evalAll,fmt,minOk,fundAll}=require('./all3.cjs');
 for(const cost of ['real','high','x3']){const R=evalAll(K2(),{r:.9,cost});console.log('challenge',cost.padEnd(4),minOk(R),fmt(R),'| mediaan dagen',Object.values(R).map(v=>v.med?.toFixed(0)).join('/'),'| 2023 waarom',JSON.stringify(R[2023].why))}
 for(const cost of ['real','high'])for(const [r,tw] of [[.9,.7],[.6,.7],[.45,.7],[.3,.7],[.45,.5]])for(const [brake,bf] of [[0,1],[5,.3]]){const x=fundAll(K2(tw),{r,brake,bf,cost});console.log('funded',cost.padEnd(4),'risico',r,'trend×'+tw,'rem',brake,'| eruit 1 jaar',(x.out*100).toFixed(0)+'%','|',x.pm.toFixed(2)+'%/mnd','n',x.n)}}
