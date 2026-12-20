// Ronde 17: funded-portefeuille (goud-trend + Azië A + BTC) als challenge-tactiek. args: r cap brake(0/1) cost r2
const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const [r,cap,br,cost,r2]=[+process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]||'high',+(process.argv[6]||0)];const endT=Date.UTC(2026,11,1);const XM=MK.XAU.M();
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}];
const A=api(mk);const o={r,cost};if(r2)o.r2=r2;if(cap)o.eqCap=cap;if(br)o.sz=({bal})=>bal<94?.1:bal<96?.25:bal<98?.4:bal<99.5?.7:1;
const t=Date.now();const R=A.evalP(o,undefined,endT);
console.log(`r${r} r2 ${r2||r} cap${cap} rem${br} ${cost} |`,Object.entries(R).map(([y,v])=>y+' '+v.ok+' '+JSON.stringify(v.why)).join(' | '),`(${((Date.now()-t)/1e3)|0}s)`);
