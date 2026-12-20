// Ronde 7b: crypto op echte MT5-data (BTCUSD/ETHUSD broker), alleen en met goud.
const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH}=require('./stratH.cjs');const part=+process.argv[2],np=+process.argv[3];let j=0;
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const D={};for(const k of ['XAU','BTC5','ETH5'])D[k]={H:MK[k].H(),M:MK[k].M()};const endT=Date.UTC(2026,11,1);
const mk=(name,S,w)=>({name,...D[name],cfg:MK[name],S,w});const X5=()=>donH({N:36,X:24,sk:4,U:4,step:.5,tf:0});
const cr=(N,X,sk,both)=>()=>donH({N,X,sk,U:2,step:1,tf:0,both});
const sets=[];for(const [N,X,sk,both] of [[48,24,3,false],[48,24,2,false],[96,24,3,false],[96,48,3,false],[168,48,3,false],[48,24,3,true]]){
 sets.push([`crypto N${N} X${X} sk${sk} ${both?'beide':'long'} alleen`,()=>[mk('BTC5',cr(N,X,sk,both)(),1),mk('ETH5',cr(N,X,sk,both)(),1)]]);
 for(const w of [.3,.6])sets.push([`XAU#5 + crypto N${N} X${X} sk${sk} ${both?'beide':'long'} w${w}`,()=>[mk('XAU',X5(),1),mk('BTC5',cr(N,X,sk,both)(),w),mk('ETH5',cr(N,X,sk,both)(),w)]])}
for(const [nm,f] of sets)for(const r of [.6,.9])for(const cost of ['real','high']){if(j++%np!==part)continue;const A=api(f());const R=A.evalP({r,cost},undefined,endT);
 const F=A.fundP({r:.3,cost,brake:5,bf:.3},12,2023,2026,endT);
 console.log(minOk(R),`${nm} r${r} ${cost}`.padEnd(52),fmt(R),'| funded r.3 uit',(F.out*100).toFixed(0)+'%','pm',F.pm.toFixed(2)+'%')}
