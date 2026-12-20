// Funded-rooster: risico, eenheden, dagbewaking, rem; 1 jaar, elke week een start 2023-2025, uitbetalen elke 14 dagen
const {S}=require('./all.cjs'),{phase}=require('./engH.cjs'),{donH}=require('./stratH.cjs');const DAY=864e5;const s=S(),B=s.H;
function fund(St,o,m=12){const ctx=St.init(B);let n=0,out=0,paid=0;for(let t0=Date.UTC(2023,0,1);t0<Date.UTC(2026,0,1);t0+=7*DAY){const tEnd=t0+Math.round(m*30.44)*DAY;if(tEnd>B.at(-1).t)continue;const i0=B.findIndex(b=>b.t>=t0);const oo={...o,payout:true};const x=phase(B,St,ctx,i0,tEnd,1e9,oo);n++;if(x.res===-1)out++;paid+=oo._paid||0}return {out:out/n,pm:paid/n/m}}
module.exports={fund};
if(require.main===module){const part=+process.argv[2],np=+process.argv[3];let j=0;const rows=[];
 for(const [U,r] of [[2,.3],[2,.45],[3,.45],[4,.45],[4,.6],[4,.9]])for(const dg of [0,2,3])for(const [brake,bf] of [[0,1],[3,.5],[5,.3]]){if(j++%np!==part)continue;const o={r,dg:dg||undefined,brake,bf,cost:'high'};const x=fund(donH({N:36,X:24,sk:4,U,step:.5,tf:0}),o);rows.push(`${U}x${r} dg${dg} rem${brake}/${bf} | eruit ${(x.out*100).toFixed(0)}% | ${x.pm.toFixed(2)}%/mnd`)}
 rows.forEach(r=>console.log(r))}
