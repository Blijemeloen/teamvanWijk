// Ronde 22: bovengrens 90 dagen. Schaduwcurve pakket (r1, hoge kosten, plafond 4,5/0,7), geschaald naar risico r: haalt het venster +10% en daarna +5% (vers saldo) zonder ooit 10% onder de fasestart te komen?
const {MK}=require('./mkt.cjs'),{prep,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const impuls=Number(process.argv[2]||0);
if(![0,1,-1].includes(impuls))throw Error('Kies 0, 1 of -1');
const extra=impuls?[wrap(require('./p45.cjs').make(impuls,2).S,.5)]:[];
const DAY=864e5,XM=MK.XAU.M();const P=prep([{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8),...extra]),w:1},{name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}]);
const o={r:1,cost:'high',noLimit:true,rec:[],eqCap:4.5/.7};phase(P,0,Date.UTC(2026,11,1),1e9,o);const day=new Map(o.rec.map((x,i)=>[x[0],i]));const v=o.rec.map(x=>x[1]),wm=o.rec.map(x=>x[2]);
const U={};for(const r of [.3,.4,.5,.6,.7,.8,.9,1,1.2,1.5,2,2.5]){const row=[];for(const y of [2023,2024,2025,2026]){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),Date.UTC(2026,11,1)-90*DAY);let ok=0;
 for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY;let i=day.get(Math.floor(t0/DAY));if(i==null)continue;const end=i+90;let bal=100,tgt=110,ph=1,dead=false,pass=false;
  for(let k=i+1;k<=end&&k<v.length;k++){const ret=v[k]/v[k-1]-1,dip=Math.min(0,wm[k]/v[k-1]-1);if(bal*(1+dip*r)<=bal-5||bal*(1+dip*r)<=90){dead=true;break}bal*=1+ret*r;if(bal>=tgt){if(ph===1){ph=2;bal=100;tgt=105}else{pass=true;break}}}
  if(pass){ok++;(U[y]=U[y]||new Set()).add(q)}}row.push(y+' '+ok)}if([.5,.7,.9,1.2,1.5,2].includes(r))console.log('vast risico '+r+' (zonder rem):',row.join(' | '))}
console.log('achteraf beste risico per start (bovengrens):',[2023,2024,2025,2026].map(y=>y+' '+(U[y]?.size||0)).join(' | '));
