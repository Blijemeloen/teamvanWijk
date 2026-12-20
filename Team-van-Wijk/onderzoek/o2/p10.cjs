const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{gpt}=require('./stratG.cjs');const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');
for(const cost of ['real','high']){const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:gpt({M}),w:1}]);const R=A.evalP({r:.8,cost,floor:92.5,maxU:.3},undefined,endT);console.log('G na DST-fix',cost,fmt(R))}
