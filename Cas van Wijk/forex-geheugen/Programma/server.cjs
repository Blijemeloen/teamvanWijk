'use strict';
// Forex-geheugen: lokale server. Leest alleen wat de EA TeamVanWijk klaarzet: elke 3 seconden de koers en elke minuut de kaarsen.
// Plaatst geen orders, wijzigt niets in MT5 of het kantoor en stuurt niets naar internet. Rekeninggegevens gaan nooit verder.
const http=require('node:http'),fs=require('node:fs/promises'),path=require('node:path'),vm=require('node:vm'),zlib=require('node:zlib'),K=require('./kern.js');
const poort=+process.env.FOREX_POORT||18771,origin='http://127.0.0.1:'+poort,appdata=process.env.APPDATA;
if(!appdata){console.error('Windows APPDATA is niet beschikbaar.');process.exit(1);}
const PAREN='EURUSD USDJPY EURJPY GBPUSD GBPJPY AUDUSD NZDUSD USDCAD USDCHF EURGBP'.split(' ');
const tvw=path.join(appdata,'MetaQuotes','Terminal','Common','Files','TvW'),bron=path.join(tvw,'candles');
const opslag=path.join(process.env.LOCALAPPDATA||appdata,'ForexGeheugen');
const PAGINA={'/':['index.html','text/html']};
for(const f of['kern.js','grafiek.js','koers.js','pagina.js',...['kansen',...PAREN].map(p=>`geheugen/${p}.js`)])PAGINA['/'+f]=[f,'text/javascript'];
PAGINA['/icoon.png']=['icoon.png','image/png'];
const KANTOOR='http://127.0.0.1:18764'; // het Team van Wijk-kantoor op deze pc mag de pagina onder Koers tonen, verder niemand
const stand={};let log=[],klaar=false,bezig=false,versie=Date.now(),live={tijd:0,verbonden:false,q:{}};

