// Pariteit resultaatlijn-filter van 1.2 (ook 1.3) en van de rustige trend: ingebed kantoorblok (UTC-invoer zoals EA 2.23) vs onderzoek (servertijd, volledige historie).
// node checks/shadow-parity.cjs <Team-van-Wijk.html> [1.2|rustig]; zonder tweede woord allebei.
const fs=require('fs');const {MK,euDST}=require('../o2/mkt.cjs'),{prep,phase}=require('../o2/engP.cjs'),{donH,combo}=require('../o2/stratH.cjs'),{gptA}=require('../o2/stratA.cjs'),{wrap}=require('../o2/cand2.cjs'),{ruim}=require('../o2/p110.cjs');
const src=fs.readFileSync(process.argv[2],'utf8');const i=src.indexOf('const tvwSim=(()=>{'),j=src.indexOf('\n}\n',src.indexOf('function tvwShadowCompute('))+3;
const block=src.slice(src.lastIndexOf('//',i),j);const tvwShadowCompute=new Function(block+';return tvwShadowCompute;')();
const DAY=864e5,EF=60;const XH=MK.XAU.H(),XM=MK.XAU.M(),BH=MK.BTC5.H(),BM=MK.BTC5.M();
const paar=(goud,btc)=>prep([{name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:goud,w:1},{name:'BTC5',H:BH,M:BM,cfg:MK.BTC5,S:btc,w:.5}]);
const soorten={'1.2':[()=>paar(combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false})),4.5/.7,false],
 rustig:[()=>paar(wrap(ruim({N:48,X:24,U:4,step:1,smin:2,tag:'T'}),.7),ruim({N:144,X:36,U:3,step:1,smin:2,tag:'B'})),8.23,true]};
for(const [naam,[maak,eqCap,rust]] of Object.entries(soorten)){if(process.argv[3]&&process.argv[3]!==naam)continue;
const P=maak(),o={r:1,cost:'high',noLimit:true,rec:[],eqCap};phase(P,0,Date.UTC(2026,11,19),1e9,o);const v=o.rec.map(x=>x[1]),d=o.rec.map(x=>x[0]);const full=new Map();
for(let k=EF;k<v.length;k++){let s=0;for(let q=k-EF;q<k;q++)s+=v[q];full.set(d[k],v[k-1]>=s/EF)}
const toUtc=b=>{let u=b.t-3*36e5;if(!euDST(u))u=b.t-2*36e5;return {...b,t:u}};
let n=0,same=0;const bad=[];for(let T=Date.UTC(2024,3,1);T<Date.UTC(2026,11,15);T+=13*DAY){const dd=Math.floor(T/DAY);if(!full.has(dd))continue;
 const cut=(a,m)=>a.filter(b=>b.t<T).slice(-m).map(toUtc);const now=toUtc({t:T+60e3}).t;
 const r=tvwShadowCompute({H1:cut(XH,7000),M15:cut(XM,28000)},{H1:cut(BH,3000),M15:cut(BM,12000)},now,rust);n++;if(r.ok===full.get(dd))same++;else bad.push(new Date(T).toISOString().slice(0,10)+':'+r.ok+'/'+full.get(dd)+(r.reason?' '+r.reason:''))}
console.log('pariteit filter '+naam+':',same+'/'+n,'gelijk',bad.slice(0,6).join(' | '))}
