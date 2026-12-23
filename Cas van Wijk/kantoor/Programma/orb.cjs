'use strict'
// TVW-ORB in het kantoor (V27.47): live stand, logboek van de ORB-EA en het brein als apart proces met lage voorrang.
// Leest MT5-gegevens en plaatst zelf nooit een order. Alles wat hij bewaart staat in de TvW-map van MT5 (orb) en blijft dus bij een nieuwe versie.
const {fork}=require('node:child_process'),fs=require('node:fs/promises'),path=require('node:path'),os=require('node:os')
const O=require('./orb-motor.cjs'),L=require('./orb-live.cjs')
const map='orb',MIN=60000,PORTIE=40,RISICO=[.1,.25,.5,.75,1],NAAM=Object.fromEntries(Object.entries(L.CODE).map(([id,c])=>[c,O.SESSIES[id].naam]))
const standaard={doel:{soort:'rr',waarde:1},risicoPct:.25}
// Regels uit logboek-<rekening>.txt van de EA: B = besluit over een uitbraak, D = gesloten trade. De zoveelste D van een sessiedag hoort bij de zoveelste geopende B.
function logboek(tekst){
 const besluiten=[],open=new Map(),trades=[]
 for(const l of String(tekst||'').split(/\r?\n/)){
  const x=l.split(';')
  if(x[0]==='B'&&x.length>=15&&NAAM[x[2]]&&Math.abs(+x[5])===1){
   const b={t:+x[1]*1000,code:x[2],naam:NAAM[x[2]],dag:+x[3]*1000,signaal:+x[4]*1000,richting:+x[5],besluit:x[6],reden:x[7],instap:+x[8],stop:+x[10],doel:+x[11],lots:+x[12],risico:+x[13],spread:+x[14]}
   if(![b.t,b.dag,b.signaal,b.instap,b.stop,b.doel,b.lots,b.risico].every(Number.isFinite))continue
   besluiten.push(b);if(b.besluit==='geopend'){const k=b.code+b.dag;(open.get(k)||open.set(k,[]).get(k)).push(b)}
  }else if(x[0]==='D'&&x.length>=10){
   const m=x[3].match(/^TVW-ORB ([A-Z]{3}) (\d\d)(\d\d)(\d\d)$/),netto=+x[6]+ +x[7]+ +x[8];if(!m||!NAAM[m[1]]||!Number.isFinite(netto))continue
   const b=open.get(m[1]+Date.UTC(2000+ +m[2],+m[3]-1,+m[4]))?.shift()
   trades.push({uit:+x[1]*1000,code:m[1],naam:NAAM[m[1]],dag:Date.UTC(2000+ +m[2],+m[3]-1,+m[4]),richting:b?.richting||0,instap:+x[4],slot:+x[5],netto,R:b?.risico>0?netto/b.risico:null,einde:x[9]})
  }
 }
 const tel=T=>{const w=T.filter(x=>x.netto>0),plus=w.reduce((a,x)=>a+x.netto,0),min=T.reduce((a,x)=>a+Math.max(0,-x.netto),0),R=T.filter(x=>x.R!=null)
  return {n:T.length,winst:w.length,netto:plus-min,winstfactor:min>0?plus/min:null,R:R.length?R.reduce((a,x)=>a+x.R,0)/R.length:null}}
 return {besluiten,trades,totaal:tel(trades),sessies:Object.keys(NAAM).map(c=>({naam:NAAM[c],...tel(trades.filter(x=>x.code===c))})).filter(x=>x.n)}
}
function kaarsen(tekst){
 const K=[];for(const l of tekst.split(/\r?\n/)){const x=l.split(';');if(x[0]!=='M15')continue
  const [t,o,h,lg,c]=x.slice(1,6).map(Number);if(t>0&&[o,h,lg,c].every(y=>y>0)&&h>=Math.max(o,c)&&lg<=Math.min(o,c)&&!(K.length&&t*1000<=K.at(-1).t))K.push({t:t*1000,o,h,l:lg,c,v:+x[6]||0})}
 return K
}
module.exports=function({root,status,optionalRead,writeAtomic}){
 const hier=(...p)=>path.join(root,map,...p)
 let instelling=null,digits=2,kind=null,fout='',laatst=0,vorige=null
 async function mijn(){
  if(!instelling){let d=null;try{d=JSON.parse(await optionalRead(map,'instellingen.json')||'null')}catch{}
   instelling=d&&O.DOELEN.some(x=>x.soort===d.doel?.soort&&x.waarde===d.doel?.waarde)&&RISICO.includes(d.risicoPct)?{doel:{soort:d.doel.soort,waarde:d.doel.waarde},risicoPct:d.risicoPct}:standaard}
  return instelling
 }
 async function instellen(o){
  if(!O.DOELEN.some(x=>x.soort===o.doel?.soort&&x.waarde===o.doel?.waarde))throw Error('Kies een winstdoel uit de lijst.')
  if(!RISICO.includes(o.risicoPct))throw Error('Kies een risico uit de lijst.')
  const n={doel:{soort:o.doel.soort,waarde:o.doel.waarde},risicoPct:o.risicoPct}
  await writeAtomic(map,'instellingen.json',JSON.stringify(n));instelling=n;return n
 }
 // De ORB-EA schrijft elke seconde stand-<rekening>.json. Staan er meer, dan telt de nieuwste.
 async function leesEa(nu){
  let namen=[];try{namen=(await fs.readdir(hier())).filter(f=>/^stand-\d{1,20}\.json$/.test(f))}catch(e){if(e.code!=='ENOENT')throw e}
  const S=(await Promise.all(namen.map(async f=>L.leesEa(await optionalRead(map,f),nu)))).filter(Boolean).sort((a,b)=>b.tijd-a.tijd)
  return {ea:S[0]||null,aantal:S.filter(x=>x.vers).length}
 }
 let log={sleutel:'',uit:null}
 async function leesLog(rekening){
  if(!rekening)return null
  const naam='logboek-'+rekening+'.txt';let s;try{s=await fs.stat(hier(naam))}catch(e){if(e.code==='ENOENT')return null;throw e}
  const sleutel=naam+s.mtimeMs+'/'+s.size;if(log.sleutel!==sleutel)log={sleutel,uit:logboek(await optionalRead(map,naam))}
  return log.uit
 }
 async function live(){
  const nu=Date.now(),t=await status(false),[tekst,schijf,{ea,aantal},keuze]=await Promise.all([optionalRead('candles','XAUUSD.txt'),fs.stat(path.join(root,'candles','XAUUSD.txt')).catch(()=>null),leesEa(nu),mijn()])
  const q=t.quotes.XAUUSD||null;if(q)digits=q.digits
  const uit=L.live({nu,K:kaarsen(tekst),geschreven:schijf?Math.min(schijf.mtimeMs,nu):0,q,quotes:t.quotes,ea,rekening:t.connected&&t.equity>0?{vermogen:t.equity,valuta:t.currency}:null,instelling:keuze}),lg=await leesLog(ea?.rekening)
  // Na een herstart weet de EA zijn eigen instap niet meer. Die staat in zijn logboek.
  for(const s of uit.sessies)if(s.bron==='ea'&&!s.trade&&s.richting){const b=lg?.besluiten.findLast(b=>b.code===L.CODE[s.id]&&b.dag===s.dag&&b.signaal===s.signaal);if(b)s.trade={richting:b.richting,instap:b.instap,stop:b.stop,doel:b.doel,lots:b.lots,risico:b.risico,reden:'',echt:b.besluit==='geopend',euro:b.risico>0&&uit.geld?.valuta==='EUR'?b.risico:null}}
  const {sessies,...kort}=ea||{}
  return {...uit,ea:ea?kort:null,aantal,keuze,mt5:{verbonden:!!t.connected,reden:t.reason||'',demo:t.demo,rekening:t.connected?t.account:null},
   log:lg?{totaal:lg.totaal,sessies:lg.sessies,besluiten:lg.besluiten.slice(-12).reverse(),trades:lg.trades.slice(-12).reverse()}:null}
 }
 // ---- brein: elk uur een kort los proces, dat hooguit een paar seconden rekent met lagere voorrang dan de handel
 function denk(aantal=PORTIE){
  if(kind)return false
  laatst=Date.now();fout=''
  const {TVW_ALPHA_KEY,...env}=process.env // sleutels van het kantoor gaan niet mee
  const k=kind=fork(path.join(__dirname,'orb-proces.cjs'),[root,String(aantal),String(digits)],{env,stdio:['ignore','ignore','pipe','ipc']});let klaar=false
  try{os.setPriority(k.pid,os.constants.priority.PRIORITY_BELOW_NORMAL)}catch{}
  const stop=setTimeout(()=>k.kill(),120000);stop.unref()
  k.stderr.on('data',x=>{fout=String(x).trim().split('\n')[0].slice(0,200)})
  k.on('message',x=>{klaar=true;vorige={at:Date.now(),...x}})
  const weg=()=>{clearTimeout(stop);if(kind===k)kind=null;if(!klaar&&!fout)fout='Het brein stopte onverwacht.'}
  k.on('error',e=>{fout=e.message;weg()});k.on('exit',weg)
  return true
 }
 async function brein(){
  let toon=null;try{const j=JSON.parse(await optionalRead(map,'brein.json')||'null');if(j?.toon)toon={...j.toon,getest:j.getest,door:j.door,kruis:j.kruis}}catch{}
  return {bezig:!!kind,fout,laatst,vorige,volgende:laatst?laatst+60*MIN:0,portie:PORTIE,toon}
 }
 // Regel voor de pagina Controle.
 async function controle(){
  const x=await live(),b=await brein(),uitval=b.fout&&!b.bezig?' Het brein meldt: '+b.fout:'',E=x.ea
  if(!E)return {naam:'TVW-ORB',stand:uitval?'let':'goed',tekst:'De ORB-EA draait niet. Het kantoor volgt de uitbraken zelf en plaatst er geen trades op.'+uitval,doe:''}
  if(!E.vers)return {naam:'TVW-ORB',stand:'let',tekst:'De ORB-EA geeft geen teken meer sinds '+new Date(E.tijd).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})+'.'+uitval,doe:'Kijk in MT5 of TVW-ORB nog op een goudgrafiek staat. Gebruik je hem niet meer, dan is dit goed.'}
  return {naam:'TVW-ORB',stand:x.verschil.length||uitval?'let':'goed',tekst:(E.handelt?'De ORB-EA handelt op demo '+E.rekening+'.':'De ORB-EA draait: '+(E.waarom||'kijkt mee')+'.')+(x.verschil.length?' '+x.verschil.join(' '):'')+uitval,doe:x.verschil.length?'Controleer of beide EA\'s op dezelfde broker staan.':''}
 }
 function start(){
  setTimeout(()=>denk(),20000).unref()
  setInterval(()=>{if(Date.now()-laatst>=60*MIN)denk()},MIN).unref()
 }
 process.on('exit',()=>{if(kind)kind.kill()})
 return {live,brein,denk,instellen,controle,start}
}
module.exports.logboek=logboek
module.exports.kaarsen=kaarsen
