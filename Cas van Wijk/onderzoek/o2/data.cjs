// Bouwt goud-dagbalken (servertijd UTC+2) vanaf 2022 voor onderzoek 2023+.
// Bron A: echte H1 (fz_XAU_1h_data.csv) t/m 2025-06-05. Bron B: GLD-dag-OHLC × (AV-goudprijs/GLD), t/m 2026-08-28.
// Bron C: alleen AV-slotprijs t/m 2026-12-18 (geen high/low; alleen indicatief).
const fs=require('fs'),P=require('./paden.cjs').DATA;
const DAY=864e5;
function h1(){const L=fs.readFileSync(P+'fz_XAU_1h_data.csv','utf8').trim().split('\n').slice(1);const out=[];
 for(const l of L){const [d,o,h,lo,c]=l.split(';');const t=Date.UTC(+d.slice(0,4),+d.slice(5,7)-1,+d.slice(8,10),+d.slice(11,13));if(t<Date.UTC(2021,6,1))continue;out.push({t,o:+o,h:+h,l:+lo,c:+c})}return out}
function build(){const H=h1(),days=new Map();
 for(const b of H){const k=Math.floor(b.t/DAY);let d=days.get(k);if(!d){d={k,o:b.o,h:b.h,l:b.l,c:b.c,n:0,src:'H1'};days.set(k,d)}d.h=Math.max(d.h,b.h);d.l=Math.min(d.l,b.l);d.c=b.c;d.n++}
 let D=[...days.values()].filter(d=>d.n>=6).sort((a,b)=>a.k-b.k);const lastH1=D.at(-1).k;
 const av={};for(const l of fs.readFileSync(P+'av/xau_daily.csv','utf8').trim().split('\n').slice(1)){const [d,p]=l.split(',');av[Date.UTC(+d.slice(0,4),+d.slice(5,7)-1,+d.slice(8,10))/DAY]=+p}
 const g=fs.readFileSync(P+'gld/GLD.csv','utf8').trim().split('\n').slice(1).map(l=>{const x=l.split(',');return {k:Date.UTC(+x[0].slice(0,4),+x[0].slice(5,7)-1,+x[0].slice(8,10))/DAY,c:+x[2],h:+x[3],l:+x[4],o:+x[5]}});
 const ratio=[];let prev=D.at(-1).c;const proxy=[];
 for(const x of g){if(av[x.k])ratio.push(av[x.k]/x.c);if(ratio.length>20)ratio.shift();if(!ratio.length)continue;const r=ratio.slice().sort((a,b)=>a-b)[ratio.length>>1];
  const c=x.c*r,h=Math.max(x.h*r,prev),l=Math.min(x.l*r,prev);proxy.push({k:x.k,o:prev,h,l,c,src:'GLD'});prev=c}
 const closeOnly=[];const lastG=g.at(-1).k;for(const k of Object.keys(av).map(Number).sort((a,b)=>a-b)){if(k<=lastG)continue;const dow=new Date(k*DAY).getUTCDay();if(dow==0||dow==6)continue;closeOnly.push({k,o:prev,h:Math.max(prev,av[k]),l:Math.min(prev,av[k]),c:av[k],src:'AV'});prev=av[k]}
 return {D,proxy,closeOnly,lastH1}}
module.exports={build,DAY,h1};
if(require.main===module){const {D,proxy,closeOnly,lastH1}=build();const iso=k=>new Date(k*DAY).toISOString().slice(0,10);
 console.log('H1-dagen',D.length,iso(D[0].k),'→',iso(lastH1),'| GLD-proxy',proxy.length,iso(proxy[0].k),'→',iso(proxy.at(-1).k),'| alleen slot',closeOnly.length,'→',iso(closeOnly.at(-1)?.k));
 // kalibratie: proxy vs echt in overlap 2023-01..2025-06
 const g=fs.readFileSync(P+'gld/GLD.csv','utf8').trim().split('\n').slice(1).map(l=>{const x=l.split(',');return {k:Date.UTC(+x[0].slice(0,4),+x[0].slice(5,7)-1,+x[0].slice(8,10))/DAY,c:+x[2],h:+x[3],l:+x[4]}});
 const real=new Map(D.map(d=>[d.k,d]));let sR=0,sP=0,n=0,upMiss=[],dnMiss=[];
 for(let i=1;i<g.length;i++){const x=g[i],d=real.get(x.k),pd=real.get(g[i-1].k);if(!d||!pd||x.k<Date.UTC(2023,0,1)/DAY)continue;const r=d.c/x.c;
  const h=Math.max(x.h*r,pd.c),l=Math.min(x.l*r,pd.c);sR+=(d.h-d.l)/d.c;sP+=(h-l)/d.c;n++;upMiss.push((d.h-h)/d.c);dnMiss.push((l-d.l)/d.c)}
 const q=(a,p)=>{a=a.slice().sort((x,y)=>x-y);return a[Math.floor(p*(a.length-1))]};
 console.log('overlap dagen',n,'gem. echte range',(sR/n*100).toFixed(2)+'%','proxy',(sP/n*100).toFixed(2)+'%','| high gemist p50/p90',(q(upMiss,.5)*100).toFixed(2),(q(upMiss,.9)*100).toFixed(2),'% | low gemist p50/p90',(q(dnMiss,.5)*100).toFixed(2),(q(dnMiss,.9)*100).toFixed(2)+'%');}
