'use strict';
// Databank: leest de bestandsvormen van de bronnen. Elke lezer geeft per reeks een lijst [datum, waarde] terug; onleesbare of lege vakjes slaat hij over.
const zlib=require('node:zlib');
const dag=t=>new Date(t).toISOString().slice(0,10);
const geldig=d=>/^\d{4}-\d\d-\d\d$/.test(d)&&!Number.isNaN(Date.parse(d))&&dag(Date.parse(d))===d;
const getal=x=>{if(typeof x==='number')return Number.isFinite(x)?x:null;const s=String(x??'').trim();return /^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s)?Number(s):null;};
function datum(x){
  const s=String(x??'').trim();let m;
  if((m=/^(\d{4})-(\d\d)-(\d\d)/.exec(s)))return geldig(m[0])?m[0]:null;
  if((m=/^(\d{1,2})\/(\d{1,2})\/(\d{4}|\d\d)$/.exec(s))){const j=m[3].length===4?m[3]:(+m[3]<70?'20':'19')+m[3],d=`${j}-${m[1].padStart(2,'0')}-${m[2].padStart(2,'0')}`;return geldig(d)?d:null;} // maand eerst, zoals Amerikaanse bronnen
  if((m=/^(\d{4})[/:](\d{1,2})[/:](\d{1,2})$/.exec(s))){const d=`${m[1]}-${m[2].padStart(2,'0')}-${m[3].padStart(2,'0')}`;return geldig(d)?d:null;}
  if((m=/^(\d{1,2})-([A-Z][a-z]{2})-(\d{4})$/.exec(s))){const k=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'].indexOf(m[2])+1,d=`${m[3]}-${String(k).padStart(2,'0')}-${m[1].padStart(2,'0')}`;return geldig(d)?d:null;}
  if((m=/^(\d{4})-(\d\d)$/.exec(s))&&+m[2]>0&&+m[2]<13)return dag(Date.UTC(+m[1],+m[2],0)); // maandcijfer: de laatste dag van de maand
  if((m=/^(\d{4})M(\d\d)$/.exec(s))){const d=`${m[1]}-${m[2]}-01`;return geldig(d)?d:null;}
  if((m=/^(\d{4})-W(\d\d)$/.exec(s))&&+m[2]>0&&+m[2]<54){const v=Date.UTC(+m[1],0,4);return dag(v+(4-((new Date(v).getUTCDay()||7)-1)+7*(m[2]-1))*864e5);} // week: de vrijdag
  if(/^\d{10}$/.test(s))return dag(+s*1000);if(/^\d{13}$/.test(s))return dag(+s);if(/^\d{16}$/.test(s))return dag(+s/1000);
  return null;
}
function rijen(tekst,scheiding=','){
  const uit=[];let rij=[],v='',q=false;const t=tekst.replace(/^\uFEFF/,'');
  for(let i=0;i<t.length;i++){const c=t[i];
    if(q){if(c==='"'){if(t[i+1]==='"'){v+='"';i++;}else q=false;}else v+=c;}
    else if(c==='"')q=true;else if(c===scheiding){rij.push(v);v='';}
    else if(c==='\n'){rij.push(v.replace(/\r$/,''));uit.push(rij);rij=[];v='';}else v+=c;}
  if(v||rij.length){rij.push(v);uit.push(rij);}
  return uit.filter(r=>r.some(x=>x!==''));
}
function kolommen(kop,data,reeksen,datumKolom){
  const uit={},plek=n=>{if(typeof n==='number')return n;const i=kop.findIndex(k=>String(k).trim().toLowerCase()===n.toLowerCase());return i;},dk=plek(datumKolom??0);
  if(dk<0)throw Error('datumkolom ontbreekt: '+datumKolom);
  for(const r of reeksen){const k=plek(r.kolom);if(k<0){if(r.magOntbreken){uit[r.id]=[];continue;}throw Error('kolom ontbreekt: '+r.kolom);}
    const L=[];for(const x of data){const d=datum(x[dk]),w=getal(x[k]);if(d&&w!==null&&w!==r.leeg)L.push([d,w*(r.maal||1)]);}uit[r.id]=L;}
  return uit;
}
function zip(buf){
  const uit={};let e=buf.length-22;while(e>=0&&buf.readUInt32LE(e)!==0x06054b50)e--;if(e<0)throw Error('geen zip-bestand');
  let p=buf.readUInt32LE(e+16);
  for(let n=buf.readUInt16LE(e+10);n>0;n--){
    if(buf.readUInt32LE(p)!==0x02014b50)throw Error('zip-bestand is beschadigd');
    const soort=buf.readUInt16LE(p+10),lang=buf.readUInt32LE(p+20),naam=buf.toString('utf8',p+46,p+46+buf.readUInt16LE(p+28)),h=buf.readUInt32LE(p+42);
    const b=h+30+buf.readUInt16LE(h+26)+buf.readUInt16LE(h+28),deel=buf.subarray(b,b+lang);
    uit[naam]=()=>soort===0?deel:zlib.inflateRawSync(deel,{maxOutputLength:2e8});
    p+=46+buf.readUInt16LE(p+28)+buf.readUInt16LE(p+30)+buf.readUInt16LE(p+32);
  }
  return uit;
}
const plat=s=>s.replace(/<[^>]*>/g,'').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&apos;/g,"'").replace(/&amp;/g,'&');
function xlsx(buf,blad){
  const z=zip(buf),lees=n=>z[n]?z[n]().toString('utf8'):'',S=[...lees('xl/sharedStrings.xml').matchAll(/<si>([\s\S]*?)<\/si>/g)].map(m=>plat(m[1]));
  const W=[...lees('xl/workbook.xml').matchAll(/<sheet\b[^>]*>/g)].map(m=>[plat(/name="([^"]*)"/.exec(m[0])[1]),/r:id="([^"]*)"/.exec(m[0])[1]]),w=W.find(x=>x[0]===blad);
  if(!w)throw Error('tabblad ontbreekt: '+blad);
  const R=[...lees('xl/_rels/workbook.xml.rels').matchAll(/<Relationship\b[^>]*>/g)].map(m=>m[0]).find(r=>r.includes(`Id="${w[1]}"`)),pad=/Target="([^"]*)"/.exec(R)[1].replace(/^\/?(xl\/)?/,'xl/'),uit=[];
  for(const r of lees(pad).matchAll(/<row\b[^>]*>([\s\S]*?)<\/row>/g)){const rij=[];
    for(const c of r[1].matchAll(/<c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)){const a=/\br="([A-Z]+)/.exec(c[1]);let k=0;if(a)for(const l of a[1])k=k*26+l.charCodeAt(0)-64;else k=rij.length+1;
      const v=/<v>([\s\S]*?)<\/v>/.exec(c[2]||''),t=/\bt="(\w+)"/.exec(c[1]);rij[k-1]=t&&t[1]==='s'?S[+v?.[1]]:t&&t[1]==='inlineStr'?plat(c[2]):v?v[1]:'';}
    uit.push(Array.from(rij,x=>x??''));}
  return uit;
}
// Stata-bestand, vorm 118 (zo levert de maker van de GPR-index de dagcijfers): vaste breedte per kolom.
function stata(buf){
  const s=buf.toString('latin1'),na=(a,v=0)=>{const i=s.indexOf(a,v);if(i<0)throw Error('stata-bestand niet herkend');return i+a.length;};
  if(!s.startsWith('<stata_dta><header><release>118'))throw Error('stata-bestand heeft een andere vorm');
  const K=buf.readUInt16LE(na('<K>')),N=Number(buf.readBigUInt64LE(na('<N>'))),t=na('<variable_types>'),n=na('<varnames>',t),B={65526:[8,'readDoubleLE'],65527:[4,'readFloatLE'],65528:[4,'readInt32LE'],65529:[2,'readInt16LE'],65530:[1,'readInt8']},kol=[];let o=0;
  for(let k=0;k<K;k++){const soort=buf.readUInt16LE(t+2*k),naam=buf.toString('utf8',n+129*k,n+129*(k+1)).split('\0')[0],b=B[soort]||[soort,null];kol.push({naam,o,lees:b[1]});o+=b[0];}
  const p=na('<data>',n);return{kop:kol.map(k=>k.naam),data:Array.from({length:N},(_,i)=>kol.map(k=>{if(!k.lees)return'';const x=buf[k.lees](p+i*o+k.o);return Math.abs(x)>1e37||(k.lees==='readInt32LE'&&x>2147483620)?'':x;}))};
}
const LEZERS={
  csv(b,q){let R=rijen(b.toString('utf8'),q.scheiding);if(q.kop===false)return kolommen([],R,q.reeksen,0);let i=0;if(q.kopBegint)i=R.findIndex(r=>r[0]===q.kopBegint);if(i<0)throw Error('kopregel niet gevonden');return kolommen(R[i].map(x=>x.trim()),R.slice(i+1),q.reeksen,q.datumKolom);},
  drieDatum(b,q){const R=rijen(b.toString('utf8'));return kolommen(['datum',...R[0]],R.slice(1).map(r=>[`${r[2]}-${r[1].padStart(2,'0')}-${r[0].padStart(2,'0')}`,...r]),q.reeksen,'datum');},
  fiscaal(b,q){const D=JSON.parse(b).data;if(!Array.isArray(D))throw Error('geen gegevens in het antwoord');const uit={};for(const r of q.reeksen){const M=new Map();for(const x of D){if(r.alleen&&!r.alleen.test(x[r.op]))continue;const d=datum(x[q.datumKolom]),w=getal(x[r.kolom]);if(d&&w!==null)M.set(d,(r.optellen&&M.get(d)||0)+w*(r.maal||1));}uit[r.id]=[...M];}return uit;},
  nyfed(b,q){const D=JSON.parse(b);if(D.soma)return Object.fromEntries(q.reeksen.map(r=>[r.id,D.soma.summary.map(x=>[datum(x.asOfDate),getal(x[r.kolom])]).filter(x=>x[0]&&x[1]).map(x=>[x[0],x[1]*r.maal])]));
    const M=new Map();for(const x of D.repo.operations){const d=datum(x.operationDate),w=getal(x.totalAmtAccepted);if(d&&w!==null&&/reverse repo/i.test(x.operationType)&&!/small value/i.test(x.note||''))M.set(d,(M.get(d)||0)+w*1e-9);}return{[q.reeksen[0].id]:[...M]};},
  paren(b,q){const D=JSON.parse(b),uit={};for(const r of q.reeksen){const L=q.pad?q.pad(D):D;uit[r.id]=L.map(x=>[datum(r.datum(x)),getal(r.waarde(x))]).filter(x=>x[0]&&x[1]!==null).map(x=>[x[0],x[1]*(r.maal||1)]);}return uit;},
  zipcsv(b,q){const z=zip(b),n=Object.keys(z)[0];let R=rijen(z[n]().toString('utf8'));if(getal(R[0][0])===null)R=R.slice(1);const uit={};
    for(const r of q.reeksen){const M=new Map();for(const x of R){const d=datum(x[0]),w=getal(x[r.kolom]);if(!d||w===null)continue;if(r.optellen)M.set(d,(M.get(d)||0)+w*(r.maal||1));else M.set(d,w*(r.maal||1));}uit[r.id]=[...M];}return uit;},
  xlsx(b,q){let R=xlsx(b,q.blad);const i=q.kopRij||0,kop=R[i].map(x=>String(x).trim());R=R.slice(i+1);if(q.excelDatum)R=R.map(r=>[/^\d+(\.\d+)?$/.test(r[0])?dag((+r[0]-25569)*864e5):r[0],...r.slice(1)]);return kolommen(kop,R,q.reeksen,0);},
  // Cboe: tot oktober 2019 een lijst per soort, daarna een bestand per dag met de datum alleen in het adres.
  putcall(b,q,u){const t=b.toString('utf8'),uit=Object.fromEntries(q.reeksen.map(r=>[r.id,[]]));
    if(t.trimStart().startsWith('{')){const d=datum(/(\d{4}-\d\d-\d\d)_/.exec(u)?.[1]),R=JSON.parse(t).ratios||[];for(const r of q.reeksen){const w=getal(R.find(x=>x.name===r.kolom)?.value);if(d&&w)uit[r.id].push([d,w]);}return uit;}
    const r=q.reeksen.find(x=>u.includes(x.oud));if(!r)throw Error('onbekend bestand van Cboe');for(const x of rijen(t)){const d=datum(x[0]),w=getal(x[4]);if(d&&w)uit[r.id].push([d,w]);}return uit;},
  stata(b,q){const D=stata(b),k=D.kop.indexOf(q.datumKolom);for(const r of D.data)r[k]=r[k]===''?'':dag(Date.UTC(1960,0,1)+r[k]*864e5);return kolommen(D.kop,D.data,q.reeksen,q.datumKolom);}
};
function agenda(b){return JSON.parse(b).map(x=>({t:new Date(x.date),land:String(x.country||''),zwaar:String(x.impact||''),titel:String(x.title||''),verwacht:String(x.forecast||''),vorig:String(x.previous||'')})).filter(x=>!Number.isNaN(+x.t)&&x.titel).map(x=>[x.t.toISOString().slice(0,16).replace('T',' '),x.land,x.zwaar,x.titel,x.verwacht,x.vorig]);}
module.exports={dag,geldig,getal,datum,rijen,zip,xlsx,stata,LEZERS,agenda};
