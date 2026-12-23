'use strict'
// Brein van TVW-ORB als apart proces met lage voorrang: het start, werkt het register bij, onderzoekt een portie eigen regels, bewaart alles en stopt weer.
// node orb-proces.cjs <TvW-map> <aantal nieuwe regels> [decimalen van goud]. Leest koersen, schrijft alleen in TvW/orb en plaatst nooit een order.
const fs=require('node:fs'),path=require('node:path')
const O=require('./orb-motor.cjs'),B=require('./orb-boek.cjs'),H=require('./orb-brein.cjs')
const {DAG,M15,DOELEN}=O,WEEK=7*DAG
const LIVE={azie:'AZI',londen:'LON',newyork:'NYK',beurs:'BRS'}
const datum=t=>+new Date(t).toISOString().slice(0,10).replace(/-/g,''),ms=d=>Date.UTC(Math.floor(d/1e4),Math.floor(d/100)%100-1,d%100)
const zondag=t=>{const d=Math.floor(t/DAG)*DAG;return d-new Date(d).getUTCDay()*DAG}
const lees=f=>{try{return fs.readFileSync(f,'utf8')}catch(e){if(e.code==='ENOENT')return '';throw e}}
const json=f=>{try{return JSON.parse(lees(f)||'null')}catch{return null}}
function schrijf(f,x){const t=f+'.'+process.pid+'.tmp';fs.writeFileSync(t,x);try{fs.renameSync(t,f)}finally{fs.rmSync(t,{force:true})}}
// Lange goudhistorie van TeamVanWijk (gesloten M15-candles, UTC, spread in brokerpunten). Volume staat daar niet in en komt uit de live candles.
function candles(root,digits,volume){
 const punt=10**-digits,K=[]
 for(const l of lees(path.join(root,'candles','XAUUSD-lang.txt')).split(/\r?\n/)){
  const x=l.split(';');if(x[0]!=='M15')continue
  const [t,o,h,lg,c]=x.slice(1,6).map(Number),sp=+x[6]
  if(!(t>0)||![o,h,lg,c].every(y=>y>0)||h<Math.max(o,c)||lg>Math.min(o,c)||K.length&&t*1000<=K.at(-1).t)continue
  K.push({t:t*1000,o,h,l:lg,c,v:volume[t]||0,s:Math.max(sp>=0?sp*punt:0,.08)})
 }
 return K
}
// Volume van de laatste dagen onthouden: de live candles gaan maar anderhalve dag terug, een uitbraak wordt soms pas later vastgelegd.
function volumes(root,map,nu){
 const f=path.join(map,'volume.json'),v=json(f)||{};let nieuw=0
 const M=lees(path.join(root,'candles','XAUUSD.txt')).split(/\r?\n/).map(l=>l.split(';')).filter(x=>x[0]==='M15'&&+x[1]>0&&+x[6]>=0)
 for(const x of M.slice(0,-1))if(v[x[1]]!==+x[6]){v[x[1]]=+x[6];nieuw++}
 for(const t of Object.keys(v))if(t*1000<nu-12*DAG)delete v[t]
 if(nieuw)schrijf(f,JSON.stringify(v))
 return v
}
// Groot dollarnieuws van elke week dat het kantoor de agenda had. Weken zonder agenda heten onbekend, niet 'geen nieuws'.
function nieuws(root,map,nu,vanaf){
 const f=path.join(map,'nieuws.json'),d=json(f)||{},weken=new Set(d.weken||[]),tijden=new Set(d.tijden||[]),a=json(path.join(root,'kantoor-hulp','agenda.json')),voor=weken.size+tijden.size
 const L=(Array.isArray(a?.lijst)?a.lijst:[]).map(e=>({t:Date.parse(e?.date),groot:e?.impact==='High'&&e?.country==='USD'})).filter(e=>e.t>0)
 if(L.length){weken.add(zondag(L.map(e=>e.t).sort((p,q)=>p-q)[L.length>>1]));for(const e of L)if(e.groot)tijden.add(e.t)}
 if(weken.size+tijden.size!==voor)schrijf(f,JSON.stringify({weken:[...weken].sort((p,q)=>p-q),tijden:[...tijden].sort((p,q)=>p-q)}))
 const gaten=[];for(let w=zondag(vanaf);w<=nu;w+=WEEK)if(!weken.has(w))gaten.push([w,w+WEEK])
 return {tijden:[...tijden].sort((p,q)=>p-q),gaten}
}
const kort=r=>r&&{n:r.n,m:r.m,win:r.win,pf:r.pf===Infinity?null:r.pf,t:r.t}
function werk(root,aantal,digits=2,nu=Date.now()){
 const map=path.join(root,'orb');fs.mkdirSync(map,{recursive:true})
 const historie=lees(path.join(__dirname,'orb-historie.csv')),begin=json(path.join(__dirname,'orb-stand.json')),H0=B.lees(historie),tot=H0.at(-1).dag,vanaf=ms(tot)+DAG,fouten=[]
 // 1. Register: elke nieuwe uitbraak die helemaal is uitgespeeld komt er een keer bij, met prijzen. Er wordt nooit iets herschreven.
 const reg=path.join(map,'register.csv'),oud=lees(reg),al=new Set(B.lees(oud).map(r=>r.dag+'-'+r.opzet)),K=candles(root,digits,volumes(root,map,nu)),nws=nieuws(root,map,nu,vanaf)
 const nieuw=K.length?B.maak(K,{lengte:M15,van:vanaf,nieuws:nws.tijden,nieuwsGaten:nws.gaten}).filter(r=>!al.has(r.dag+'-'+r.opzet)):[]
 if(nieuw.length)fs.appendFileSync(reg,(oud?(oud.endsWith('\n')?'':'\r\n'):B.KOP.join(';')+'\r\n')+nieuw.map(r=>B.regel(r)+'\r\n').join(''))
 const register=B.lees(lees(reg)).filter(r=>r.dag>tot),boek=[...H0,...register].sort((a,b)=>a.dag-b.dag||(a.signaal||0)-(b.signaal||0)||a.opzet-b.opzet)
 // 2. Beginstand van het brein: de laatste eigen stand, anders wat er met het onderzoek is meegeleverd.
 let st=json(path.join(map,'brein.json')),gz=null;if(st&&(st.versie!==1||!Array.isArray(st.volgers)||!(st.getest>0))){fouten.push('De stand van het brein was onleesbaar. Het begint opnieuw bij de meegeleverde stand.');st=null}
 try{if(st){const b=fs.readFileSync(path.join(map,'gezien.bin'));gz=new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+(b.length>>2<<2)))}}catch{}
 const s=st||begin;if(!gz){const b=fs.readFileSync(path.join(__dirname,'orb-gezien.bin'));gz=new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+(b.length>>2<<2)))}
 const Z=H.Zoeker(boek,{zaad:s.zaad,getest:s.getest,door:s.door,kruis:s.kruis,top:s.top,gezien:gz})
 // 3. Nieuwe regels bedenken en toetsen. Elke geteste regel gaat met zijn uitslag in hypothesen-<jaar>.csv.
 const dag=new Date(nu).toISOString().slice(0,10),laatste=boek.at(-1).dag,goed=[],regels=[],recent=[],g=x=>x==null||!Number.isFinite(x)?'':x.toFixed(3)
 Z.stap(aantal,(k,r)=>{const u=['niet door training','training goed, validatie niet','validatie goed, test niet','goed in alle drie de perioden'][r.stap];if(r.stap===3)goed.push(r)
  regels.push([dag,H.tekst(r.h).replace(/;/g,','),r.training.n,g(r.training.m),g(r.training.t),r.validatie.n,g(r.validatie.m),r.test.n,g(r.test.m),u].join(';'));recent.push({dag,tekst:H.tekst(r.h),training:kort(r.training),validatie:kort(r.validatie),test:kort(r.test),uitslag:u})})
 if(regels.length){const f=path.join(map,'hypothesen-'+dag.slice(0,4)+'.csv');fs.appendFileSync(f,(fs.existsSync(f)?'':'dag;regel;training n;training R;training t;validatie n;validatie R;test n;test R;uitslag\r\n')+regels.join('\r\n')+'\r\n')}
 // 4. Gevolgde regels beoordelen op uitbraken die er bij het vastleggen nog niet waren.
 const proef=[],gevalideerd=[],klaar=Array.isArray(s.klaar)?s.klaar.slice(-200):[]
 for(const v of s.volgers||[]){const o=H.oordeel(Z.k,v),x={h:v.h,vastgelegd:v.vastgelegd,gevalideerd:v.gevalideerd||null}
  if(x.gevalideerd||o.stand==='gevalideerd'){if(o.m>0){x.gevalideerd=x.gevalideerd||laatste;gevalideerd.push(x)}else klaar.push({tekst:H.tekst(v.h),dag:laatste,uitslag:'ingetrokken: na de validatie alsnog verlies',nieuw:kort(o)})}
  else if(o.stand==='afgewezen')klaar.push({tekst:H.tekst(v.h),dag:laatste,uitslag:'afgewezen op nieuwe uitbraken',nieuw:kort(o)})
  else proef.push(x)}
 // 5. Vrije plekken vullen met regels die in alle drie de perioden goed waren. Vastgelegd op de laatste uitbraak: het oordeel komt van wat daarna gebeurt.
 const reserve=[...(s.reserve||[]).map(h=>({h})),...goed].slice(-60),al2=[...gevalideerd,...proef]
 const erbij=H.kiesVolgers(Z.k,reserve,al2,H.EIS.volgen+gevalideerd.length).map(x=>({h:x.h,vastgelegd:laatste,gevalideerd:null}));proef.push(...erbij)
 const weg=new Set([...proef,...gevalideerd].map(x=>H.sleutel(x.h))),toon=x=>{const r=Z.toets(x.h),o=H.oordeel(Z.k,x);return {tekst:H.tekst(x.h),vastgelegd:x.vastgelegd,gevalideerd:x.gevalideerd,training:kort(r?.training),validatie:kort(r?.validatie),test:kort(r?.test),nieuw:kort(o),volgende:o.volgende||null}}
 // 6. Alleen gevalideerde regels gaan naar de EA. Die gebruikt ze pas als KennisVanBrein aan staat, en alleen om trades tegen te houden.
 const kennis=gevalideerd.flatMap(({h})=>(h.o<0?[0,1,2,3]:[h.o]).map(n=>{const o=B.OPZET[n],d=DOELEN[h.j];return [LIVE[o.id],O.SESSIES[o.id].start+o.schuif,d.soort,d.waarde,h.v.map(x=>x.join('')).join(',')].join(';')}))
 const z=Z.stand(),uit={versie:1,at:nu,zaad:z.zaad,getest:z.getest,door:z.door,kruis:z.kruis,top:z.top,volgers:[...gevalideerd,...proef],reserve:reserve.filter(x=>!weg.has(H.sleutel(x.h))).map(x=>x.h).slice(-20),klaar,
  toon:{at:nu,boek:{historie:H0.length,nieuw:register.length,tot,laatste,erbij:nieuw.length,candles:K.length},begin:begin.getest,vandaag:st&&st.dagTeller?.dag===dag?st.dagTeller.n+regels.length:regels.length,vragen:H.vragen(boek,H.D1,tot+1),gevalideerd:gevalideerd.map(toon),proef:proef.map(toon),klaar:klaar.slice(-10).reverse(),
   beste:z.top[0]?{...toon({h:z.top[0].h,vastgelegd:laatste}),toeval:Z.toeval(z.top[0].t)}:null,recent:recent.slice(-15).reverse(),uitbraken:register.slice(-12).reverse().map(r=>({dag:r.dag,opzet:B.OPZET[r.opzet].naam,richting:r.richting,vals:r.vals,mfe:r.mfe,mae:r.mae,R:r.R[H.D1]})),eis:H.EIS,fouten}}
 uit.dagTeller={dag,n:uit.toon.vandaag}
 schrijf(path.join(map,'gezien.bin'),Buffer.from(Uint32Array.from(Z.gezien).buffer));schrijf(path.join(map,'brein.json'),JSON.stringify(uit));schrijf(path.join(map,'kennis.txt'),['1',Math.floor(nu/1000),kennis.length].join(';')+'\r\n'+kennis.map(x=>x+'\r\n').join(''))
 return {erbij:nieuw.length,getest:z.getest,proef:proef.length,gevalideerd:gevalideerd.length,fouten}
}
module.exports={werk,candles,datum}
if(require.main===module){try{const r=werk(process.argv[2],Math.max(0,Math.min(20000,+process.argv[3]||0)),+process.argv[4]||2);process.send?.(r);if(!process.send)console.log(r)}catch(e){console.error(e.message);process.exit(1)}}
