const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const endT=Date.UTC(2026,11,1);const XH=MK.XAU.H(),XM=MK.XAU.M();
const mk=[{name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}];
const A=api(mk);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:1,cost:'high',noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const d=[];for(let i=1;i<rec.length;i++){const [d0,r0]=rec[i-1],[,r1,wm]=rec[i];d.push({day:new Date(d0*864e5).toISOString().slice(0,10),wd:new Date(d0*864e5).getUTCDay(),dip:wm/r0-1,ret:r1/r0-1,gap:rec[i][0]-d0})}
d.sort((a,b)=>a.dip-b.dip);console.log(d.slice(0,10).map(x=>x.day+' wd'+x.wd+' dip '+(x.dip*100).toFixed(1)+' slot '+(x.ret*100).toFixed(1)+' gapdagen '+x.gap).join('\n'));
