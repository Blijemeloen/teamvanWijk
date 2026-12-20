// Ronde 20: maandrendement per onderdeel (r0,7, hoge kosten, zonder limiet), 2023-2026.
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const endT=Date.UTC(2026,11,1),XM=MK.XAU.M();const sets={
 trend:[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),w:1}],
 azie:[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:wrap(gptA({M:XM,N:120,thr:2}),.8),w:1}],
 btc:[{name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}]};
const out={};for(const [k,mk] of Object.entries(sets)){const A=api(mk);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:.7,cost:'high',noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);
 const m={};let prev=null;for(const [d,ref] of o.rec){const dt=new Date(d*864e5),key=dt.getUTCFullYear()+'-'+String(dt.getUTCMonth()+1).padStart(2,'0');if(prev!=null){m[key]=(m[key]||0)+(ref/prev-1)*100}prev=ref}out[k]=m}
const keys=Object.keys(out.trend).filter(x=>x>='2025-07');console.log('maand    trend  azie   btc   som');for(const k of keys){const v=['trend','azie','btc'].map(x=>out[x][k]||0);console.log(k,v.map(x=>x.toFixed(1).padStart(6)).join(''),(v[0]+v[1]+v[2]).toFixed(1).padStart(6))}
for(const y of [2023,2024,2025,2026]){const v=['trend','azie','btc'].map(x=>Object.entries(out[x]).filter(([k])=>k.startsWith(y)).reduce((s,[,q])=>s+q,0));console.log(y,'jaar',v.map(x=>x.toFixed(1).padStart(6)).join(''))}
