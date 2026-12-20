// Ronde 21: dag-trend per dagmarkt los (r0,7, hoog, zonder limiet). args: N X sk U both(0/1)
const {MKD}=require('./mktD.cjs'),{api,phase}=require('./engP.cjs'),{donH}=require('./stratH.cjs');
const [N,X,sk,U,both]=process.argv.slice(2).map(Number);const endT=Date.UTC(2026,7,28);const rows=[];
for(const s of Object.keys(MKD)){const H=MKD[s].H();const A=api([{name:s,H,M:H,cfg:MKD[s],S:donH({N,X,sk,U,step:1,an:20,tf:0,both:!!both}),w:1}]);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;
 const o={r:.7,cost:'high',noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);const m={};let prev=null;for(const [d,ref] of o.rec){const dt=new Date(d*864e5),y=dt.getUTCFullYear(),q=y+(y===2026&&dt.getUTCMonth()>=2&&dt.getUTCMonth()<=6?'mj':'');if(prev!=null)m[q]=(m[q]||0)+(ref/prev-1)*100;prev=ref}
 rows.push(s.padEnd(7)+['2023','2024','2025','2026','2026mj'].map(k=>(m[k]||0).toFixed(1).padStart(7)).join(''))}
console.log(`N${N} X${X} sk${sk} U${U} both${both}   2023   2024   2025  2026* mrt-jul26`);rows.forEach(r=>console.log(r));
