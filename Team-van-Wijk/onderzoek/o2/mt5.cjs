// Echte MT5-export (servertijd) XAUUSD 2023-01-03 t/m 2026-12-18: H1, M30, M15. Spread in punten (0,01).
const fs=require('fs'),{DATA,mt5File}=require('./paden.cjs');const P=tf=>mt5File(tf==='M5'?'XAUUSD+_M5_':'XAUUSD__'+tf+'_');
function load(tf){return fs.readFileSync(P(tf),'utf8').trim().split(/\r?\n/).slice(1).map(l=>{const x=l.split('\t');const [Y,M,D]=x[0].split('.').map(Number),[h,m]=x[1].split(':').map(Number);return {t:Date.UTC(Y,M-1,D,h,m),o:+x[2],h:+x[3],l:+x[4],c:+x[5],v:+x[6],sp:+x[8]}})}
module.exports={load};
if(require.main===module){const DAY=864e5,HR=36e5;
 for(const tf of ['H1','M30','M15']){const B=load(tf);const step={H1:HR,M30:HR/2,M15:HR/4}[tf];let bad=0,gaps=[];for(let i=1;i<B.length;i++){const b=B[i];if(!(b.h>=Math.max(b.o,b.c)&&b.l<=Math.min(b.o,b.c)))bad++;const g=b.t-B[i-1].t;if(g>step&&g<2*DAY&&new Date(B[i-1].t).getUTCDay()!==5)gaps.push([new Date(B[i-1].t).toISOString().slice(0,16),g/HR])}
  const perY={};for(const b of B){const y=new Date(b.t).getUTCFullYear();perY[y]=(perY[y]||0)+1}const big=gaps.filter(g=>g[1]>=3);
  console.log(tf,'balken',B.length,JSON.stringify(perY),'| OHLC-fouten',bad,'| gaten binnen de week',gaps.length,'waarvan ≥3 uur',big.length,big.slice(0,6).map(g=>g[0]+'('+g[1].toFixed(1)+'u)').join(' '))}
 // vergelijking H1 met oude echte XAU-reeks (t/m 2025-06) en spread
 const B=load('H1'),{xau}=require('./paxg.cjs');const old=new Map(xau().map(b=>[b.t,b]));const d=[];for(const sh of [-1,0,1]){let n=0,s=0;for(const b of B){const o=old.get(b.t+sh*HR);if(o){n++;s+=Math.abs(o.c-b.c)/b.c}}console.log('oude reeks, verschuiving',sh,'u: overlap',n,'gem. |verschil slot|',(s/n*1e4).toFixed(2),'bp')}
 const sp=B.map(b=>b.sp/100/b.c*1e4).sort((a,b)=>a-b);console.log('spread (bp van prijs) p50',sp[sp.length>>1].toFixed(2),'p90',sp[Math.floor(sp.length*.9)].toFixed(2),'| in $ p50',(B.map(b=>b.sp/100).sort((a,b)=>a-b)[B.length>>1]).toFixed(2));
 const av={};for(const l of fs.readFileSync(DATA+'av/xau_daily.csv','utf8').trim().split('\n').slice(1)){const [dd,p]=l.split(',');av[dd]=+p}
 let n=0,s=0;const lastByDay={};for(const b of B)lastByDay[new Date(b.t).toISOString().slice(0,10)]=b.c;for(const [k,v] of Object.entries(lastByDay))if(av[k]){n++;s+=Math.abs(av[k]-v)/v}console.log('t.o.v. Alpha Vantage dagprijs: dagen',n,'gem. verschil',(s/n*100).toFixed(2)+'%')}
