// Ronde 108: maakt het onderzoeksdossier voor het kantoor (Programma/orb-dossier.json) uit de tabellen van rapport.cjs en vergelijking.csv.
// node orb/dossier.cjs <map met tabellen> <orb-dossier.json>
const fs=require('fs'),path=require('path'),A=require('assert/strict');const [U,uit]=process.argv.slice(2)
const csv=f=>{const [k,...r]=fs.readFileSync(path.join(U,f),'utf8').trim().split(/\r?\n/).map(l=>l.split(';'));for(const x of r)A.equal(x.length,k.length,f);return {k,r}},n=x=>x===''||x==null?null:Number.isFinite(+x)?+x:x==='Infinity'?null:x
const OPZET=[['Azië','0'],['Londen','0'],['New York','0'],['Beurs 09:30','0'],['Azië','60']],V=csv('varianten.csv'),ses=[...new Set(V.r.map(x=>x[1]))],opzet=x=>OPZET.findIndex(o=>ses.indexOf(x[1])===[0,1,2,3,0][OPZET.indexOf(o)]&&x[2]===o[1]),DOEL=[...new Set(V.r.map(x=>x[3]))]
const PER=['training','validatie','test','alles','alles hoge kosten','echte ticks','ticks met spread van het bestand'],per=(p,k)=>p==='alles'&&k==='hoog'?4:k==='tickbestand'?6:/^ticks/.test(p)?5:PER.indexOf(p)
A.equal(DOEL.length,19);A.equal(ses.length,4)
const varianten=V.r.map(x=>({o:opzet(x),x})).filter(y=>y.o>=0).map(({o,x})=>[x[0]==='basis'?0:1,o,DOEL.indexOf(x[3]),per(x[4],x[5]),...x.slice(6).map(n)])
const J=csv('jaren.csv'),jaren=J.r.map(x=>[opzet([0,x[0],x[1]]),DOEL.indexOf(x[2]),...x.slice(3).map(n)]),R=csv('risico.csv'),k=q=>R.k.indexOf(q)
const risico=R.r.map(x=>[opzet([0,x[0],x[1]]),DOEL.indexOf(x[2]),+x[3].replace(',','.'),per(x[4],'echt'),...['te klein lot','netto %','gem. maand %','max terugval %'].map(q=>n(x[k(q)]))])
const tabel=f=>{const {k,r}=csv(f);return {kop:k,rijen:r.map(x=>x.map(n))}}
const g=csv('vergelijking.csv'),D={gemaakt:'2026-12-23',opzet:['Aziatische sessie','London Open','New York Open','Aandelenopening 09:30 New York','Azië een uur later'],doel:DOEL,periode:PER,jaar:Array.from({length:20},(_,i)=>2007+i),maat:V.k.slice(6),varianten,jaren,risicoMaat:['te klein lot','netto %','gem. maand %','max terugval %'],risico,
 kern:tabel('kern.csv'),filters:tabel('filters.csv'),walkforward:tabel('walkforward.csv'),montecarlo:tabel('montecarlo.csv'),uitvoering:tabel('uitvoering.csv'),vergelijking:g.r.map(x=>({naam:x[0],risico:x[1],kans:x.slice(2,6).map(Number),alle:+x[6],maand:x.slice(7,11).map(Number),kwijt:x.slice(11,15).map(Number)}))}
A.equal(varianten.length,5*19*7+5*19*6);A.equal(jaren.length,95);A.equal(risico.length,5*19*15);A.ok(jaren.every(x=>x[0]>=0));fs.writeFileSync(uit,JSON.stringify(D));console.log('varianten',varianten.length,'jaren',jaren.length,'risico',risico.length,'grootte',Math.round(fs.statSync(uit).size/1024)+' KB')
