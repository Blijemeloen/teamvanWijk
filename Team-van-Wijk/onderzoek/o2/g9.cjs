const {evalAll,fmt,minOk}=require('./all.cjs'),{fade}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
for(const [a,b,c,x] of [[0,7,14,22],[0,7,20,23],[7,10,16,20],[0,7,12,16],[0,8,16,23]])for(const e of [0,.25,.5,1,1.5])for(const sk of [.75,1,1.5,2,3])for(const tpR of [.5,1,1.5,2,3]){if(j++%np!==part)continue;
 const R=evalAll(fade({a,b,c,x,e,sk,tpR}),{r:.9});out.push([minOk(R),`range${a}-${b} instap tot ${c} sluit ${x} e${e} sk${sk} tp${tpR}R`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(x[0],x[1].padEnd(44),x[2]));
