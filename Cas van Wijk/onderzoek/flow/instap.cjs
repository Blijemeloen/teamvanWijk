// Ronde 105 T: instappen van 1.3 (T = goudtrend, B = BTC-trend, A = Azië) gesplitst naar de orderflow rond de instap.
// node flow/instap.cjs <T|B|A> <van> <tot> <high|x3> <BTC|XAUQ|XAUT|XAUP|NQ> [oud|mt5] [koers = zelfde vensters met de koersbeweging in plaats van delta] ; TVW_FLOW = map met balken, TVW_OUD = oude koersen
const {MK}=require('../o2/mkt.cjs'),{api,phase}=require('../o2/engP.cjs'),{donH}=require('../o2/stratH.cjs'),{gptA}=require('../o2/stratA.cjs'),{laad}=require('./flow.cjs');
const DAY=864e5,MIN=6e4;
let oudGeladen=false; // laad.cjs vervangt de nieuwe koersen in MK: vraag eerst mt5 en dan pas oud
function trades(deel,van,tot,cost,bron){if(bron!=='mt5'){require('../oud/laad.cjs').laad(MK,van,tot);oudGeladen=true}else if(oudGeladen)throw Error('vraag eerst de nieuwe koersen (mt5) en dan pas de oude');const n=deel==='B'?'BTC5':'XAU',X=MK[n].M(),L=[];
 const S=deel==='B'?donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}):deel==='T'?donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}):gptA({M:X,N:120,thr:2}),w={B:.5,T:.7,A:.8}[deel];
 const P=api([{name:n,H:MK[n].H(),M:X,cfg:MK[n],S,w}]).P;phase(P,0,Date.UTC(tot+1,0,1),1e9,{r:1,cost,noLimit:true,book:{push(p){p.sl0=p.sl;p.p0=p.e;L.push(p)}}});
 return L.filter(p=>p.close!=null&&new Date(p.t).getUTCFullYear()>=van).map(p=>({t:p.t,tc:p.tc,d:p.d,b:p.bucket,R:(p.u*(p.close-p.p0)*p.d+p.net)/(p.u*Math.abs(p.p0-p.sl0))}))}
// som van de delta over balken [a,b) in minuten rond t, als z-waarde met de spreiding van de vorige 24 uur
function flow(B,veld='d',sp='zs'){const T=B.map(b=>b.t),C=new Float64Array(B.length+1);B.forEach((b,i)=>C[i+1]=C[i]+b[veld]);const vind=t=>{let a=0,z=T.length;while(a<z){const m=a+z>>1;T[m]<t?a=m+1:z=m}return a};
 return (t,van,tot)=>{const i=vind(t),a=vind(t+van*MIN),z=vind(t+tot*MIN);if(i<300||z<=a||i>=B.length||B[i].t-t>30*MIN)return null;const sd=B[Math.min(i,a)]?.[sp]||B[i][sp];return sd>0?(C[z]-C[a])/(sd*Math.sqrt(z-a)):null}}
const st=x=>{const n=x.length;if(n<3)return {n,m:0,t:0};const m=x.reduce((a,b)=>a+b,0)/n,s=Math.sqrt(x.reduce((a,b)=>a+(b-m)**2,0)/(n-1));return {n,m,t:m/(s/Math.sqrt(n)||1)}};
module.exports={trades,flow,st};
if(require.main===module){const [deel,van,tot,cost='high',mk='BTC',bron='oud',koers]=process.argv.slice(2),L=trades(deel,+van,+tot,cost,bron),B=laad(mk).B;if(koers){let q=0;const A=[];B.forEach((b,i)=>{b.p=i?b.c-B[i-1].c:0;A.push(b.p*b.p);q+=A[i]-(i>=288?A[i-288]:0);b.ps=Math.sqrt(Math.max(q,0)/Math.min(i+1,288))})}const f=koers?flow(B,'p','ps'):flow(B),V={'1u ervoor':[-60,0],'4u ervoor':[-240,0],'24u ervoor':[-1440,0],'instapkwartier':[0,15],'kwartier erna':[15,30],'uur erna':[15,75]};
 const rij=a=>{const s=st(a.map(x=>x.R));return `n ${String(s.n).padStart(4)} ${s.m.toFixed(3).padStart(7)}R t ${s.t.toFixed(1).padStart(5)}`};console.log(deel,mk,bron,cost,van+'-'+tot,koers?'KOERS':'ORDERFLOW','alle',rij(L));
 for(const [k,[a,b]] of Object.entries(V)){const Q=L.map(x=>({...x,z:f(x.t,a,b)*x.d})).filter(x=>Number.isFinite(x.z)&&x.z!==0);if(Q.length<30)continue;const s=[...Q].sort((x,y)=>x.z-y.z),t1=s[Math.floor(s.length/3)].z,t2=s[Math.floor(s.length*2/3)].z;
  // correlatie tussen z en R (rang)
  const rang=(A,h)=>{const i=A.map((x,j)=>j).sort((p,q)=>h(A[p])-h(A[q])),r=[];i.forEach((j,k)=>r[j]=k);return r},ra=rang(Q,x=>x.z),rb=rang(Q,x=>x.R),m=(Q.length-1)/2;let c=0,v=0;for(let i=0;i<Q.length;i++){c+=(ra[i]-m)*(rb[i]-m);v+=(ra[i]-m)**2}
  console.log(' ',k.padEnd(15),'tegen',rij(Q.filter(x=>x.z<0)),'| mee',rij(Q.filter(x=>x.z>0)),'|| laag',rij(Q.filter(x=>x.z<t1)),'| midden',rij(Q.filter(x=>x.z>=t1&&x.z<t2)),'| hoog',rij(Q.filter(x=>x.z>=t2)),'| rang-corr',(c/v).toFixed(3),'t',(c/v*Math.sqrt(Q.length)).toFixed(1))}}
