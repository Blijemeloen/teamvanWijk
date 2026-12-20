const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);const L={};
for(const [N,thr] of [[120,2],[120,0],[60,5],[90,2]])L[`A N${N} d${thr}`]=()=>gptA({M,N,thr});
for(const tw of [.5,.7,1])for(const aw of [.5,.8,1])L[`L48×${tw} + A×${aw}`]=()=>combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),tw),wrap(gptA({M,N:120,thr:2}),aw)]);
for(const k in L)for(const cost of ['real','high']){if(j++%np!==part)continue;const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:L[k](),w:1}]);const R=A.evalP({r:.8,cost,floor:92.5,maxU:.3},undefined,endT);console.log(minOk(R),`${k} ${cost}`.padEnd(26),fmt(R),'|',Object.values(R).map(v=>JSON.stringify(v.why)).join(' '))}
