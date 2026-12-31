'use strict';
// V27.57: een melding op je telefoon bij elke trade, zonder extra app en zonder MetaTrader. Het kantoor kijkt elke 10 seconden welke trades nieuw of dicht zijn
// en stuurt dat naar de meldingendienst van je eigen telefoon (Apple, Google, Mozilla of Microsoft). De inhoud is versleuteld: alleen jouw telefoon kan hem lezen
// (RFC 8291 en RFC 8292). Dit deel leest alleen het rekeningoverzicht en kan niets handelen.
// V27.58: ook een melding als het team stilstaat (en als het weer draait), en elke dag om 20.00 uur een kort dagbericht.
const crypto=require('node:crypto'), fs=require('node:fs'), path=require('node:path'), {execFile}=require('node:child_process');
const b64=x=>Buffer.from(x).toString('base64url'), uit64=x=>Buffer.from(String(x),'base64url'), BESTAND='telefoon-melding.json', MAX=5, STIL=6e5, DAGUUR=20;
const nederland=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Amsterdam',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
const nl=t=>{const [dag,tijd]=nederland.format(t).split(' ');return {dag,tijd:tijd.replace(':','.'),uur:+tijd.slice(0,2)};};
// Alleen echte meldingendiensten. Zo kan niemand het kantoor naar een ander adres laten sturen.
const DIENST=/^(fcm\.googleapis\.com|([a-z0-9-]+\.)*push\.apple\.com|([a-z0-9-]+\.)*push\.services\.mozilla\.com|([a-z0-9-]+\.)*notify\.windows\.com)$/;

function versleutel(tekst,p256dh,auth,ecdh,salt=crypto.randomBytes(16)){
  if(!ecdh){ecdh=crypto.createECDH('prime256v1');ecdh.generateKeys();}
  const mijn=ecdh.getPublicKey(),zijn=uit64(p256dh),hkdf=(z,k,i,n)=>Buffer.from(crypto.hkdfSync('sha256',k,z,i,n));
  const ikm=hkdf(uit64(auth),ecdh.computeSecret(zijn),Buffer.concat([Buffer.from('WebPush: info\0'),zijn,mijn]),32);
  const c=crypto.createCipheriv('aes-128-gcm',hkdf(salt,ikm,'Content-Encoding: aes128gcm\0',16),hkdf(salt,ikm,'Content-Encoding: nonce\0',12));
  const kop=Buffer.alloc(5);kop.writeUInt32BE(4096);kop[4]=mijn.length;
  return Buffer.concat([salt,kop,mijn,c.update(Buffer.concat([Buffer.from(tekst),Buffer.from([2])])),c.final(),c.getAuthTag()]);
}
function bewijs(endpoint,vapid,nu=Date.now()){
  const pub=uit64(vapid.publiek),sleutel=crypto.createPrivateKey({key:{kty:'EC',crv:'P-256',x:b64(pub.subarray(1,33)),y:b64(pub.subarray(33)),d:vapid.geheim},format:'jwk'});
  const deel=[{typ:'JWT',alg:'ES256'},{aud:new URL(endpoint).origin,exp:Math.floor(nu/1000)+12*3600,sub:'mailto:kantoor@example.com'}].map(x=>b64(JSON.stringify(x))).join('.');
  return 'vapid t='+deel+'.'+b64(crypto.sign('sha256',Buffer.from(deel),{key:sleutel,dsaEncoding:'ieee-p1363'}))+', k='+vapid.publiek;
}
function nieuweSleutel(){const e=crypto.createECDH('prime256v1');e.generateKeys();return {publiek:b64(e.getPublicKey()),geheim:b64(Buffer.concat([Buffer.alloc(32),e.getPrivateKey()]).subarray(-32))};}
function keur(o){
  let u;try{u=new URL(o?.endpoint);}catch{throw Error('Deze telefoon gaf geen geldig adres voor meldingen.');}
  if(u.protocol!=='https:'||u.port||u.username||u.password||!DIENST.test(u.hostname)||u.href.length>1500)throw Error('Deze browser gebruikt een onbekende meldingendienst.');
  const p=typeof o.p256dh==='string'?o.p256dh:'',a=typeof o.auth==='string'?o.auth:'';
  if(uit64(p).length!==65||uit64(p)[0]!==4||uit64(a).length!==16)throw Error('Deze telefoon gaf geen geldige sleutel voor meldingen.');
  try{versleutel('x',p,a);}catch{throw Error('Deze telefoon gaf geen geldige sleutel voor meldingen.');}
  return {endpoint:u.href,p256dh:b64(uit64(p)),auth:b64(uit64(a))};
}

// Welke trades zijn nieuw en welke zijn dicht sinds de vorige keer? De eerste keer onthoudt hij alleen wat er al stond.
function vergelijk(gezien,p){
  const open=p.positions.map(x=>x.id),dicht=p.historyAt?p.closed.map(x=>x.id):null,eerste=!gezien||gezien.account!==p.account;
  const oud=eerste?{open,dicht}:gezien;
  return {nieuw:p.positions.filter(x=>!oud.open.includes(x.id)),klaar:dicht&&oud.dicht?p.closed.filter(x=>!oud.dicht.includes(x.id)).reverse():[],
    gezien:{account:p.account,open,dicht:dicht?[...new Set([...dicht,...(oud.dicht||[])])].slice(0,200):oud.dicht||null}};
}

