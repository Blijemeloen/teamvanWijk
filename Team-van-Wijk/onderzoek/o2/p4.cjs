// Ronde 8a: inzetregels tijdens de challenge (alleen XAU, engP = engM-gelijk)
const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH}=require('./stratH.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);
const S={b5:()=>donH({N:36,X:24,sk:4,U:4,step:.5,tf:0}),L48:()=>donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false})};
const SZ={
 none:null,
 // CPPI: risico ∝ ruimte tot dichtstbijzijnde grens (dag of max), vol bij ≥c%
 cppi3:z=>Math.max(.2,Math.min(1,Math.min(z.bal-90,z.bal-(z.ref-5))/3)),
 cppi5:z=>Math.max(.2,Math.min(1,Math.min(z.bal-90,z.bal-(z.ref-5))/5)),
 // dichtbij doel: kleiner (niet weggeven)
 near:z=>{const rem=z.target-(z.bal-100);return rem<2?.5:1},
 // achter op schema: groter (max 1,5×), voor: kleiner
 sched:z=>{const need=z.target-(z.bal-100),left=Math.max(5,z.left);return Math.max(.5,Math.min(1.5,need/left*20/z.target))},
 cppiN:z=>Math.max(.2,Math.min(1,Math.min(z.bal-90,z.bal-(z.ref-5))/4))*((z.target-(z.bal-100))<2?.6:1)};
const A={};for(const k in S)A[k]=api([{name:'XAU',H,M,cfg:MK.XAU,S:S[k](),w:1}]);
for(const k in S)for(const sz in SZ)for(const r of [.6,.9,1.2])for(const cost of ['real','high']){if(j++%np!==part)continue;
 const R=A[k].evalP({r,cost,sz:SZ[sz]},undefined,endT);console.log(minOk(R),`${k} ${sz} r${r} ${cost}`.padEnd(30),fmt(R))}
