// Ronde 134: kiest Azie beter mee of tegen als de keuze uit vier klokken samen komt? Gemiddelde R na FTMO-kosten (1,59 bp).
// node mini/keus.cjs 2023 2026        TVW_OUD=<map> node mini/keus.cjs 2018 2022
const fs=require('fs'),path=require('path'),Module=require('module');const O=path.join(__dirname,'..','o2')+'/',VAN=+process.argv[2],TOT=+process.argv[3];
const src=fs.readFileSync(O+'stratA.cjs','utf8').replace('c.pick=new Map();for','c.rows=rows.map(r=>({...r,e:M[idx.get(r.t)].o}));c.pick=new Map();for').replace('rows.push({d,t','rows.push({dist0:dist,d,t');
const m=new Module(O+'stratA.cjs');m.filename=O+'stratA.cjs';m.paths=Module._nodeModulePaths(O);m._compile(src,O+'stratA.cjs');const {gptA}=m.exports;
const {MK}=require(O+'mkt.cjs');if(VAN<2023)require(O+'../oud/laad.cjs').laad(MK,VAN,TOT);const H0=MK.XAU.H(),M0=MK.XAU.M();
const uren=(M,KL)=>{const U=H0.map(b=>({...b,t:b.t-KL})).filter(b=>b.t<M[0].t);let u=null;for(const b of M){const t=Math.floor(b.t/36e5)*36e5;if(!u||u.t!==t)U.push(u={...b,t});else{u.h=Math.max(u.h,b.h);u.l=Math.min(u.l,b.l);u.c=b.c}}return U};
const K=[0,15,30,45].map(k=>{const KL=k*6e4,M=M0.map(b=>({...b,t:b.t-KL})),c=gptA({M,N:120,thr:2}).init(uren(M,KL));
 return c.rows.map(r=>({bp:1e4*r.dist0/r.e,k:1.59e-4*r.e/r.dist0,d:r.d,t:r.t+KL,klaar:Math.max(r.a.end,r.b.end)+KL,v:r.a.R-r.b.R,a:r.a.R-1.59e-4*r.e/r.dist0,b:r.b.R-1.59e-4*r.e/r.dist0,eigen:c.pick.get(r.d)}))});
const g=a=>a.length?a.reduce((s,x)=>s+x,0)/a.length:0;
// som mee min tegen over de laatste N trades van een klok die op tijd t dicht zijn
const som=(R,t,N)=>{let s=0,n=0;for(let j=R.length-1;j>=0&&n<N;j--)if(R[j].klaar<t){s+=R[j].v;n++}return n<N/2?null:s};
function meet(naam,kies){const per=[];let regel='';for(let q=0;q<4;q++){const uit=[];for(const r of K[q]){const j=new Date(r.t).getUTCFullYear();if(j<VAN||j>TOT)continue;const p=kies(q,r);if(p)uit.push({j,x:p>0?r.a:r.b})}
  per.push(uit)}
 const al=per.flat().map(x=>x.x);for(let j=VAN;j<=TOT;j++)regel+=' '+g(per.flat().filter(x=>x.j===j).map(x=>x.x)).toFixed(3);
 console.log(naam.padEnd(22),'gem',g(al).toFixed(3),'| som per klok',per.map(p=>p.reduce((s,x)=>s+x.x,0).toFixed(0).padStart(5)).join(' '),'| n',String(Math.round(al.length/4)).padStart(4),'| jaren',regel)}
const cache=new Map();const samen=N=>(q,r)=>{const k=N+'|'+q+'|'+r.t;if(!cache.has(k)){const s=K.map(R=>som(R,r.t,N));cache.set(k,s.includes(null)?null:g(s))}return cache.get(k)};
const drempel=(N,h)=>(q,r)=>{const s=samen(N)(q,r);return s===null?0:s>h?1:s<-h?-1:0};
meet('eigen keuze (nu)',(q,r)=>r.eigen);meet('gedeeld 120, 2R',drempel(120,2));
for(const N of [60,180,240])meet('gedeeld '+N+', 2R',drempel(N,2));for(const h of [0,4])meet('gedeeld 120, '+h+'R',drempel(120,h));
meet('altijd mee',()=>1);meet('altijd tegen',()=>-1);
// D: naar kosten als deel van de stop (2,8 bp heen en terug) en per groep van de stopafstand; "voor" = zonder kosten
for(const m of [.1,.125,.15,.175,.2])meet('kosten hoogstens '+m*100+'%',(q,r)=>2.8/r.bp<=m?r.eigen:0);
for(const [a,b] of [[0,8],[8,11],[11,15],[15,20],[20,1e9]]){const x=K.flat().filter(r=>r.eigen&&r.bp>=a&&r.bp<b&&new Date(r.t).getUTCFullYear()>=VAN&&new Date(r.t).getUTCFullYear()<=TOT).map(r=>[r.eigen>0?r.a:r.b,r.k]);console.log('stop',a,'tot',b,'bp: n',x.length,'voor',g(x.map(y=>y[0]+y[1])).toFixed(3),'na',g(x.map(y=>y[0])).toFixed(3))}
