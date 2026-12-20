// Ronde 12b: alles op M5-uitvoering. A5 (adaptief, M5-instap) apart en met L48.
const {MK}=require('./mkt.cjs'),{load}=require('./mt5.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA5}=require('./stratA5.cjs'),{wrap}=require('./cand2.cjs');
const part=+process.argv[2],np=+process.argv[3];let j=0;const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const H=MK.XAU.H(),M5=load('M5'),endT=Date.UTC(2026,11,1);const L={};
L['L48 alleen (M5)']=()=>donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false});
L['G mee (M5)']=()=>gptA5({M5,fixed:1});
for(const [N,thr] of [[120,2],[60,5],[120,0]])L[`A5 N${N} d${thr}`]=()=>gptA5({M5,N,thr});
for(const tw of [.7,1])for(const aw of [.5,.8])L[`L48×${tw} + A5×${aw}`]=()=>combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),tw),wrap(gptA5({M5,N:120,thr:2}),aw)]);
for(const k in L)for(const cost of ['real','high']){if(j++%np!==part)continue;const A=api([{name:'XAU',H,M:M5,cfg:MK.XAU,S:L[k](),w:1}]);const R=A.evalP({r:.8,cost,floor:92.5,maxU:.3},undefined,endT);console.log(minOk(R),`${k} ${cost}`.padEnd(26),fmt(R))}
