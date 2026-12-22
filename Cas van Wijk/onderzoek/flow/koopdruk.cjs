// Ronde 105 K: netto koopdruk (agressieve koop - verkoop, Binance futures, flow/klines.py) vóór een trendinstap op crypto.
// z = som van de delta over de laatste u uur / (spreiding per balk van de 24 uur daarvóór × wortel aantal balken). Alleen balken die dicht zijn vóór de instap.
// node flow/koopdruk.cjs <munt> [uren=4] [grens=0.9] [kosten=high] ; TVW_FLOW = map met <munt>_M5.csv
const fs=require('fs');const HR=36e5,MIN5=3e5;
function reeks(n){const T=[],D=[];for(const l of fs.readFileSync(process.env.TVW_FLOW+'/'+n+'_M5.csv','latin1').split('\n')){if(!l)continue;const x=l.split(',');T.push(+x[0]);D.push(2*x[6]-x[5])}
 const N=T.length,C=new Float64Array(N+1),Q=new Float64Array(N+1);for(let i=0;i<N;i++){C[i+1]=C[i]+D[i];Q[i+1]=Q[i]+D[i]*D[i]}const vind=t=>{let a=0,z=N;while(a<z){const m=a+z>>1;T[m]<t?a=m+1:z=m}return a};
 // t = moment van de instap (UTC): balken met opening in [t-u uur, t)
 return (t,u=4)=>{const z=vind(t),a=vind(t-u*HR),w=Math.min(a,z);if(w<288||z<=a||t-T[z-1]>6*MIN5)return NaN;const m=(C[w]-C[w-288])/288,sd=Math.sqrt(Math.max((Q[w]-Q[w-288])/288-m*m,0));return sd>0?(C[z]-C[a])/(sd*Math.sqrt(z-a)):NaN}}
// meta <uit.json> <uren> <grens> <spotmap>: risicofactor 0 voor de BTC-trend van 1.3 (optie meta in o2/p38.cjs) zolang de koopdruk onder de grens ligt; t/m 2 jan 2020 spot, daarna futures. Sleutel = H1-balk in servertijd.
module.exports={reeks};
if(require.main===module&&process.argv[2]==='meta'){const [uit,u,g,spot]=process.argv.slice(3),{us}=require('./flow.cjs'),zf=reeks('BTC'),hier=process.env.TVW_FLOW;process.env.TVW_FLOW=spot;const zs=reeks('BTC');process.env.TVW_FLOW=hier;const o={};for(let t=Date.UTC(2017,8,1);t<Date.UTC(2026,11,1);t+=HR){const z=(t<Date.UTC(2020,0,3)?zs:zf)(t,+u);if(z<+g)o['B|1|'+(t+us(t)*HR-HR)]=0}fs.writeFileSync(uit,JSON.stringify(o));console.log('uren geblokkeerd',Object.keys(o).length);process.exit()}
if(require.main===module){const {donH}=require('../o2/stratH.cjs'),{api,phase}=require('../o2/engP.cjs'),{markt}=require('./massa.cjs'),{U}=require('../o2/stratG.cjs'),{st}=require('./instap.cjs');
 const [n,u=4,grens=.9,cost='high']=process.argv.slice(2),g=markt(n),z=reeks(n),L=[];const P=api([{name:n,H:g.H(),M:g.M(),cfg:g,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}]).P;
 phase(P,0,Date.UTC(2026,11,1),1e9,{r:1,cost,noLimit:true,book:{push(p){p.s0=p.sl;p.p0=p.e;L.push(p)}}});const A=L.filter(p=>p.close!=null).map(p=>({y:new Date(p.t).getUTCFullYear(),z:z(U(p.t),+u)*p.d,R:(p.u*(p.close-p.p0)*p.d+p.net)/(p.u*Math.abs(p.p0-p.s0))}));
 const r=(a,b)=>{const q=A.filter(x=>x.y>=a&&x.y<=b&&Number.isFinite(x.z)),o=st(q.filter(x=>x.z<+grens).map(x=>x.R)),h=st(q.filter(x=>x.z>=+grens).map(x=>x.R));return {o,h,v:h.m-o.m}},f=x=>(x>=0?'+':'')+x.toFixed(3);
 console.log(n.padEnd(4),[[2020,2022],[2023,2026],[2020,2026]].map(([a,b])=>{const q=r(a,b);return `${a}-${b} onder ${f(q.o.m)}R (${q.o.n}) boven ${f(q.h.m)}R (${q.h.n}) verschil ${f(q.v)}`}).join(' | '))}
