// trend (T1) + RSI2-terugval (marktorders) met regime-schakeling op efficiëntieratio (ER over n uur): trend alleen bij ER>=thr, terugval alleen bij ER<thr
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,mrH,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const erArr=(B,n)=>{const er=new Float64Array(B.length);let v=0;for(let i=1;i<B.length;i++){v+=Math.abs(B[i].c-B[i-1].c);if(i>n)v-=Math.abs(B[i-n].c-B[i-n-1].c);if(i>n)er[i]=Math.abs(B[i].c-B[i-n].c)/(v||1)}return er};
const gate=(s,n,thr,hi,rk)=>({...s,init(B,o){const c=s.init(B,o);c.__er=erArr(B,n);return c},orders(B,i,c,a){if(!a.pos.some(x=>x.tag===s.tag)){const e=c.__er[i];if(hi?e<thr:e>=thr)return []}return (s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk}))}});
for(const n of [48,120,240])for(const thr of [0,.1,.15,.2,.3])for(const [lo,hi2,sk,tp] of [[10,70,2,4],[20,70,1,8],[5,60,2,2],[10,60,3,4]])for(const mw of [.5,1]){if(j++%np!==part)continue;
 const T=gate(donH({N:36,X:24,sk:4,U:4,step:.5,tf:0,tag:'T'}),n,thr,true,thr?1:.7);const M=gate(mrH({lo,hi:hi2,sk,tp,tf:100,both:true,tag:'M'}),n,thr||9,false,mw);
 const R=evalAll(combo([T,M]),{r:.9});out.push([minOk(R),`ER${n} drempel${thr} mr(${lo},${hi2},${sk},${tp})×${mw}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(x[0],x[1].padEnd(36),x[2]));
