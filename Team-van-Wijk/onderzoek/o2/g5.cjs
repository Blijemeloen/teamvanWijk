// F5: combinaties van deelstrategieën (trend H1 + sessie-uitbraken + RSI2-terugval) met risico per deel
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,mrH,sess,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const mkS=(p)=>{const s=sess(p);s.tag=p.tag;return s};
const T=(rk)=>{const s=donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'});return wrap(s,rk)};
const wrap=(s,rk)=>({...s,tag:s.tag,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))});
const SESS=(rk)=>[wrap(mkS({a:0,b:7,c:14,sk:2,rr:2,tf:50,tag:'A'}),rk),wrap(mkS({a:7,b:10,c:15,sk:2,rr:2,tf:50,tag:'L'}),rk),wrap(mkS({a:13,b:16,c:20,sk:2,rr:2,tf:50,tag:'N'}),rk)];
const MR=(rk)=>wrap(mrH({lo:20,hi:70,sk:1,tp:8,tf:100,both:true,tag:'M'}),rk);
for(const tr of [1,.7,.5])for(const sr of [0,.3,.5,.7])for(const mr of [0,.3,.5])for(const r of [.9,.75,.6]){if(j++%np!==part)continue;
 const parts=[T(tr)];if(sr)parts.push(...SESS(sr));if(mr)parts.push(MR(mr));const St=combo(parts);const R=evalAll(St,{r});out.push([minOk(R),`trend${tr} sessies${sr} mr${mr} r${r}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(x[0],x[1].padEnd(36),x[2]));
