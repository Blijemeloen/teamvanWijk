// Ronde 18: bootstrap van de challenge-stand (tactiek 1.1). Dagreeks uit de motor op r1 (plafond cap/r), daarna geschaald met r × rem. args: r cost cap
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const r=+process.argv[2],cost=process.argv[3]||"high",cap=+(process.argv[4]??4.5),HZ=+(process.argv[5]||365),EF=+(process.env.EF||0),EG=+(process.env.EG||.5);const endT=Date.UTC(2026,11,1);const XM=MK.XAU.M();
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}];
const A=api(mk);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:1,cost,noLimit:true,rec:[]};if(cap)o.eqCap=cap/r;phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const days=[];for(let i=1;i<rec.length;i++){const [d0,r0]=rec[i-1],[d1,r1,wm]=rec[i];if(new Date(d0*864e5).getUTCDay()%6===0&&r1===r0)continue;days.push({ret:r1/r0-1,dip:Math.min(0,wm/r0-1),cal:d1-d0})}
const rule=b=>b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1;const res=[];
for(const [seed,BL] of [[7,20],[23,10],[23,40]]){let sd=seed;const rnd=()=>{sd=(sd+0x6D2B79F5)|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};const NS=4000;let lost=0;const pass=[];
 for(let s=0;s<NS;s++){let bal=100,tgt=110,ph=1,cal=0,done=false,sv=100;const hist=[];while(cal<HZ&&!done){const st=Math.floor(rnd()*(days.length-BL));for(let k=0;k<BL&&cal<HZ;k++){const x=days[st+k];cal+=x.cal;let g=1;if(EF&&hist.length>=EF){let m=0;for(let j=hist.length-EF;j<hist.length;j++)m+=hist[j];if(sv<m/EF)g=EG}const f=r*rule(bal)*g;sv*=1+x.ret;hist.push(sv);
   if(bal*(1+x.dip*f)<=bal-5||bal*(1+x.dip*f)<=90){lost++;done=true;break}bal*=1+x.ret*f;if(bal<=90){lost++;done=true;break}
   if(bal>=tgt){if(ph===1){ph=2;bal=100;tgt=105}else{pass.push(cal);done=true;break}}}}}
 const w=D=>(pass.filter(c=>c<=D).length/NS*100).toFixed(0);pass.sort((a,b)=>a-b);
 res.push(`zaad ${seed}/${BL}: 90d ${w(90)}% · 180d ${w(180)}% · 365d ${w(365)}% · ${HZ}d ${w(HZ)}% · verloren ${(lost/NS*100).toFixed(1)}% · mediaan ${pass[pass.length>>1]}d`)}
console.log(`r${r} ${cost} cap${cap} | `+res.join(' | '));
