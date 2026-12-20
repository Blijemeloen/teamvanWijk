// Ronde 7: goud + BTC + ETH, H1-trend per markt (zelfde regelvorm), gezamenlijk account
const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH}=require('./stratH.cjs');
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const mk=(name,S,w)=>({name,H:MK[name].H(),M:MK[name].M(),cfg:MK[name],S,w});
const sets={
 'XAU alleen':()=>[mk('XAU',donH({N:36,X:24,sk:4,U:4,step:.5,tf:0}),1)],
 'BTC+ETH':()=>[mk('BTC',donH({N:96,X:48,sk:3,U:1,step:1,tf:0,both:false}),1),mk('ETH',donH({N:96,X:48,sk:3,U:1,step:1,tf:0,both:false}),1)],
 'XAU+BTC+ETH':()=>[mk('XAU',donH({N:36,X:24,sk:4,U:4,step:.5,tf:0}),1),mk('BTC',donH({N:96,X:48,sk:3,U:1,step:1,tf:0,both:false}),1),mk('ETH',donH({N:96,X:48,sk:3,U:1,step:1,tf:0,both:false}),1)]};
const endT=Date.UTC(2026,11,1);
for(const [n,f] of Object.entries(sets)){const A=api(f());for(const cost of ['real','high']){const R=A.evalP({r:.9,cost},undefined,endT);console.log(n.padEnd(14),cost,'challenge',minOk(R),fmt(R));
 for(const r of [.3,.45]){const x=A.fundP({r,brake:5,bf:.3,cost},12,2023,2026,endT);console.log('   funded r'+r,'eruit',(x.out*100).toFixed(0)+'%',x.pm.toFixed(2)+'%/mnd')}}}
