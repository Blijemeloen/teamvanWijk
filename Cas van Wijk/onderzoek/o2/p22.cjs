const {MK}=require('./mkt.cjs'),{load}=require('./mt5.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const [cost,what]=[process.argv[2],process.argv[3]];
const H=MK.XAU.H(),M15=MK.XAU.M(),M5=load('M5'),endT=Date.UTC(2026,11,1);
const S=what==='combi'?combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:M15,N:120,thr:2}),.8)]):gptA({M:M15,N:120,thr:2});
const A=api([{name:'XAU',H,M:M5,cfg:MK.XAU,S,w:1}]);console.log(what,cost,'M5-uitvoering challenge',fmt(A.evalP({r:.8,cost,floor:92.5,maxU:.3},undefined,endT)));
const F=A.fundP({r:.4,cost,brake:3,bf:.5},12,2023,2026,endT);console.log('  funded r.4 eruit',(F.out*100).toFixed(0)+'%',F.pm.toFixed(2)+'%/mnd');
