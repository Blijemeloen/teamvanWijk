// Ronde 100: maakt de geheugenbestanden voor het programma forex-geheugen en controleert de rekenkern tegen motor.cjs.
// node niveau/geheugen.cjs <bin> <oud.json> <uit> <doel> <paar> [t/m-dag, standaard 2026-12-10]
'use strict';
const fs=require('fs'),path=require('path'),K=require('../../forex-geheugen/Programma/kern.js');
const[BIN,OUD,UIT,DOEL,P,TOT='2026-12-10']=process.argv.slice(2),grens=(Date.parse(TOT)/864e5+1)*K.DAG,V=12784; // V = 1 januari 2005
const lees=f=>{const b=fs.readFileSync(f);return new Float64Array(b.buffer,b.byteOffset,b.byteLength/8);};
const a=lees(`${BIN}/${P}.f64`),g=new K.Geheugen(P),bezoek=[],blok=[];
g.opBezoek=(k,r)=>{const q=g.sterkte(k);bezoek.push([k,r,q.n,q.o,g.s.dag]);};
for(const b of[g.h4,g.d1])b.meld=(m,r,z)=>blok.push([m,r?-1:1,z.l,z.h,z.s]);
let vast=null;
for(let i=0;i<a.length;i+=7){
  const ts=a[i+5]*K.DAG+(a[i+6]+420)%1440*60;
  if(!vast&&ts>=grens)vast=JSON.stringify(g.pak());
  g.balk(ts,300,a[i+1],a[i+2],a[i+3],a[i+4]);
}
// controle tegen de rekenmotor van het onderzoek
const KOL=JSON.parse(fs.readFileSync(`${UIT}/kolommen.json`)),M=lees(`${UIT}/${P}.f64`),n=KOL.length,c=Object.fromEntries(KOL.map((x,i)=>[x,i])),pip=K.pipVan(P);
let fout=0,rand=0;const uitk=new Map;for(const[k,d,r,u]of g.bez){const s=k+'|'+d+'|'+r;(uitk.get(s)||uitk.set(s,[]).get(s)).push(u);}
for(let i=0;i<Math.max(bezoek.length,M.length/n);i++){
  const m=M.subarray(i*n,i*n+n),b=bezoek[i];if(!b||!m.length){fout++;continue;}
  const y=m[c.y50],z=m[c.z50],s=b[0]+'|'+b[4]+'|'+b[1],u=(uitk.get(s)||[]).shift(),w=y!==y?'X':y?'D':z?'O':'B';
  if(Math.round(m[c.p]/pip/K.G)!==b[0]||m[c.kant]!==b[1]||m[c.n]!==b[2]||u!==w&&!(w==='X'&&u===undefined))fout++;
  else if(Math.abs(m[c.omg]-b[3])>1e-9)rand++; // omgeving 1 pip anders door afronding op de rand van het venster
}
const B=lees(`${UIT}/${P}_blok.f64`),bm=[];for(let i=0;i<B.length;i+=6)if(B[i+1]>60)bm.push([...B.subarray(i+1,i+6)]);
const sleutel=x=>x.map(y=>y.toFixed(6)).join(),bf=bm.length-blok.length||bm.filter((x,i)=>sleutel(x)!==sleutel(blok[i])).length;
// officiele dagkoersen van voor 2005: zelfde draaipunten als motor.cjs, met een geschatte dagbeweging van 1,6 keer het verschil tussen twee slotkoersen
const j=JSON.parse(vast),q=(JSON.parse(fs.readFileSync(OUD))[P]||[]).filter(x=>x[0]<V),oud=[];let e=0,v=0,r=0,h=0,l=0,d0=0;
q.forEach(([d,x],i)=>{if(i)e+=(Math.abs(x-v)*1.6-e)/20;v=x;if(i<=20)return;
  if(!r){r=1;h=l=x;d0=d;}else if(r>0){if(x>=h){h=x;d0=d;}else if(h-x>=e){oud.push([h,d0,1]);r=-1;l=x;d0=d;}}else if(x<=l){l=x;d0=d;}else if(x-l>=e){oud.push([l,d0,-1]);r=1;h=x;d0=d;}});
let vd=0;j.oud={p:oud.map(x=>Math.round(x[0]/pip)*x[2]),d:oud.map(x=>{const y=x[1]-vd;vd=x[1];return y;})};
// weken voor de lange grafiek: [laatste dag, hoog, laag, slot] in tiende pips
const w=[],week=(d,hh,ll,cc)=>{const z=w[w.length-1];if(z&&Math.floor((z[0]+3)/7)===Math.floor((d+3)/7)){z[0]=d;z[1]=Math.max(z[1],hh);z[2]=Math.min(z[2],ll);z[3]=cc;}else w.push([d,hh,ll,cc]);};
q.forEach(([d,x])=>week(d,x,x,x));for(const x of g.dagen)if(x[0]*K.DAG<grens)week(x[0],x[2],x[3],x[4]);
j.weken=w.map(x=>[x[0],...x.slice(1).map(y=>Math.round(y/pip*10))]);
const tekst=`(window.GEHEUGEN??={}).${P}=${JSON.stringify(j)};\n`;fs.writeFileSync(path.join(DOEL,P+'.js'),tekst);
console.log(P,`${bezoek.length} bezoeken, ${fout} afwijkingen met motor.cjs (${rand} keer omgeving 1 pip anders afgerond) | ${bm.length} orderblocks H4/D1, ${bf} afwijkingen | draaipunten ${j.draai.p.length} vanaf 2005 en ${oud.length} daarvoor | ${(tekst.length/1024).toFixed(0)} kB`);
