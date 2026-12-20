const {evalAll,fmt,minOk}=require('./all3.cjs'),{donH,fadeF,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))});
const base={a:0,b:6,c:20,x:23,e:.6,sk:1,tpR:.75};
const V=[['basis',{}],['tf20',{tf:20}],['tf50',{tf:50}],['tf100',{tf:100}],['w<2',{wmax:2}],['w<3',{wmax:3}],['w<4',{wmax:4}],['w>1',{wmin:1}],['w>1.5',{wmin:1.5}],['geen vr',{dow:[5]}],['geen ma',{dow:[1]}],['geen wo',{dow:[3]}],
 ['lay e2=1.2',{lay:1,e2:1.2}],['lay e2=1.5',{lay:1,e2:1.5,sk:1.5-.6+.4}],['c18',{c:18}],['c22',{c:22}],['x21',{x:21}],['x22',{x:22}]];
for(const [n,v] of V)for(const tw of [.7,.5]){if(j++%np!==part)continue;const St=combo([wrap(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'}),tw),wrap(fadeF({...base,...v,tag:'F'}),1)]);
 const R=evalAll(St,{r:.9});out.push([minOk(R),`${n} trend${tw}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.forEach(x=>console.log(x[0],x[1].padEnd(22),x[2]));
