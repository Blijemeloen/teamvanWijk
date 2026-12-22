// Ronde 91: blok-bootstrap over 225 combinaties van rem en risico, uitgaand van tactiek 1.2. Args: kosten [paden] [blok]
// Dagreeksen uit de motor op r1 (plafond 4,5/r), schaduwlijn vast op plafond 4,5/0,7; de resultaatlijn krijgt eerst 60 dagen aanloop.
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const cost=process.argv[2]||'high',NS=+(process.argv[3]||2000),BL=+(process.argv[4]||20),HZ=365,DAY=864e5,XM=MK.XAU.M(),endT=Date.UTC(2026,11,1);
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}];
const A=api(mk),T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;
const RS=[.7,.85,1],ser=RS.map(r=>{const o={r:1,cost,noLimit:true,rec:[],eqCap:4.5/r};phase(A.P,k0,endT,1e9,o);const e=o.rec,x=[];for(let i=1;i<e.length;i++)x.push({y:new Date(e[i-1][0]*DAY).getUTCFullYear(),ret:e[i][1]/e[i-1][1]-1,dip:Math.min(0,e[i][2]/e[i-1][1]-1),cal:e[i][0]-e[i-1][0]});return x});
const BR={std:[.7,.4,.25,.1],m1:[.85,.6,.4,.2],m2:[1,.7,.5,.25],m3:[1,1,.6,.3],m4:[1,1,1,.5]},bn=Object.keys(BR);
const rule=(R,b)=>b<94?R[3]:b<96?R[2]:b<98?R[1]:b<99.5?R[0]:1;
const sets={alles:[0,ser[0].length]},cut=ser[0].findIndex(d=>d.y>=2025);sets['23-24']=[0,cut];sets['25-26']=[cut,ser[0].length];
for(const [sn,[a,b]] of Object.entries(sets)){
 // zelfde paden voor elke combinatie; schaduwfactor hangt niet van de combinatie af
 let sd=+(process.argv[5]||11);const rnd=()=>{sd=(sd+0x6D2B79F5)|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},paths=[];// mulberry32
 for(let s=0;s<NS;s++){const id=[];let cal=-60;const h=[],g=[];let sv=100;while(cal<HZ){const st=a+Math.floor(rnd()*(b-a-BL));for(let k=0;k<BL&&cal<HZ;k++){const x=ser[0][st+k];let f=1;if(h.length>=60){let m=0;for(let j=h.length-60;j<h.length;j++)m+=h[j];if(sv<m/60)f=.5}if(cal>=0){id.push(st+k);g.push(f)}cal+=x.cal;sv*=1+x.ret;h.push(sv)}}paths.push([id,g])}
 for(let i1=0;i1<3;i1++)for(let i2=0;i2<3;i2++)for(const b1 of bn)for(const b2 of bn){let ok=0,lost=0,h180=0;const ds=[];
  for(const [id,g] of paths){let bal=100,ph=1,cal=0;for(let k=0;k<id.length;k++){const x=ser[ph===1?i1:i2][id[k]];cal+=x.cal;const f=RS[ph===1?i1:i2]*rule(BR[ph===1?b1:b2],bal)*g[k],lo=bal*(1+x.dip*f);if(lo<=bal-5||lo<=90){lost++;break}bal*=1+x.ret*f;if(bal<=90){lost++;break}
    if(ph===1&&bal>=110){ph=2;bal=100}else if(ph===2&&bal>=105){if(cal<=HZ){ok++;ds.push(cal);if(cal<=180)h180++}break}}}
  ds.sort((p,q)=>p-q);console.log([cost,sn,RS[i1],RS[i2],b1,b2,(ok/NS*100).toFixed(1),(lost/NS*100).toFixed(1),(h180/NS*100).toFixed(1),ds[ds.length>>1]].join(','))}}
