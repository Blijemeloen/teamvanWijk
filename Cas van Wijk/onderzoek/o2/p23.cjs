const {MK}=require('./mkt.cjs'),{load}=require('./mt5.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const H=MK.XAU.H(),M15=MK.XAU.M(),M5=load('M5'),endT=Date.UTC(2026,11,1);const cost=process.argv[2];
const A=api([{name:'XAU',H,M:M5,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:M15,N:120,thr:2}),.8)]),w:1}]);
const R=A.evalP({r:.8,cost,floor:92.5,maxU:.3},undefined,endT);let ok=0,n=0;const why={};for(const y in R){ok+=R[y].ok;n+=61;for(const k in R[y].why)why[k]=(why[k]||0)+R[y].why[k]}
console.log(cost,'geslaagd',ok,'/',n,(ok/n*100).toFixed(0)+'%','| redenen',JSON.stringify(why));
