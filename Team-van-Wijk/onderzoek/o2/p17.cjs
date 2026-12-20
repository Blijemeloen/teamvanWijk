const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);const r=+process.argv[2],cost=process.argv[3];
const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M,N:+process.argv[4],thr:+process.argv[5]}),.8)]),w:1}]);
const out=[];for(const y of [2023,2024,2025]){const F=A.fundP({r,cost,brake:3,bf:.5},12,y,y+1,endT);out.push(`${y}: eruit ${(F.out*100).toFixed(0)}% ${F.pm.toFixed(2)}%/mnd`)}
const F=A.fundP({r,cost,brake:3,bf:.5},12,2023,2026,endT);console.log('N'+process.argv[4],'d'+process.argv[5],'r'+r,cost,'| totaal eruit',(F.out*100).toFixed(0)+'%',F.pm.toFixed(2)+'%/mnd |',out.join(' | '))
