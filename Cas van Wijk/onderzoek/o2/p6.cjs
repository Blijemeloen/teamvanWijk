const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH}=require('./stratH.cjs'),{gate,sqz}=require('./stratN.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);const L={};
const b5=()=>donH({N:36,X:24,sk:4,U:4,step:.5,tf:0}),l48=()=>donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false});
for(const [bn,bf] of [['b5',b5],['l48',l48]]){for(const lo of [0,.8,1,1.2])for(const hi of [1,1.3,9])if(hi>lo)L[`gate ${bn} vol ${lo}-${hi}`]=()=>gate(bf(),{lo,hi});
 for(const dm of [20,60,120])L[`gate ${bn} mom${dm}`]=()=>gate(bf(),{dm})}
for(const N of [12,24])for(const X of [12,24])for(const sk of [2,3])for(const q of [.1,.2])for(const both of [true,false])L[`sqz N${N} X${X} sk${sk} q${q} ${both?'beide':'long'}`]=()=>sqz({N,X,sk,q,L:500,arm:6,both});
for(const k in L)for(const cost of ['real','high']){if(j++%np!==part)continue;const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:L[k](),w:1}]);const R=A.evalP({r:.9,cost},undefined,endT);console.log(minOk(R),`${k} ${cost}`.padEnd(40),fmt(R))}
