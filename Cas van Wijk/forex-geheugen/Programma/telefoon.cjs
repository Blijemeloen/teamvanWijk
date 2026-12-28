'use strict';
// Meekijken op de telefoon. Staat uit tot de gebruiker het op de pc aanzet. Dan luistert het programma ook op het adres
// van de pc in de thuiswifi en, als Tailscale draait, op het Tailscale-adres. Alleen lezen en alleen met de sleutel uit de QR-code.
const http=require('node:http'),os=require('node:os'),crypto=require('node:crypto'),dgram=require('node:dgram'),QR=require('./QRCode');
const POORT_KOERS=+process.env.FOREX_TELEFOONPOORT||18772;
const thuis=ip=>/^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(ip),tail=ip=>{const[a,b]=ip.split('.').map(Number);return a===100&&b>=64&&b<128;};
// het adres waarmee de pc naar buiten gaat. Verbinden met UDP verstuurt niets.
const uitgang=()=>new Promise(ok=>{const s=dgram.createSocket('udp4');s.on('error',()=>{s.close();ok('');});s.connect(53,'192.0.2.1',()=>{const a=s.address().address;s.close();ok(a);});});
async function zoekAdressen(){
  if(process.env.FOREX_TESTADRES)return[{soort:'thuis',ip:process.env.FOREX_TESTADRES}]; // alleen voor test/test.cjs
  const lijst=Object.entries(os.networkInterfaces()).flatMap(([naam,l])=>(l||[]).filter(i=>i.family==='IPv4'&&!i.internal).map(i=>({naam,ip:i.address}))),weg=await uitgang();
  const huis=lijst.filter(x=>thuis(x.ip)&&!/virtual|vethernet|vmware|hyper-v|wsl|docker|vpn|zerotier|bluetooth/i.test(x.naam));
  const a=huis.find(x=>x.ip===weg)||huis[0],b=lijst.find(x=>tail(x.ip)&&/tailscale/i.test(x.naam));
  return[a&&{soort:'thuis',ip:a.ip},b&&{soort:'tailscale',ip:b.ip}].filter(Boolean);
}
const plaatje=tekst=>{const q=new QR(tekst.length>84?-1:5,0);q.addData(tekst);q.make();return q.modules.flatMap((r,y)=>r.map((aan,x)=>aan?`M${x} ${y}h1v1h-1z`:'')).join('');};

// bedien(req,res,{host,mag}) beantwoordt een aanvraag, bewaar(naam,data) en lees(naam) gaan over de eigen opslag.
// lokaal={poort,host()} opent dezelfde pagina ook op 127.0.0.1, voor het beveiligde https-adres van Tailscale (V27.57, voor meldingen).
// Het kantoor (V27.55) gebruikt dit ook voor de pagina Team op je telefoon: eigen poort, en met alleen='tailscale' nooit via wifi.
module.exports=function({bedien,bewaar,lees,poort:POORT=POORT_KOERS,alleen='',lokaal=null}){
  let s={aan:false,sleutel:''},fout='',rij=Promise.resolve([]);const open=new Map;
  const mag=req=>{const a=Buffer.from(String(req.headers.authorization||'')),b=Buffer.from('Bearer '+s.sleutel);return s.aan&&a.length===b.length&&crypto.timingSafeEqual(a,b);};
  const luister=(ip,poort=POORT,host=ip+':'+poort,naam=ip)=>new Promise(ok=>{
    const srv=http.createServer((req,res)=>{
      const van=(req.socket.remoteAddress||'').replace(/^::ffff:/,'');
      if(!thuis(van)&&!tail(van)&&!van.startsWith('127.'))return res.writeHead(403).end();
      bedien(req,res,{host,mag});
    });
    srv.on('error',e=>{fout=e.code==='EADDRINUSE'?`Poort ${poort} is bezet. Sluit een eerder START-venster.`:'De telefoonverbinding opent niet ('+e.code+').';open.delete(naam);ok();});
    srv.listen(poort,ip,()=>{open.set(naam,srv);ok();});
  });
  async function werk(){
    const a=s.aan?(await zoekAdressen()).filter(x=>!alleen||x.soort===alleen||process.env.FOREX_TESTADRES):[];fout='';
    const veilig=s.aan&&lokaal?.host()||'',extra=veilig&&'https '+veilig;
    for(const[ip,srv]of open)if(ip!==extra&&!a.some(x=>x.ip===ip)){open.delete(ip);srv.close();srv.closeAllConnections();}
    for(const x of a)if(!open.has(x.ip))await luister(x.ip);
    if(extra&&!open.has(extra))await luister('127.0.0.1',lokaal.poort,veilig,extra);
    return a.filter(x=>open.has(x.ip));
  }
  const ververs=()=>rij=rij.then(werk,werk); // nooit twee tegelijk
  async function stand(){
    const a=await ververs();
    const h=lokaal?.host()||'',v=s.aan&&h&&open.has('https '+h)?`https://${h}/#sleutel=${s.sleutel}`:'';
    return{aan:s.aan,fout,...(v&&{veilig:{url:v,qr:plaatje(v)}}),adressen:a.map(x=>{const url=`http://${x.ip}:${POORT}/#sleutel=${s.sleutel}`;return{soort:x.soort,url,qr:plaatje(url)};})};
  }
  // uitzetten gooit de sleutel weg: een oude code werkt daarna nooit meer
  async function zet(aan){s=aan?{aan,sleutel:s.sleutel||crypto.randomBytes(24).toString('base64url')}:{aan:false,sleutel:''};await bewaar('telefoon.json',s);return stand();}
  async function start(){
    const q=await lees('telefoon.json');if(q&&q.aan===true&&/^[\w-]{32}$/.test(q.sleutel))s={aan:true,sleutel:q.sleutel};
    setInterval(()=>{if(s.aan||open.size)ververs();},30000).unref(); // de pc kan een ander adres krijgen
    return(await ververs()).map(x=>x.ip+':'+POORT);
  }
  return{stand,zet,start};
};
