// Robuustheid combinatie trend×0.7 + fade(0-7, instap tot c, sluit x, e, sk, tp)×1: buren en kosten
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,fade,combo}=require('./stratH.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;const out=[];
const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))});
const mk=(f,tw=.7,fw=1,t={})=>combo([wrap(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T',...t}),tw),wrap(fade({a:0,b:7,c:20,x:23,e:.5,sk:.75,tpR:1,tag:'F',...f}),fw)]);
const V=[['basis',{}],...[16,18,19,21,22].map(c=>['c'+c,{c}]),...[21,22].map(x=>['x'+x,{x}]),...[.35,.4,.6,.65].map(e=>['e'+e,{e}]),...[.6,.65,.85,.9].map(sk=>['sk'+sk,{sk}]),...[.8,.9,1.1,1.2].map(tpR=>['tp'+tpR,{tpR}]),...[6,8].map(b=>['range0-'+b,{b}])];
for(const [n,f] of V){if(j++%np!==part)continue;const R=evalAll(mk(f),{r:.9});const H=evalAll(mk(f),{r:.9,cost:'high'});out.push([n.padEnd(10),'basis',minOk(R),fmt(R),'| hoog',minOk(H),fmt(H)])}
out.forEach(x=>console.log(x.join(' ')));
