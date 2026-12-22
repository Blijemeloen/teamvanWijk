// Ronde 94: raster per soort regel. Gebruik: node scalp/raster.cjs <markt> <uitmap>. Kiest op 2023-2024 (high), toetst op 2025-2026.
const {market,run,stat}=require('./motor.cjs'),R=require('./regels.cjs'),fs=require('fs');// Ronde 97: node scalp/raster.cjs XAU <uitmap> oud <soort> kiest op 2007-2022 en toont 2023-2026 (map via TVW_OUD).
const [n,out,oud,alleen]=process.argv.slice(2),mk=market(n,oud==='oud'),X=n==='XAU';
const x=(...a)=>a.reduce((s,[k,v])=>s.flatMap(o=>v.map(z=>({...o,[k]:z}))),[{}]),F={};
F['Azie-uitbraak']=['box',x(['ab',[[180,480],[60,480],[60,600]]],['R',[2.5,4,undefined]],['be',[1.5,undefined]]).map(o=>({a:o.ab[0],b:o.ab[1],x:1260,R:o.R,be:o.be,...(X?{lo:.003,hi:.016}:{cap:.01})}))];
for(const [k,a] of [['Londen-30min',600],['COMEX-30min',920],['NewYork-30min',990]])F[k]=['box',x(['w',[15,30,60]],['R',[2.5,undefined]],['cap',[.004,.01]]).map(o=>({a,b:a+o.w,x:a===600?1260:1365,R:o.R,cap:o.cap}))];
F['Volatiliteit']=['volo',x(['m',[60,600,990]],['k',[.25,.4,.6]],['s',[.25,.5]])];
F['Ruiszone']=['noise',x(['mx',[[60,1365],[600,1260],[990,1375]]],['vm',[1,1.5]],['N',[14,60]]).map(o=>({m:o.mx[0],x:o.mx[1],vm:o.vm,N:o.N}))];
F['Donchian-M15']=['donch',x(['N',[20,40,96]],['s',[2,3]],['both',[true,false]])];
F['RSI-scalp']=['rsi',x(['f',[1,3]],['lo',[20,30]],['tp',[1,3]],['s',[2,4]],['h',[[1,23],[1,9]]],['tf',[0,1]]).map(o=>({...o,h0:o.h[0],h1:o.h[1]}))];
F['Bollinger-scalp']=['boll',x(['n',[20,60]],['k',[2,3]],['s',[2,4]],['h',[[1,9],[1,23]]]).map(o=>({...o,h0:o.h[0],h1:o.h[1]}))];
F['Eerste-halfuur']=['half',x(['mx',[[990,1380],[600,1140],[60,1380]]],['thr',[0,3]]).map(o=>({m:o.mx[0],x:o.mx[1],thr:o.thr}))];
F['Tijdvak']=['drift',x(['ab',[[1320,600],[60,600],[60,960],[960,1365]]],['d',[1,-1]]).map(o=>({a:o.ab[0],b:o.ab[1],d:o.d}))];
if(oud){const K=[...Array(16)].map((_,i)=>2007+i),N=[2023,2024,2025,2026],r3=v=>+v.toFixed(3);
 for(const [f,[r,G]] of Object.entries(F)){if(alleen&&!alleen.split(',').includes(f))continue;fs.writeFileSync(`${out}/o-${f}.jsonl`,G.map(g=>{const T=run(mk,R[r](mk,g),'high'),k=stat(T,K),t=stat(T,N),d=2*G.length;return JSON.stringify({f,g,n:k.n,m:r3(k.m),t:+k.t.toFixed(2),nn:t.n,nm:r3(t.m),nt:+t.t.toFixed(2),j:[...K,...N].map(y=>r3(stat(T,[y]).m))})}).join('\n')+'\n')}
 process.exit()}
const rows=[];let tot=0,pos=0;for(const [f,[r,G]] of Object.entries(F)){let best=null;for(const g of G){const o=R[r](mk,g),T=run(mk,o,'high'),a=stat(T,[2023,2024]);tot++;if(stat(T).m>0)pos++;if(a.n>=60&&(!best||a.t>best.a.t))best={g,o,T,a}}
 if(!best)continue;const T3=run(mk,best.o,'x3'),y=T=>[2023,2024,2025,2026].map(v=>stat(T,[v]).m),b=stat(best.T,[2025,2026]),b3=stat(T3,[2025,2026]),h=y(best.T),h3=y(T3);
 rows.push({markt:n,soort:f,inst:best.g,n:best.T.length,win:stat(best.T).win,kies:best.a,toets:b,toets3:b3,h,x3:h3,over:best.a.m>0&&h[2]>0&&h[3]>0&&h3[2]>0&&h3[3]>0});
 fs.writeFileSync(`${out}/t-${n}-${f}.json`,JSON.stringify({high:best.T,x3:T3}))}
fs.writeFileSync(`${out}/r-${n}.json`,JSON.stringify({n,tot,pos,rows}));
