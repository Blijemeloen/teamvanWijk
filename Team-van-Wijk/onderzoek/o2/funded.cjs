// Funded-account na de challenge met regel #5: 5% dagverlies, 10% max (statisch), geen doel. Kans op uitval binnen 6/9/12 maanden. Starts elke week.
const {S}=require('./all.cjs'),{phase}=require('./engH.cjs'),{donH}=require('./stratH.cjs');const DAY=864e5;
const s=S(),B=s.H;const St=donH({N:36,X:24,sk:4,U:4,step:.5,tf:0});const ctx=St.init(B);
for(const cost of ['base','high'])for(const payout of [false,true]){const res={};
 for(const y of [2023,2024,2025])for(let t0=Date.UTC(y,0,1);t0<Date.UTC(y+1,0,1);t0+=7*DAY){const i0=B.findIndex(b=>b.t>=t0);
  for(const m of [6,9,12]){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>B.at(-1).t)continue;const o={r:.9,cost,payout};const r=phase(B,St,ctx,i0,tEnd,1e9,o);
   const k=y+'|'+m;(res[k]=res[k]||{n:0,out:0,paid:0});res[k].n++;if(r.res===-1)res[k].out++;res[k].paid+=(o._paid||0)}}
 console.log(`\nkosten ${cost}, ${payout?'uitbetalen elke 14 dagen':'geen uitbetaling'}`);
 for(const m of [6,9,12]){const row=[2023,2024,2025].map(y=>{const x=res[y+'|'+m];return x?`${y}: ${(x.out/x.n*100).toFixed(0)}% (n${x.n})${payout?' uitb '+(x.paid/x.n).toFixed(1)+'%':''}`:`${y}: -`});
  const all=[2023,2024,2025].map(y=>res[y+'|'+m]).filter(Boolean);const N=all.reduce((a,x)=>a+x.n,0),O=all.reduce((a,x)=>a+x.out,0);console.log(`${m} mnd: totaal ${(O/N*100).toFixed(0)}% |`,row.join(' | '))}}
