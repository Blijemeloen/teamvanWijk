// Ronde 94: nachtregel goud in detail (buren, kosten, bp) en de val van een hoog winstpercentage.
const {market,run,stat}=require('./motor.cjs'),R=require('./regels.cjs'),mk=market('XAU'),Y=[2023,2024,2025,2026],f=(T,k)=>Y.map(y=>{const x=T.filter(q=>new Date(q.t).getUTCFullYear()===y);const m=x.reduce((s,q)=>s+q[k],0)/x.length;return (m>=0?'+':'')+m.toFixed(k==='bp'?1:3)}).join('/');
console.log('nacht kopen: gemiddeld bp per nacht na alle kosten incl. nachtrente');
for(const [a,b] of [[1260,600],[1320,480],[1320,540],[1320,600],[1320,660],[1365,600],[60,480],[60,600],[1320,120]])console.log(`${a/60}u-${b/60}u`.padEnd(10),['real','high','x3'].map(c=>{const T=run(mk,R.drift(mk,{a,b}),c);return c+' '+f(T,'bp')+' t'+stat(T).t.toFixed(1)}).join(' | '));
const T0=run(mk,R.drift(mk,{a:600,b:1320}),'high');console.log('ter vergelijking overdag 10u-22u  ',f(T0,'bp'));
console.log('\nhoog winstpercentage: elke dag om 10u en 16u in de richting van de laatste 24 uur, stop 1%');
for(const tp of [.0005,.001,.0015,.003,.01,.03]){const o=[];for(const D of mk.days){if(D.wd%6===0)continue;for(const m of [600,960]){let i=D.i0;while(i<=D.i1&&mk.B[i].m<m)i++;if(i>D.i1||i<300)continue;const p=mk.B[i-1].c,d=p>mk.B[i-277].c?1:-1;o.push({i,type:'mkt',d,sl:p*(1-d*.01),tp:p*(1+d*tp),iEnd:i+2000})}}
 const T=run(mk,o,'high'),s=stat(T);console.log(`doel ${(tp*100).toFixed(2)}%`.padEnd(12),`${(s.win*100).toFixed(0)}% wint`.padEnd(10),`${T.length} trades, samen ${T.reduce((a,q)=>a+q.R,0).toFixed(0)}R`,'per jaar R/trade',f(T,'R'))}
