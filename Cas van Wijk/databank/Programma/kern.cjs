'use strict';
// Databank: bewaren, bijwerken en terugzoeken. Een CSV per reeks: datum,waarde,gezien_op.
// gezien_op is leeg bij de eerste keer laden. Verandert een bron een getal achteraf, dan blijft het oude staan en komt het nieuwe eronder met de dag waarop wij het zagen.
const fs=require('node:fs'),path=require('node:path'),L=require('./lezers.cjs');
const DAG=864e5,HERZIEN=90; // oudere getallen dan 90 dagen die de bron herrekent, worden vervangen zonder extra regel (anders groeit het bestand elke week)
const rond=x=>Number(x.toPrecision(9)),plus=(d,n)=>L.dag(Date.parse(d)+n*DAG);
function ontleed(tekst){const uit=[];for(const r of L.rijen(tekst).slice(1)){const d=L.datum(r[0]),w=L.getal(r[1]);if(d&&w!==null)uit.push([d,w,L.geldig(r[2]||'')?r[2]:'']);}return uit;}
const naarTekst=R=>'datum,waarde,gezien_op\n'+R.map(r=>r.join(',')).join('\n')+'\n';
const laatste=R=>{const M=new Map();for(const r of R)M.set(r[0],r[1]);return[...M];}; // per datum het nieuwste getal
function voegToe(oud,nieuw,vandaag,na=0){
  const eerste=!oud.length,M=new Map();let erbij=0,herzien=0,vervangen=0;for(const r of oud){if(!M.has(r[0]))M.set(r[0],[]);M.get(r[0]).push(r);}
  const grens=plus(vandaag,-HERZIEN);
  for(const[d,x]of nieuw){if(d>vandaag||(na>0&&d===vandaag))continue; // de dag is nog niet voorbij
    const w=rond(x),a=M.get(d);
    if(!a){M.set(d,[[d,w,eerste?'':vandaag]]);erbij++;continue;}
    const l=a[a.length-1];if(l[1]===w)continue;
    if(d<grens){l[1]=w;vervangen++;}else if(l[2]===vandaag&&a.length>1){l[1]=w;herzien++;}else{a.push([d,w,vandaag]);herzien++;}}
  return{rijen:[...M.keys()].sort().flatMap(d=>M.get(d)),erbij,herzien,vervangen};
}
// Wat wist je op deze dag? De eerste stand telt vanaf datum + na, een latere wijziging pas vanaf de dag dat wij haar zagen.
function opDag(R,dag,na){
  let uit=null,vorige=null;for(const r of R){const herz=r[0]===vorige;vorige=r[0];if(plus(r[0],na)>dag)break;if(herz&&r[2]>dag)continue;uit=r;}
  return uit?{datum:uit[0],waarde:uit[1]}:null;
}
class Opslag{
  constructor(map){this.map=map;this.cache=new Map();fs.mkdirSync(path.join(map,'eigen'),{recursive:true});}
  pad(id){if(!/^[a-z0-9_]{1,60}$/.test(id))throw Error('onbekende reeks');return path.join(this.map,id+'.csv');}
  schrijf(f,t){fs.writeFileSync(f+'.tmp',t);fs.renameSync(f+'.tmp',f);}
  lees(id){const f=id.startsWith('eigen_')?this.eigen().find(e=>e.id===id)?.bestand:this.pad(id);if(!f)return[];let st;try{st=fs.statSync(f);}catch{return[];}
    const c=this.cache.get(id);if(c&&c.m===st.mtimeMs)return c.R;const R=ontleed(fs.readFileSync(f,'utf8').replace(/^([^\n]*);/gm,m=>m.replace(/;/g,',')));R.sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:a[2]<b[2]?-1:a[2]>b[2]?1:0);this.cache.set(id,{m:st.mtimeMs,R});return R;}
  bewaar(id,nieuw,vandaag,na){const u=voegToe(this.lees(id).map(r=>[...r]),nieuw,vandaag,na);if(u.erbij||u.herzien||u.vervangen)this.schrijf(this.pad(id),naarTekst(u.rijen));return u;}
  eigen(){const m=path.join(this.map,'eigen');return fs.readdirSync(m).filter(f=>/\.csv$/i.test(f)).map(f=>({id:'eigen_'+f.slice(0,-4).toLowerCase().replace(/[^a-z0-9]+/g,'_'),naam:f.slice(0,-4),bestand:path.join(m,f)}));}
  stand(){try{return JSON.parse(fs.readFileSync(path.join(this.map,'stand.json'),'utf8'));}catch{return{};}}
  bewaarStand(s){this.schrijf(path.join(this.map,'stand.json'),JSON.stringify(s,null,1));}
  agenda(){try{return L.rijen(fs.readFileSync(path.join(this.map,'agenda.csv'),'utf8')).slice(1);}catch{return[];}}
  bewaarAgenda(N){const M=new Map(this.agenda().map(r=>[r[0]+r[1]+r[3],r]));let n=0;for(const r of N){const k=r[0]+r[1]+r[3];if(!M.has(k))n++;M.set(k,r);}
    const v=x=>/[",\n]/.test(x)?`"${x.replace(/"/g,'""')}"`:x;this.schrijf(path.join(this.map,'agenda.csv'),'tijd_utc,land,zwaarte,titel,verwachting,vorige\n'+[...M.values()].sort((a,b)=>a[0]<b[0]?-1:1).map(r=>r.map(v).join(',')).join('\n')+'\n');return n;}
}
async function haal(url,pogingen=3){
  for(let i=1;;i++){try{const r=await fetch(url,{headers:{'User-Agent':'databank'},signal:AbortSignal.timeout(60000)});if(!r.ok){const e=Error('de bron antwoordt met '+r.status);e.status=r.status;throw e;}return Buffer.from(await r.arrayBuffer());}
    catch(e){if(i>=pogingen||[401,402,403,404].includes(e.status))throw e;await new Promise(k=>setTimeout(k,1500*i));}}
}
const maanden=(van,tot)=>{const uit=[];for(let[j,m]=van.split('-').map(Number);;m===12?(j++,m=1):m++){const s=`${j}-${String(m).padStart(2,'0')}`;if(s>tot)break;uit.push(s);}return uit;};
async function haalBron(b,op,vandaag){
  if(b.van){const M=b.van.map(id=>new Map(laatste(op.lees(id))));if(M.some(m=>!m.size))throw Error('eerst nodig: '+b.van.join(' en ')); // zelf berekend uit reeksen die er al zijn
    return{[b.reeksen[0].id]:[...M[0]].filter(([d])=>M.every(m=>m.has(d))).map(([d])=>[d,b.reken(...M.map(m=>m.get(d)))]).filter(x=>Number.isFinite(x[1]))};}
  const beste=b.reeksen.map(r=>op.lees(r.id)).map(R=>R.length?R[R.length-1][0]:''),vol=beste.every(Boolean),begin=vol?beste.sort()[0]:'';
  let urls;
  if(b.jaren)urls=Array.from({length:+vandaag.slice(0,4)-(vol?+plus(begin,-10).slice(0,4):b.jaren)+1},(_,i)=>b.url((vol?+plus(begin,-10).slice(0,4):b.jaren)+i));
  else if(b.maanden)urls=maanden(vol?plus(begin,1).slice(0,7):b.maanden,plus(vandaag.slice(0,7)+'-01',-1).slice(0,7)).map(b.url);
  else if(b.werkdagen){urls=vol?[]:b.url();for(let d=vol?plus(begin,1):b.werkdagen;d<vandaag;d=plus(d,1))if(new Date(d).getUTCDay()%6)urls.push(b.perWerkdag(d));}
  else urls=b.url();
  if(b.perDag)for(let d=vol&&begin>=vandaag.slice(0,7)?plus(begin,1):vandaag.slice(0,7)+'-01';d<vandaag;d=plus(d,1))urls.push(b.perDag(d)); // de lopende maand staat er alleen per dag
  const uit=Object.fromEntries(b.reeksen.map(r=>[r.id,[]]));let mist=0;
  for(let i=0;i<urls.length;i+=6)for(const[k,x]of(await Promise.all(urls.slice(i,i+6).map(u=>haal(u).catch(e=>{if(b.maanden&&e.status===404){mist++;return null;}if(b.werkdagen&&[403,404].includes(e.status))return null;if(!b.maanden&&!b.jaren&&u!==urls[0]&&e.status===404)return null;throw e;})))).entries())if(x){const d=L.LEZERS[b.lezer](x,b,urls[i+k]);for(const id in uit)for(const y of d[id]||[])uit[id].push(y);}
  if(!vol)for(const r of b.reeksen)if(!uit[r.id].length)throw Error('de bron gaf geen getallen voor '+r.naam);
  return uit;
}
async function bijwerken({op,bronnen,agenda,meld=()=>{},vandaag=L.dag(Date.now()),haalBronF=haalBron,haalF=haal}){
  const stand=op.stand(),uit={goed:0,fout:0,erbij:0,herzien:0,fouten:[]};let i=0,klaar=0;const totaal=bronnen.length+(agenda?1:0);
  let lijst=bronnen.filter(b=>!b.van);const werk=async()=>{while(i<lijst.length){const b=lijst[i++];let fout='';
    try{const d=await haalBronF(b,op,vandaag);for(const r of b.reeksen){const u=op.bewaar(r.id,d[r.id],vandaag,b.na);uit.erbij+=u.erbij;uit.herzien+=u.herzien;stand[r.id]={opgehaald:vandaag};}uit.goed++;}
    catch(e){fout=String(e.message||e);uit.fout++;uit.fouten.push(b.reeksen[0].naam+': '+fout);for(const r of b.reeksen)stand[r.id]={...stand[r.id],fout,foutOp:vandaag};}
    meld(++klaar,totaal,b.reeksen[0].naam,fout);}};
  await Promise.all([werk(),werk(),werk(),werk()]);
  i=0;lijst=bronnen.filter(b=>b.van);await werk(); // berekende reeksen pas als hun bronnen binnen zijn
  if(agenda){let fout='';try{uit.agenda=op.bewaarAgenda(L.agenda(await haalF(agenda.url)));stand.agenda={opgehaald:vandaag};uit.goed++;}catch(e){fout=String(e.message||e);uit.fout++;uit.fouten.push('Nieuwsagenda: '+fout);}meld(++klaar,totaal,'Nieuwsagenda',fout);}
  op.bewaarStand(stand);return uit;
}
const toon=w=>{const a=Math.abs(w);return w.toLocaleString('nl-NL',{maximumFractionDigits:a>=1000?0:a>=10?2:3});};
function overzicht(op,reeksen,agenda){
  const T=[...new Set(reeksen.map(r=>r.thema))],regels=['# Databank: overzicht','','Automatisch gemaakt door het programma. Zoeken op je telefoon: open dit bestand en gebruik "zoek op pagina".','',
    `${reeksen.length} reeksen en de nieuwsagenda. Bij "GitHub" staat het bestand hier; bij "eigen pc" haalt het programma de cijfers op zodra je op Bijwerken drukt, omdat ze van een ander zijn en niet openbaar doorgegeven mogen worden.`,''];
  for(const t of T){regels.push(`## ${t}`,'','| Wat | Laatste stand | Vanaf | Wat het zegt | Getest? | Waar |','|---|---|---|---|---|---|');
    for(const r of reeksen.filter(x=>x.thema===t)){const R=op.lees(r.id),l=R[R.length-1];regels.push(`| ${r.naam} | ${r.open&&l?`${toon(l[1])} ${r.eenheid} (${l[0]})`:'–'} | ${l?R[0][0].slice(0,4):'–'} | ${r.uitleg} | ${r.getest} | ${r.open?`[GitHub](gegevens/${r.id}.csv)`:'eigen pc'}, bron [${r.bron}](${r.site}) |`);}regels.push('');}
  regels.push('## Nieuwsagenda','',`${agenda.uitleg} Bron: [${agenda.bron}](${agenda.site}).`,'');return regels.join('\n');
}
module.exports={Opslag,voegToe,opDag,ontleed,naarTekst,laatste,haalBron,bijwerken,overzicht,maanden,plus,rond};