async function bewaar(naam,data){
  const f=path.join(opslag,naam),tmp=f+'.tmp';await fs.mkdir(opslag,{recursive:true});
  await fs.writeFile(tmp,JSON.stringify(data));await fs.rename(tmp,f);
}
async function lees(naam){try{return JSON.parse(await fs.readFile(path.join(opslag,naam),'utf8'));}catch{return null;}}
async function laad(paar){
  const c={window:{}};vm.runInNewContext(await fs.readFile(path.join(__dirname,'geheugen',paar+'.js'),'utf8'),c,{timeout:5000});
  const vast=JSON.parse(JSON.stringify(c.window.GEHEUGEN[paar])),oud=await lees(paar+'.json');
  const g=K.Geheugen.van(vast,oud&&oud.basis===vast.s.tot?oud.groei:null);
  stand[paar]={g,tijd:0,prijs:null,gezien:0};
}
const uur=t=>new Date(t).toLocaleTimeString('nl-NL',{hour:'2-digit',minute:'2-digit'});
function meld(g,k,r,t,dag,live){
  const nieuw=K.noteer(log,g,k,r,t,dag,live);
  if(live)for(const x of nieuw)console.log(uur(t),g.paar,x.soort==='niveau'?`staat op sterk niveau ${(k*K.G*g.pip).toFixed(g.pip>.001?2:4)} (${x.n} keer gedraaid)`:`raakt een vers ${x.tf}-orderblock`);
  return nieuw.length;
}
async function werkBij(paar){
  const x=stand[paar],f=path.join(bron,paar+'.txt');let st;
  try{st=await fs.stat(f);}catch{return false;}
  if(st.mtimeMs===x.gezien)return false;
  let tekst;try{tekst=await fs.readFile(f,'utf8');}catch{return false;} // de EA vervangt het bestand net: volgende ronde opnieuw
  const q=K.leesKaarsen(tekst);if(!q||!q.frames.M5||!q.frames.M5.length)return false;
  x.gezien=st.mtimeMs;
  const{frames,verschuiving}=q,nu=frames.M5[frames.M5.length-1],g=x.g,utc=ts=>(ts-verschuiving)*1000;let n=0,m=0;
  g.opBezoek=(k,r,ts)=>{n+=meld(g,k,r,utc(ts),Math.floor(ts/K.DAG),false);};
  for(const b of K.keten(frames,g.s.tot,nu[0])){g.balk(...b);m++;}
  g.opBezoek=null;
  x.prijs=nu[4];x.tijd=st.mtimeMs;x.balk=[nu[0],nu[1],nu[2],nu[3],nu[4]];
  const laatste=frames.D1[frames.D1.length-1];x.dag=[Math.floor(laatste[0]/K.DAG),...laatste.slice(1)];
  if(nu[0]>=g.s.tot)for(const[k,r]of g.kijk(nu[2],nu[3]))n+=meld(g,k,r,Date.now(),Math.floor(nu[0]/K.DAG),true);
  n+=K.uitslagen(log,g);if(m||n)versie++;
  if(m)await bewaar(paar+'.json',{basis:g.basis,groei:g.groei()});
  if(n){log=log.sort((a,b)=>a.t-b.t).slice(-500);await bewaar('logboek.json',log);}
  return true;
}
async function ronde(){
  if(bezig)return;bezig=true;
  try{for(const p of PAREN)await werkBij(p);}catch(e){console.error('Bijwerken lukte niet:',e.message);}finally{bezig=false;}
}
// het geheugen zoals het nu is. heeft = {paar: tot} van de pagina: wat die al kent gaat niet opnieuw mee
function antwoord(heeft){
  const paren={};for(const p of PAREN){const x=stand[p];paren[p]={prijs:x.prijs,tijd:x.tijd,balk:x.balk||null,dag:x.dag||null,...(+heeft.get(p)===x.g.s.tot?{}:{groei:x.g.groei()})};}
  return{nu:Date.now(),versie,paren,log};
}
// live koers: alleen opnieuw lezen als de EA het bestand vernieuwde
async function koersen(){
  try{const f=path.join(tvw,'status.txt'),t=(await fs.stat(f)).mtimeMs;if(t!==live.tijd){const q=K.leesKoersen(await fs.readFile(f,'utf8'),PAREN);if(q)live={tijd:t,...q};}}catch{} // de EA vervangt het bestand net, of MT5 staat uit
  return{nu:Date.now(),...live,kaarsen:Object.fromEntries(PAREN.map(p=>[p,stand[p].gezien])),versie};
}
async function kaarsen(p){
  try{const f=path.join(bron,p+'.txt'),t=(await fs.stat(f)).mtimeMs,q=K.leesKaarsen(await fs.readFile(f,'utf8'));return q?{tijd:t,...q}:{tijd:0};}catch{return{tijd:0};}
}
const kop=kader=>({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Vary':'Accept-Encoding',
  'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors "+kader});
const vast=new Map; // pagina's en geheugen, ingepakt voor de telefoon
// lokaal: de pc zelf. Anders de telefoon: de pagina mag, maar gegevens alleen met de sleutel (mag)
async function bedien(req,res,{host,mag,lokaal}){
  const KOP=kop(lokaal?KANTOOR:"'none'"),klein=/\bgzip\b/.test(req.headers['accept-encoding']||''),GZ={'Content-Encoding':'gzip'};
  const stuur=(code,type,data,extra)=>{res.writeHead(code,{...KOP,'Content-Type':type.startsWith('image')?type:type+'; charset=utf-8','Cache-Control':'no-store',...extra});res.end(data);};
  const json=x=>{const t=JSON.stringify(x);if(klein&&t.length>1400)stuur(200,'application/json',zlib.gzipSync(t),GZ);else stuur(200,'application/json',t);};
  try{
    if(req.headers.host!==host)return stuur(403,'text/plain','Gebruik http://'+host);
    const url=new URL(req.url,'http://'+host),route=url.pathname,f=PAGINA[route];
    if(lokaal&&route==='/telefoon'&&req.method==='POST'){
      if(req.headers.origin!=='http://'+host||!/^application\/json\b/.test(req.headers['content-type']||''))return stuur(403,'text/plain','Alleen vanuit het programma zelf.');
      let t='';for await(const x of req){t+=x;if(t.length>200)return stuur(413,'text/plain','Te lang.');}
      let aan;try{aan=JSON.parse(t).aan;}catch{}if(typeof aan!=='boolean')return stuur(400,'text/plain','Onbekende keuze.');
      return json(await telefoon.zet(aan));
    }
    if(req.method!=='GET')return stuur(405,'text/plain','Alleen lezen.');
    if(f){
      const b=path.join(__dirname,f[0]),s=await fs.stat(b),merk=`"${s.size}-${s.mtimeMs}"`;
      if(req.headers['if-none-match']===merk){res.writeHead(304,{...KOP,ETag:merk,'Cache-Control':'no-cache'});return res.end();}
      let v=vast.get(b);if(!v||v.merk!==merk){const data=await fs.readFile(b);v={merk,data,gz:zlib.gzipSync(data)};vast.set(b,v);}
      return stuur(200,f[1],klein?v.gz:v.data,{ETag:merk,'Cache-Control':'no-cache',...(klein?GZ:{})});
    }
    if(!lokaal&&!mag(req))return stuur(401,'text/plain','Scan de QR-code op je pc opnieuw.');
    if(route==='/live')return json(await koersen());
    if(route==='/stand')return json(antwoord(url.searchParams));
    if(route.startsWith('/kaarsen/')&&PAREN.includes(route.slice(9)))return json(await kaarsen(route.slice(9)));
    if(lokaal&&route==='/telefoon')return json(await telefoon.stand());
    stuur(404,'text/plain','Onbekende pagina.');
  }catch(e){if(!res.headersSent)stuur(500,'text/plain','Er ging iets mis.');else res.end();console.error(e.message);}
}
// het kantoor opent de pagina via localhost: dan geeft de browser haar een eigen proces, los van de handel
const server=http.createServer((req,res)=>klaar?bedien(req,res,{host:(req.headers.host==='localhost:'+poort?'localhost:':'127.0.0.1:')+poort,lokaal:true}):res.writeHead(503,{'Content-Type':'text/plain; charset=utf-8'}).end('Het geheugen laadt nog.'));
const telefoon=require('./telefoon.cjs')({bedien,bewaar,lees});
server.on('error',e=>{console.error(e.code==='EADDRINUSE'?'Forex-geheugen draait al. Open '+origin:e.message);process.exit(1);});
// eerst de poort, dan pas het geheugen: zo schrijven nooit twee programma's tegelijk in dezelfde bestanden
server.listen(poort,'127.0.0.1',async()=>{
  try{
    for(const p of PAREN)await laad(p);
    log=await lees('logboek.json')||[];await ronde();klaar=true;
    const aantal=PAREN.filter(p=>stand[p].prijs).length,mee=await telefoon.start();
    console.log('Forex-geheugen | '+origin+' | Houd dit venster open.');if(mee.length)console.log('Je telefoon kan meekijken via '+mee.join(' en ')+'.');
    console.log(aantal?`Koersen uit MT5 voor ${aantal} van de ${PAREN.length} paren.`:'Nog geen koersen uit MT5. Zet MT5 aan met de EA TeamVanWijk en AlleenMeekijken op false. Het geheugen werkt ook zonder.');
    setInterval(ronde,+process.env.FOREX_RONDE||5000);if(process.send)process.send('klaar');
    if(process.platform==='win32'&&process.argv.includes('--open')){
      const b=require('node:child_process').spawn('explorer.exe',[origin],{stdio:'ignore',detached:true});b.on('error',()=>console.log('Open zelf '+origin));b.unref();
    }
  }catch(e){console.error(e.message);process.exit(1);}
});
process.on('disconnect',()=>process.exit(0)); // gestart door het kantoor en dat is nu gesloten
