// Ronde 133: het Azie-deel los, instap 60 minuten eerder tot 60 minuten later: gemiddelde R na FTMO-kosten (1,59 bp) per jaar
// node mini/azie.cjs          2023-2026      TVW_OUD=<map> node mini/azie.cjs oud      2018-2022
const fs=require('fs'),path=require('path'),Module=require('module');const O=path.join(__dirname,'..','o2')+'/';
const src=fs.readFileSync(O+'stratA.cjs','utf8').replace("c.pick=new Map();for","c.rows=rows.map(r=>({...r,e:M[idx.get(r.t)].o,dist:Math.abs(1)}));c.pick=new Map();for").replace('rows.push({d,t','rows.push({dist0:dist,d,t');
const m=new Module(O+'stratA.cjs');m.filename=O+'stratA.cjs';m.paths=Module._nodeModulePaths(O);m._compile(src,O+'stratA.cjs');const {gptA}=m.exports;
const OUD=process.argv[2]==='oud',{MK}=require(O+'mkt.cjs');if(OUD)require(O+'../oud/laad.cjs').laad(MK,2018,2022);
const H0=MK.XAU.H(),M0=MK.XAU.M();
const uren=(H,M,KL)=>{const U=H.map(b=>({...b,t:b.t-KL})).filter(b=>b.t<M[0].t);let u=null;for(const b of M){const t=Math.floor(b.t/36e5)*36e5;if(!u||u.t!==t)U.push(u={...b,t});else{u.h=Math.max(u.h,b.h);u.l=Math.min(u.l,b.l);u.c=b.c}}return U};
const J=OUD?[2018,2019,2020,2021,2022]:[2023,2024,2025,2026];
for(let k=-60;k<=60;k+=15){const KL=k*6e4,M=M0.map(b=>({...b,t:b.t-KL})),H=uren(H0,M,KL),c=gptA({M,N:120,thr:2}).init(H),R={};let mee=0;
 for(const r of c.rows){const p=c.pick.get(r.d);if(!p)continue;const x=p>0?r.a:r.b,j=new Date(r.t).getUTCFullYear();if(!J.includes(j))continue;(R[j]??=[]).push(x.R-1.59e-4*r.e/r.dist0);if(p>0)mee++}
 const al=Object.values(R).flat(),g=a=>a.reduce((s,x)=>s+x,0)/a.length,sd=Math.sqrt(g(al.map(x=>x*x))-g(al)**2);
 console.log(String(k).padStart(4),'min |',J.map(j=>R[j]?(g(R[j])>=0?'+':'')+g(R[j]).toFixed(3)+' ('+R[j].length+')':'-').join(' '),'| samen',g(al).toFixed(3),'t',(g(al)/sd*Math.sqrt(al.length)).toFixed(2),'som',(g(al)*al.length).toFixed(0),'mee',Math.round(100*mee/al.length)+'%')}