// Het beveiligde adres van Tailscale. Zonder https staan Apple en Google geen meldingen toe.
function zoekTailscale(){
  const q=path.join(process.env.ProgramFiles||'C:\\Program Files','Tailscale','tailscale.exe');
  return process.env.TVW_TAILSCALE||(fs.existsSync(q)?q:'tailscale');
}
const tailscale=(args,wacht=20000,doe=execFile)=>new Promise(ok=>doe(zoekTailscale(),args,{windowsHide:true,timeout:wacht,maxBuffer:4e6},(e,uit='',fout='')=>ok({goed:!e,weg:e?.code==='ENOENT',uit:String(uit),tekst:String(uit)+'\n'+String(fout)})));
async function beveilig(poort,doe=tailscale){
  const lees=async()=>{const r=await doe(['status','--json']);let s=null;try{s=JSON.parse(r.uit);}catch{}return {r,s};};
  const {r,s}=await lees(),host=String(s?.Self?.DNSName||'').toLowerCase().replace(/\.$/,'');
  if(r.weg)return {fout:'Tailscale staat niet op deze computer. Installeer het eerst.'};
  if(s?.BackendState!=='Running')return {fout:'Tailscale is niet verbonden. Open Tailscale rechtsonder bij de klok en log in.'};
  const DNS={link:'https://login.tailscale.com/admin/dns',fout:'Zet bij Tailscale eerst MagicDNS en HTTPS Certificates aan. Klik daarna hier nog een keer.'};
  if(!/^([a-z0-9-]+\.)+ts\.net$/.test(host))return DNS;
  const w=await doe(['serve','--bg','--https=443','http://127.0.0.1:'+poort]);
  if(!w.goed){
    const link=/https:\/\/(?:login|console)\.tailscale\.com\/[^\s"'<>]+/.exec(w.tekst)?.[0];
    if(link)return {link,fout:'Tailscale vraagt een keer om toestemming. Open de link, zet HTTPS aan en klik daarna hier nog een keer.'};
    if(/access is denied|access denied|permission|administrator/i.test(w.tekst))return {fout:'Windows gaf geen toestemming. Sluit het zwarte venster, start START-VPS.cmd met rechtsklik > Als administrator uitvoeren en probeer het opnieuw.'};
    return {fout:'Tailscale kon het beveiligde adres niet maken: '+(w.tekst.replace(/\s+/g,' ').trim().slice(0,200)||'geen antwoord')};
  }
  if(!(await lees()).s?.CertDomains?.includes(host))return DNS;
  return {host};
}

module.exports=function({portfolio,lees,bewaar,omschrijf,poort,hart=()=>({laatst:0,stil:null}),reden=async()=>'',dagtekst=async()=>null,haal=(...a)=>fetch(...a),rust=[5000,30000]}){
  let s={vapid:null,telefoons:[],gezien:null,host:'',dag:true,dagOp:'',stilVan:0,stilTot:0},bezig=false,laatsteProef=0,begon=0;
  const opslaan=()=>bewaar(BESTAND,s),wacht=ms=>new Promise(ok=>setTimeout(ok,ms));
  async function stuurEen(t,bericht){
    let fout='';
    for(let i=0;i<=rust.length;i++){
      if(i)await wacht(rust[i-1]);
      try{
        const r=await haal(t.endpoint,{method:'POST',redirect:'error',signal:AbortSignal.timeout(10000),body:versleutel(JSON.stringify(bericht),t.p256dh,t.auth),
          headers:{TTL:'86400',Urgency:'high','Content-Encoding':'aes128gcm','Content-Type':'application/octet-stream',Authorization:bewijs(t.endpoint,s.vapid)}});
        if(r.ok)return '';
        // 404 en 410: deze telefoon wil geen meldingen meer
        if(r.status===404||r.status===410){s.telefoons=s.telefoons.filter(x=>x.endpoint!==t.endpoint);await opslaan();return 'Deze telefoon staat niet meer aangemeld. Zet meldingen opnieuw aan.';}
        fout='De meldingendienst gaf fout '+r.status+'.';
        if(r.status<500&&r.status!==429)break;
      }catch{fout='De meldingendienst is niet bereikbaar.';}
    }
    console.error('Melding: '+fout);return fout;
  }
  const stuur=b=>Promise.all(s.telefoons.map(t=>stuurEen(t,b)));
  // hart.laatst = wanneer het team voor het laatst alles kon doen (0 = zelf gestopt). Staat de hele computer uit, dan kan niemand een melding sturen; daarna hoor je hoe lang het stil stond.
  async function waak(nu){
    const h=hart(),gat=h.stil;
    begon||=nu;
    if(!s.stilTot){s.stilTot=nu;await opslaan();}
    if(h.laatst&&nu-Math.max(h.laatst,begon)>=STIL&&s.stilVan!==h.laatst){
      s.stilVan=h.laatst;await opslaan();
      await stuur({titel:'Het team staat stil',tekst:('Sinds '+nl(h.laatst).tijd+' uur. '+await reden().catch(()=>'')+' Kijk op je computer of VPS.').replace(/ +/g,' ').slice(0,400),merk:'stil'});
    }
    if(gat&&gat[1]>s.stilTot){
      s.stilTot=gat[1];await opslaan();
      if(h.laatst&&gat[1]-gat[0]>=STIL)await stuur({titel:'Het team draait weer',tekst:'Het stond stil van '+nl(gat[0]).tijd+' tot '+nl(gat[1]).tijd+' uur.',merk:'stil'});
    }
  }
  async function dagelijks(p,nu){
    const {dag,uur}=nl(nu);
    if(!s.dag||uur<DAGUUR||s.dagOp===dag||!hart().laatst)return;
    s.dagOp=dag;await opslaan();
    const b=await dagtekst(p,dag);
    if(b)await stuur({...b,merk:'dag'});
  }
  async function ronde(nu=Date.now()){
    if(bezig||!s.telefoons.length)return;
    bezig=true;
    try{
      await waak(nu);
      const p=await portfolio();
      if(!p?.live||!Array.isArray(p.positions))return;
      const v=vergelijk(s.gezien,p),oud=JSON.stringify(s.gezien);s.gezien=v.gezien;
      // Eerst onthouden, dan sturen: na een herstart komt dezelfde melding niet nog een keer.
      if(JSON.stringify(s.gezien)!==oud)await opslaan();
      const alles=[...v.klaar.map(x=>omschrijf(x,true,p.currency)),...v.nieuw.map(x=>omschrijf(x,false,p.currency))];
      for(const b of alles.slice(0,MAX))await stuur(b);
      if(alles.length>MAX)await stuur({titel:'En nog '+(alles.length-MAX)+' trades',tekst:'Kijk op je telefoonpagina voor alles.',merk:'meer'});
      await dagelijks(p,nu);
    }catch(e){console.error('Melding: '+e.message);}finally{bezig=false;}
  }
  return {
    host:()=>s.host,publiek:()=>s.vapid?.publiek||'',aantal:()=>s.telefoons.length,dagbericht:()=>s.dag,ronde,
    async begin(){
      const q=await lees(BESTAND);
      if(q&&typeof q==='object')s={vapid:q.vapid?.publiek&&q.vapid?.geheim?q.vapid:null,telefoons:(Array.isArray(q.telefoons)?q.telefoons:[]).flatMap(t=>{try{return [keur(t)];}catch{return [];}}).slice(-MAX),
        gezien:Array.isArray(q.gezien?.open)?q.gezien:null,host:typeof q.host==='string'?q.host:'',dag:q.dag!==false,dagOp:typeof q.dagOp==='string'?q.dagOp:'',stilVan:q.stilVan>0?q.stilVan:0,stilTot:q.stilTot>0?q.stilTot:0};
      if(!s.vapid){s.vapid=nieuweSleutel();await opslaan();}
      setInterval(()=>ronde(),10000).unref();
    },
    async maakVeilig(doe){const r=await beveilig(poort,doe);if(r.host){s.host=r.host;await opslaan();}return r;},
    // Telefoon uitgezet: alle aanmeldingen en het beveiligde adres weg.
    async leeg(doe=tailscale){const had=s.host;s.telefoons=[];s.gezien=null;s.host='';await opslaan();if(had)await doe(['serve','--https=443','off']);},
    async vraag(o){
      if(o?.wat==='aan'){
        const t=keur(o),ken=s.telefoons.some(x=>JSON.stringify(x)===JSON.stringify(t));
        if(!ken){const leeg=!s.telefoons.length;s.telefoons=[...s.telefoons.filter(x=>x.endpoint!==t.endpoint),t].slice(-MAX);if(leeg)s.gezien=null;await opslaan();await ronde();}
        return {ok:true};
      }
      if(o?.wat==='uit'){s.telefoons=s.telefoons.filter(x=>x.endpoint!==o.endpoint);await opslaan();return {ok:true};}
      if(o?.wat==='dag'){
        if(typeof o.aan!=='boolean'||!s.telefoons.some(x=>x.endpoint===o.endpoint))throw Error('Zet meldingen eerst aan.');
        s.dag=o.aan;await opslaan();return {ok:true};
      }
      if(o?.wat==='proef'){
        const t=s.telefoons.find(x=>x.endpoint===o.endpoint);
        if(!t)throw Error('Zet meldingen eerst aan.');
        if(Date.now()-laatsteProef<5000)throw Error('Wacht een paar tellen en probeer het opnieuw.');
        laatsteProef=Date.now();
        const fout=await stuurEen(t,{titel:'Team van Wijk',tekst:'Dit is een proef. Zo krijg je een melding bij elke trade.',merk:'proef'});
        if(fout)throw Error(fout);
        return {ok:true};
      }
      throw Error('Onbekende vraag.');
    }
  };
};
Object.assign(module.exports,{versleutel,bewijs,nieuweSleutel,keur,vergelijk,beveilig,nl});
