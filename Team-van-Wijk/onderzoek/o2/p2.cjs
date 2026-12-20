const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH}=require('./stratH.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const D={XAU:{H:MK.XAU.H(),M:MK.XAU.M()},BTC:{H:MK.BTC.H(),M:MK.BTC.M()},ETH:{H:MK.ETH.H(),M:MK.ETH.M()}};const endT=Date.UTC(2026,11,1);
const mk=(name,S,w)=>({name,...D[name],cfg:MK[name],S,w});
for(const cN of [48,96,168])for(const cX of [24,48])for(const csk of [2,3])for(const cboth of [false,true])for(const cw of [.3,.6])for(const r of [.6,.9]){if(j++%np!==part)continue;
 const cr=()=>donH({N:cN,X:cX,sk:csk,U:2,step:1,tf:0,both:cboth});const A=api([mk('XAU',donH({N:36,X:24,sk:4,U:4,step:.5,tf:0}),1),mk('BTC',cr(),cw),mk('ETH',cr(),cw)]);
 const R=A.evalP({r,cost:'high'},undefined,endT);console.log(minOk(R),`crypto N${cN} X${cX} sk${csk} ${cboth?'beide':'long'} w${cw} r${r}`.padEnd(40),fmt(R))}
