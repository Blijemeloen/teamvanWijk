'use strict';
// Forex-geheugen: lokale server. Leest alleen de kaarsbestanden die de EA TeamVanWijk elke minuut klaarzet.
// Plaatst geen orders, wijzigt niets in MT5 of het kantoor en stuurt niets naar internet.
const http=require('node:http'),fs=require('node:fs/promises'),path=require('node:path'),vm=require('node:vm'),K=require('./kern.js');
const poort=+process.env.FOREX_POORT||18771,origin='http://127.0.0.1:'+poort,appdata=process.env.APPDATA;
if(!appdata){console.error('Windows APPDATA is niet beschikbaar.');process.exit(1);}
const PAREN='EURUSD USDJPY EURJPY GBPUSD GBPJPY AUDUSD NZDUSD USDCAD USDCHF EURGBP'.split(' ');
const bron=path.join(appdata,'MetaQuotes','Terminal','Common','Files','TvW','candles');
const opslag=path.join(process.env.LOCALAPPDATA||appdata,'ForexGeheugen');
const PAGINA={'/':['index.html','text/html'],'/kern.js':['kern.js','text/javascript'],'/grafiek.js':['grafiek.js','text/javascript'],'/pagina.js':['pagina.js','text/javascript'],'/geheugen/kansen.js':['geheugen/kansen.js','text/javascript']};
for(const p of PAREN)PAGINA[`/geheugen/${p}.js`]=[`geheugen/${p}.js`,'text/javascript'];
const stand={};let log=[],bezig=false;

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
  n+=K.uitslagen(log,g);
  if(m)await bewaar(paar+'.json',{basis:g.basis,groei:g.groei()});
  if(n){log=log.sort((a,b)=>a.t-b.t).slice(-500);await bewaar('logboek.json',log);}
  return true;
}
async function ronde(){
  if(bezig)return;bezig=true;
  try{for(const p of PAREN)await werkBij(p);}catch(e){console.error('Bijwerken lukte niet:',e.message);}finally{bezig=false;}
}
function antwoord(){
  const paren={};for(const p of PAREN){const x=stand[p];paren[p]={prijs:x.prijs,tijd:x.tijd,balk:x.balk||null,dag:x.dag||null,groei:x.g.groei()};}
  return{nu:Date.now(),paren,log};
}
const kop=type=>({'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',
  'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"});
const server=http.createServer(async(req,res)=>{
  const stuur=(code,type,data)=>{res.writeHead(code,kop(type));res.end(data);};
  try{
    if(req.headers.host!=='127.0.0.1:'+poort)return stuur(403,'text/plain','Gebruik '+origin);
    if(req.method!=='GET')return stuur(405,'text/plain','Alleen lezen.');
    const route=new URL(req.url,origin).pathname,f=PAGINA[route];
    if(route==='/stand')return stuur(200,'application/json',JSON.stringify(antwoord()));
    if(f)return stuur(200,f[1],await fs.readFile(path.join(__dirname,f[0])));
    stuur(404,'text/plain','Onbekende pagina.');
  }catch(e){if(!res.headersSent)stuur(500,'text/plain','Er ging iets mis.');console.error(e.message);}
});
server.on('error',e=>{console.error(e.code==='EADDRINUSE'?'Forex-geheugen draait al. Open '+origin:e.message);process.exit(1);});
(async()=>{
  for(const p of PAREN)await laad(p);
  log=await lees('logboek.json')||[];await ronde();
  const live=PAREN.filter(p=>stand[p].prijs).length;
  server.listen(poort,'127.0.0.1',()=>{
    console.log('Forex-geheugen | '+origin+' | Houd dit venster open.');
    console.log(live?`Koersen uit MT5 voor ${live} van de ${PAREN.length} paren.`:'Nog geen koersen uit MT5. Zet MT5 aan met de EA TeamVanWijk en AlleenMeekijken op false. Het geheugen werkt ook zonder.');
    setInterval(ronde,+process.env.FOREX_RONDE||5000);
    if(process.platform==='win32'&&process.argv.includes('--open')){
      const b=require('node:child_process').spawn('explorer.exe',[origin],{stdio:'ignore',detached:true});b.on('error',()=>console.log('Open zelf '+origin));b.unref();
    }
  });
})().catch(e=>{console.error(e.message);process.exit(1);});
