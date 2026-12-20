const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gpt}=require('./stratG.cjs'),{wrap}=require('./cand2.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);const L={};
for(const tw of [1])for(const gw of [.2,.35,.5])L[`L48×${tw} + G×${gw}`]=()=>combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),tw),wrap(gpt({M}),gw)]);
L['L48 alleen']=()=>donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false});
for(const k in L)for(const cost of ['real','high']){if(j++%np!==part)continue;const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:L[k](),w:1}]);const R=A.evalP({r:.8,cost,floor:92.5,maxU:.3},undefined,endT);console.log(minOk(R),`${k} ${cost}`.padEnd(24),fmt(R))}
