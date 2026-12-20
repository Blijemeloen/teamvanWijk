// los: gisteren-fade en Londen/NY-fade op echte data
const {evalAll,fmt,minOk}=require('./all3.cjs'),{pdFade2,fade}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
for(const [h0,h1,x] of [[1,22,23],[8,20,23],[1,12,16]])for(const e of [0,.3,.6])for(const sk of [.5,.75,1])for(const tpR of [.75,1,1.5]){if(j++%np!==part)continue;const R=evalAll(pdFade2({h0,h1,x,e,sk,tpR}),{r:.9});out.push([minOk(R),`gisteren-fade ${h0}-${h1}/${x} e${e} sk${sk} tp${tpR}`,fmt(R)])}
for(const [a,b,c,x] of [[7,10,16,20],[13,16,20,23],[0,4,12,20],[2,8,20,23]])for(const e of [.3,.6])for(const sk of [.5,.75,1])for(const tpR of [.75,1,1.5]){if(j++%np!==part)continue;const R=evalAll(fade({a,b,c,x,e,sk,tpR}),{r:.9});out.push([minOk(R),`fade ${a}-${b}/${c}/${x} e${e} sk${sk} tp${tpR}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,14).forEach(x=>console.log(x[0],x[1].padEnd(40),x[2]));
