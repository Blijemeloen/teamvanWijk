const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);const [nm,r]=[process.argv[2],+process.argv[3]];
const S={L48:()=>donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false}),combi:()=>combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M,N:120,thr:2}),.8)])}[nm];
const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:S(),w:1}]);for(const cost of ['real','high']){const F=A.fundP({r,cost,brake:3,bf:.5},12,2023,2026,endT);console.log(nm,'r'+r,cost,'eruit',(F.out*100).toFixed(0)+'%','uitbetaald/mnd',F.pm.toFixed(2)+'%','n',F.n)}
