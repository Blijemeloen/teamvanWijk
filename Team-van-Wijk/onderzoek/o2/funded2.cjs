const {S}=require('./all.cjs'),{phase}=require('./engH.cjs'),{donH}=require('./stratH.cjs');const DAY=864e5;const s=S(),B=s.H;
for(const cost of ['base','high','x3'])for(const [U,r] of [[4,.9],[4,.45],[2,.45],[2,.3],[1,.3]]){const St=donH({N:36,X:24,sk:4,U,step:.5,tf:0});const ctx=St.init(B);const row=[];
 for(const m of [6,9,12]){let n=0,out=0,paid=0;for(let t0=Date.UTC(2023,0,1);t0<Date.UTC(2026,0,1);t0+=7*DAY){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>B.at(-1).t)continue;const i0=B.findIndex(b=>b.t>=t0);const o={r,payout:true,cost};const x=phase(B,St,ctx,i0,tEnd,1e9,o);n++;if(x.res===-1)out++;paid+=o._paid||0}
  row.push(m+'m '+(out/n*100).toFixed(0)+'% '+(paid/n/m).toFixed(2))}console.log(cost.padEnd(4),U+'x'+r,'|',row.join(' | '))}
// per startjaar voor 2x0,3: uitbetaald per maand over 12 maanden
for(const cost of ['base','high','x3']){const St=donH({N:36,X:24,sk:4,U:2,step:.5,tf:0});const ctx=St.init(B);const row=[];
 for(const y of [2023,2024,2025]){let n=0,out=0,paid=0,neg=0;for(let t0=Date.UTC(y,0,1);t0<Date.UTC(y+1,0,1);t0+=7*DAY){const tEnd=t0+365*DAY;if(tEnd>B.at(-1).t)continue;const i0=B.findIndex(b=>b.t>=t0);const o={r:.3,payout:true,cost};const x=phase(B,St,ctx,i0,tEnd,1e9,o);n++;if(x.res===-1)out++;paid+=o._paid||0;if((o._paid||0)<=0)neg++}
  row.push(`${y}: ${(paid/n/12).toFixed(2)}%/mnd, eruit ${(out/n*100).toFixed(0)}%, jaar zonder uitbetaling ${(neg/n*100).toFixed(0)}%`)}console.log('2x0,3 per startjaar',cost,'|',row.join(' | '))}
