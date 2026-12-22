'use strict';
// Ronde 100: groeit het Forex-geheugen goed door? Echte vijfminutenkoersen na een geknipt geheugen, aangeleverd zoals de EA dat doet
// (80 M5, 150 M15, 125 H1, 80 H4 en 220 D1), vergeleken met alles balk voor balk.
// Gebruik: node geheugen.cjs <bin> <oud.json> <uit> <knip> <PAAR> 2026-08-31 en daarna node groei.cjs <bin> <knip> <PAAR>
const fs=require('node:fs'),path=require('node:path'),K=require('../../forex-geheugen/Programma/kern.js'),[,,bin,knip,P]=process.argv,w={};
new Function('window',fs.readFileSync(path.join(knip,P+'.js'),'utf8'))(w);
const vast=w.GEHEUGEN[P],g0=K.Geheugen.van(vast),b=fs.readFileSync(path.join(bin,P+'.f64')),a=new Float64Array(b.buffer,b.byteOffset,b.byteLength/8),rij=[],c=P.endsWith('JPY')?3:5;
for(let i=0;i<a.length;i+=7){const ts=a[i+5]*K.DAG+(a[i+6]+420)%1440*60;if(ts>=g0.s.tot-864e3*2)rij.push([ts,+a[i+1].toFixed(c),+a[i+2].toFixed(c),+a[i+3].toFixed(c),+a[i+4].toFixed(c)]);}
const AANTAL={M5:80,M15:150,H1:125,H4:80,D1:220},start=rij.findIndex(x=>x[0]>=g0.s.tot);
const samen=(b,d)=>{const u=[];for(const x of b){const t=Math.floor(x[0]/d)*d,z=u.at(-1);if(z&&z[0]===t){z[2]=Math.max(z[2],x[2]);z[3]=Math.min(z[3],x[3]);z[4]=x[4];}else u.push([t,...x.slice(1)]);}return u;};
const nieuw=g=>g.draai.slice(g.vast.draai).map(x=>x.join()),blok=g=>g.blokken().filter(z=>!z.n&&z.s>=1).map(z=>z.tf+z.l.toFixed(c)+z.h.toFixed(c));
const alles=K.Geheugen.van(vast);for(const x of rij.slice(start,-1))alles.balk(x[0],300,...x.slice(1));
const ref=nieuw(alles),nb=alles.groei().bez.length,uit=[];
for(const[naam,stap]of[['elk uur',12],['elke dag',288],['elke week',1440],['in een keer',1e9]]){
  const g=K.Geheugen.van(vast);
  for(let i=start+Math.min(stap,rij.length-start);;i=Math.min(i+stap,rij.length)){
    const d=rij.slice(Math.max(0,i-288*320),i),F={};for(const f of Object.keys(AANTAL))F[f]=samen(d,K.DUUR[f]).slice(-AANTAL[f]);
    for(const x of K.keten(F,g.s.tot,F.M5.at(-1)[0]))g.balk(...x);if(i>=rij.length)break;
  }
  const n=nieuw(g),bz=g.groei().bez.length,x=blok(alles),y=blok(g);
  uit.push(`${naam} ${(100*ref.filter(q=>n.includes(q)).length/ref.length).toFixed(0)}% / ${(100*bz/nb).toFixed(0)}% / ${x.filter(q=>y.includes(q)).length} van ${x.length}`);
}
console.log(P,`${ref.length} draaipunten, ${nb} bezoeken |`,uit.join(' | '));
