'use strict'
// Proef van het brein in het kantoor: speelt maanden na alsof het kantoor elke werkdag draait, met alleen de candles die er toen waren.
// node brein-proef.cjs <M5.bar> <werkmap> <van jjjj-mm-dd> <tot jjjj-mm-dd> [plant | toeval<zaad>]
// plant = nep-voordeel in nieuwe uitbraken, een keer per week draaien: vindt het brein dat? toeval = nieuwe uitbraken krijgen de uitkomst van een willekeurige oude, elke vier weken: hoeveel regels keurt het brein dan ten onrechte goed?
const fs=require('fs'),path=require('path'),A=require('assert/strict'),P=path.join(__dirname,'../../kantoor/Programma')
const [bar,map,van,tot,plant]=process.argv.slice(2),W=path.join(map,van+(plant?'-'+plant:'')),prog=path.join(W,'Programma'),T=path.join(W,'TvW'),DAG=864e5
fs.rmSync(W,{recursive:true,force:true});fs.mkdirSync(prog,{recursive:true});fs.mkdirSync(path.join(T,'candles'),{recursive:true})
for(const f of ['orb-motor.cjs','orb-boek.cjs','orb-brein.cjs','orb-proces.cjs','orb-gezien.bin'])fs.copyFileSync(path.join(P,f),path.join(prog,f))
const grens=+van.replace(/-/g,''),H=fs.readFileSync(path.join(P,'orb-historie.csv'),'utf8').split(/\r?\n/)
fs.writeFileSync(path.join(prog,'orb-historie.csv'),H.filter((l,i)=>!i||+l.slice(0,8)<grens).join('\r\n')+'\r\n')
const begin=JSON.parse(fs.readFileSync(path.join(P,'orb-stand.json'),'utf8')),laatste=+H.filter(l=>+l.slice(0,8)<grens&&/^20/.test(l)).at(-1).slice(0,8)
begin.tot=laatste;for(const v of begin.volgers)v.vastgelegd=laatste;fs.writeFileSync(path.join(prog,'orb-stand.json'),JSON.stringify(begin))
const O=require(path.join(prog,'orb-motor.cjs')),B=require(path.join(prog,'orb-boek.cjs')),{werk}=require(path.join(prog,'orb-proces.cjs')),brein=require(path.join(prog,'orb-brein.cjs'))
const b=fs.readFileSync(bar),x=new Float64Array(b.buffer,b.byteOffset,b.length/8);let K=[];for(let i=0;i<x.length;i+=7)K.push({t:x[i],o:x[i+1],h:x[i+2],l:x[i+3],c:x[i+4],v:x[i+5],s:x[i+6]});K=O.naarM15(K)
const orb=path.join(T,'orb'),reg=path.join(orb,'register.csv'),lees=f=>{try{return fs.readFileSync(f,'utf8')}catch{return ''}}
const nep=plant==='plant',toeval=/^toeval(\d+)$/.exec(plant||''),stap=nep?7:toeval?28:1;A.ok(!plant||nep||toeval,'onbekende proef: '+plant)
let z=toeval?+toeval[1]*7919+1:0;const kans=()=>{z=(z*1664525+1013904223)>>>0;return z/4294967296},oude={};if(toeval)for(const l of H){const c=l.split(';');if(/^20/.test(l)&&+c[0]<grens)(oude[c[1]]??=[]).push(c)}
let oud='',runs=0,getest=begin.getest,regels=0,ms=0
for(let dag=Date.parse(van)+(plant?4:1)*DAG;dag<=Date.parse(tot);dag+=stap*DAG){
 if(new Date(dag).getUTCDay()%6===0)continue
 const nu=dag+21.5*36e5;let e=K.findIndex(k=>k.t+O.M15>nu);if(e<0)e=K.length;const L=K.slice(Math.max(0,e-28000),e) // alleen gesloten candles van dat moment
 fs.writeFileSync(path.join(T,'candles/XAUUSD-lang.txt'),['L;2.23;7200;ny7',...L.map(k=>['M15',k.t/1000,k.o,k.h,k.l,k.c,Math.round(k.s*100)].join(';'))].join('\r\n')+'\r\n')
 fs.writeFileSync(path.join(T,'candles/XAUUSD.txt'),[...L.slice(-150),K[e]||L.at(-1)].map(k=>['M15',k.t/1000,k.o,k.h,k.l,k.c,k.v].join(';')).join('\r\n')+'\r\n')
 const t0=Date.now(),r=werk(T,40,2,nu);ms+=Date.now()-t0;runs++
 let nieuw=lees(reg);A.ok(nieuw.startsWith(oud),'het register is herschreven op '+new Date(nu).toISOString())
 if(toeval&&nieuw.length>oud.length){const x=B.VAST.indexOf('extra');nieuw=oud+nieuw.slice(oud.length).split(/\r?\n/).map(l=>{const c=l.split(';');if(!/^20/.test(l))return l;const v=oude[c[1]][Math.floor(kans()*oude[c[1]].length)];c[x]=v[x];for(let j=0;j<19;j++)c[B.VAST.length+j]=v[B.VAST.length+j];return c.join(';')}).join('\r\n');fs.writeFileSync(reg,nieuw)}
 if(nep&&nieuw.length>oud.length){// nep: elke nieuwe uitbraak levert op alle doelen 0,45R meer op
  const extra=nieuw.slice(oud.length).split(/\r?\n/).map(l=>{const c=l.split(';');if(!/^20/.test(l))return l;for(let j=0;j<19;j++)c[B.VAST.length+j]=String(Math.round((+c[B.VAST.length+j]+.45)*100)/100);return c.join(';')}).join('\r\n')
  nieuw=oud+extra;fs.writeFileSync(reg,nieuw)}
 oud=nieuw;A.ok(r.getest>getest&&r.getest<=getest+40);regels+=r.getest-getest;getest=r.getest;A.deepEqual(r.fouten,[])
}
const R=B.lees(oud),dubbel=R.length-new Set(R.map(r=>r.dag+'-'+r.opzet)).size,hyp=fs.readdirSync(orb).filter(f=>/^hypothesen-/.test(f)).flatMap(f=>lees(path.join(orb,f)).trim().split(/\r?\n/).slice(1)),st=JSON.parse(lees(path.join(orb,'brein.json')))
A.equal(dubbel,0);A.equal(hyp.length,regels);A.equal(new Set(hyp.map(l=>l.split(';')[1])).size,hyp.length,'een regel is dubbel getest')
const kennis=lees(path.join(orb,'kennis.txt')).trim().split(/\r?\n/);A.equal(+kennis[0].split(';')[2],kennis.length-1)
for(const l of kennis.slice(1))A.match(l,/^(AZI|LON|NYK|BRS);\d+;(dollar|rr|atr|range);[\d.]+;[a-zA-Z0-9=<>.,-]+$/)
console.log([van,tot,runs+' dagen',R.length+' uitbraken bij',regels+' regels getest','gevalideerd '+st.toon.gevalideerd.length,'in proef '+st.toon.proef.length,'afgevallen '+st.klaar.length,'gemiddeld '+Math.round(ms/runs)+' ms'].join(' | '))
for(const k of st.klaar.slice(0,40))console.log('   ',k.dag,k.uitslag,'|',k.tekst,'| nieuw',k.nieuw.n,k.nieuw.m?.toFixed(3))
for(const k of st.toon.gevalideerd)console.log('    gevalideerd',k.gevalideerd,'|',k.tekst,'| nieuw',k.nieuw.n,k.nieuw.m?.toFixed(3),k.nieuw.t?.toFixed(2))
if(!plant){// in één keer over dezelfde candles moet precies hetzelfde register geven
 const een=B.maak(K.filter(k=>k.t+O.M15<=Date.parse(tot)+21.5*36e5),{lengte:O.M15,van:Date.UTC(Math.floor(laatste/1e4),Math.floor(laatste/100)%100-1,laatste%100)+DAG}),m=new Map(een.map(r=>[r.dag+'-'+r.opzet,r]))
 let gelijk=0,volume=0,anders=[];for(const r of R){const e=m.get(r.dag+'-'+r.opzet);if(!e){anders.push([r.dag,r.opzet,'ontbreekt']);continue}
  const v=B.VAST.filter(k=>k!=='nieuws'&&k!=='volX'&&r[k]!==e[k]&&!(['atrX','rangeAtr'].includes(k)&&Math.abs(r[k]-e[k])<=.011)&&!(k==='extra'&&Math.abs(r[k]-e[k])<=.0011));if(r.volX!==e.volX)volume++
  if(v.length||r.R.some((y,j)=>Math.abs(y-e.R[j])>.011))anders.push([r.dag,r.opzet,v.join(',')]);else gelijk++}
 console.log('    register tegenover in een keer:',gelijk,'gelijk,',anders.length,'anders, volume anders bij',volume,'| in een keer',een.length,anders.slice(0,5).map(x=>x.join(' ')).join(' ; '));A.ok(anders.length<=R.length*.01)}
