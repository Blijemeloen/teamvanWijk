'use strict';
// V27.55: Team van Wijk op je telefoon. Een aparte pagina die alleen laat zien, nooit bedient: elke vraag anders dan GET wordt geweigerd,
// behalve /melding (V27.57): daarmee zet een telefoon met de sleutel zijn eigen meldingen aan of uit (melding.cjs).
// V27.59: de grafieken en de geschiedenis van je trades (telefoon-boek.cjs). Er is geen weg naar orders, sessies of instellingen. Alleen bereikbaar via Tailscale en met de sleutel uit de QR-code. Staat uit tot je hem aanzet bij Controle.
const fs=require('node:fs'), path=require('node:path'), {execFile}=require('node:child_process');
const meldingdeel=require('./melding.cjs'),boekdeel=require('./telefoon-boek.cjs');
const POORT=+process.env.TVW_TELEFOONPOORT||18773, MIN=6e4, map='kantoor-hulp', LOKAAL=+process.env.TVW_TELEFOONLOKAAL||18774, REGEL='Team van Wijk telefoon';
const PAGINA={'/':['telefoon.html','text/html'],'/telefoon-pagina.js':['telefoon-pagina.js','text/javascript'],'/telefoon-grafiek.js':['telefoon-grafiek.js','text/javascript'],'/telefoon-sw.js':['telefoon-sw.js','text/javascript'],'/icon.svg':['icon.svg','image/svg+xml']};
const KOP={'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Cache-Control':'no-store',
  'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"};

// Wat het kantoorvenster over zichzelf vertelt. Alles wordt hier begrensd; de telefoon zet het als gewone tekst neer.
const tekst=(x,n)=>typeof x==='string'?x.replace(/[\u0000-\u001f\u007f]/g,' ').slice(0,n):'';
const rij=(x,n)=>Array.isArray(x)?x.slice(0,n):[];
function redenen(w){
  if(!w||typeof w!=='object')return null;
  return {nee:tekst(w.nee,400),markten:rij(w.markten,8).map(m=>({naam:tekst(m?.naam,30),at:Number.isFinite(m?.at)?m.at:0,nee:tekst(m?.nee,400),
    ...(typeof m?.code==='string'&&/^[A-Z0-9]{3,12}$/.test(m.code)?{code:m.code}:{}),
    delen:rij(m?.delen,8).map(d=>({naam:tekst(d?.naam,80),tekst:tekst(d?.tekst,400),...(Number.isFinite(d?.niveau)&&d.niveau>0?{niveau:d.niveau}:{})})).filter(d=>d.naam&&d.tekst)})).filter(m=>m.naam)};
}
// Waarom een trade is gemaakt en gesloten, in gewone woorden. De bron is wat het kantoor bij de order bewaarde; zonder bewaarde reden zeggen we dat.
function waaromTrade(x){
  const r=typeof x.reason==='string'?x.reason:'',trend=/^Koers raakt (.+?)\. Alleen long\./.exec(r),azie=/^Azië-signaal (omhoog|omlaag), (mee|tegen)\b/.exec(r),eenheid=trend&&/^eenheid (\d+) van (\d+) bij ([\d.,]+)/.exec(trend[1]);
  const kort=eenheid?'Bijgekocht omdat de koers verder steeg, tot '+eenheid[3]+'. Dit is trade '+eenheid[1]+' van hoogstens '+eenheid[2]+' in deze stijging.':trend?'Gekocht omdat de koers '+trend[1]+' raakte.':
    azie?'De koers in Azië wees '+azie[1]+'. Het team ging '+(azie[2]==='mee'?'daarin mee':'daar tegenin')+', want dat werkte de laatste tijd het best.':
    r||'Geen reden bewaard. Deze trade kwam waarschijnlijk niet van het kantoor.';
  const mooi=kort===r?kort:kort.replace(/\b\d+\.\d{2}\b/g,q=>new Intl.NumberFormat('nl-NL',{minimumFractionDigits:2}).format(+q));
  return {waarom:tekst(mooi,500),meer:kort===r||!r?[]:[r,...rij(x.audit?.conditions,8)].map(q=>tekst(q,900)).filter(Boolean)};
}
const DICHT={'Stop-loss':'De stop is geraakt.','Take-profit':'Het doel is geraakt.','Stop-out':'De broker sloot de trade omdat er te weinig geld vrij was.','Via kantoor':'Het kantoor sloot de trade.',EA:'De robot sloot de trade.',Handmatig:'Zelf met de hand gesloten.'};
const waaromDicht=x=>!x.exitReason?'':(Object.hasOwn(DICHT,x.exitReason)?DICHT[x.exitReason]:'Gesloten via '+tekst(x.exitReason,40)+'.')+(x.exitReason==='Stop-loss'&&x.pnl>0?' Die was al opgeschoven, dus met winst.':'');
// De tekst van een melding op het beginscherm van je telefoon.
function omschrijf(x,dicht,valuta){
  const nl=n=>new Intl.NumberFormat('nl-NL',{minimumFractionDigits:2,maximumFractionDigits:2}).format(n),markt=/^XAU/.test(x.market)?'Goud':/^BTC/.test(x.market)?'Bitcoin':x.market,kop=markt+(x.side==='LONG'?' koop':' verkoop')+' · '+nl(x.volume)+' lot',w=waaromTrade(x).waarom;
  return dicht?{titel:'Trade gesloten: '+(x.pnl>0?'+':'')+nl(x.pnl)+' '+valuta,tekst:tekst(kop+' op '+nl(x.exit)+'. '+waaromDicht(x),400).trim(),merk:'dicht'+x.id}:
    {titel:'Nieuwe trade: '+kop,tekst:tekst('In op '+nl(x.entry)+(x.sl>0?', stop '+nl(x.sl):', geen stop')+'. '+w,400),merk:'open'+x.id};
}
// Het dagbericht: wat er vandaag gebeurde en of het loopt zoals de test. dag = vandaag in Nederland.
function dagtekst(p,t,m,dag,dagVan){
  const nl=n=>new Intl.NumberFormat('nl-NL',{minimumFractionDigits:2,maximumFractionDigits:2}).format(n),een=(n,wat)=>(n||'geen')+' '+wat+(n===1?'':'s'),op=x=>dagVan(x)===dag;
  const gemaakt=[...p.positions,...p.closed].filter(x=>op(x.opened)).length,dicht=p.closed.filter(x=>op(x.closed)).length,v=t?.connected&&Number.isFinite(t.dayPnl)?t.dayPnl:null,w=m?.instelling?m.stand-100:null;
  return {titel:v===null?'Je dag bij Team van Wijk':'Vandaag '+(v>0?'+':'')+nl(v)+' '+p.currency,
    tekst:tekst('Vermogen '+nl(p.equity)+' '+p.currency+(w===null?'':Math.abs(w)<.005?', gelijk aan de start':', '+nl(Math.abs(w))+'% '+(w<0?'onder':'boven')+' de start')+'. Vandaag '+een(gemaakt,'trade')+' gemaakt en '+(dicht||'geen')+' gesloten. Nu '+(p.positions.length||'niets')+' open.'+(m?.instelling?' Meter op dag '+m.n+': '+m.titel.toLowerCase()+'.':''),400)};
}
// De demo-meter voor de telefoon, alleen bij tactieken met een ronde: daar gaan start, saldo en fase vanzelf mee.
const metRonde=['halen','funded','plus','snel'], KLEUR={goed:'groen',let:'oranje',fout:'rood'};
const meterKort=m=>!m?.instelling||!metRonde.includes(m.tactiek)?null:{kleur:KLEUR[m.kleur],titel:m.titel,uitleg:m.uitleg,dag:m.n,stand:m.stand,doel:m.doel,laag:m.norm.p10,hoog:m.norm.p90,laatste:m.laatste,
  lijn:m.lijn.map(r=>[r[0],r[2],r[4]]),punten:m.punten.slice(-400).map(([n,v])=>[n,Math.round(v*100)/100])};
function netjes(o){
  return {tactiek:tekst(o?.tactiek,60),fase:tekst(o?.fase,60),uitleg:tekst(o?.uitleg,600),signalen:o?.signalen===true,vanaf:Number.isFinite(o?.vanaf)?o.vanaf:0,waarom:redenen(o?.waarom),
    regels:rij(o?.regels,20).map(r=>[tekst(r?.[0],60),tekst(r?.[1],200)]).filter(r=>r[0]&&r[1]),
    meldingen:rij(o?.meldingen,15).map(m=>({at:Number.isFinite(m?.at)?m.at:0,tekst:tekst(m?.tekst,300),n:Number.isInteger(m?.n)&&m.n>1?m.n:1})).filter(m=>m.at>0&&m.tekst)};
}

// Werkt alles? Uit de metingen van de brug zelf, dus ook als het kantoorvenster vastloopt.
function oordeel({nu,t,s,noodstop,verslag,portfolio}){
  const fout=[],let_=[],min=x=>Math.round((nu-x)/MIN)+' minuten';
  const loopt=!!s&&s.end>nu;
  if(!t.connected)fout.push('MetaTrader geeft geen gegevens. '+(t.reason||''));
  else if(!t.ready)fout.push(t.reason||'MetaTrader mag nu niet handelen.');
  if(!loopt)fout.push(verslag?.signalen&&nu-verslag.at<3*MIN?'De sessie geeft alleen signalen en plaatst geen orders.':'Er loopt geen sessie. Er komen geen nieuwe trades en stops schuiven niet op.');
  else if(nu-s.beat>5*MIN)fout.push('Het team kijkt al '+min(s.beat)+' niet meer naar de markt.');
  if(noodstop?.aan)fout.push('De noodstop staat aan. Er gaan geen nieuwe orders uit.');
  if(t.connected&&!portfolio?.live)let_.push('Saldo en trades zijn nu niet vers.');
  if(loopt&&!s.rolling)let_.push('Deze sessie stopt vanzelf en loopt niet 24/7 door.');
  const btc=t.quotes?.BTCUSD;
  if(t.connected&&btc&&nu-btc.time>15*MIN)let_.push('De koers van bitcoin is '+min(btc.time)+' oud.');
  return {kleur:fout.length?'rood':let_.length?'oranje':'groen',redenen:[...fout,...let_]};
}

function firewall(aan,doe=execFile){
  const vraag=x=>new Promise(ok=>doe('netsh',['advfirewall','firewall',...x],{windowsHide:true,timeout:15000},e=>ok(!e)));
  // Eerst de oude regel weg, anders komt hij er steeds een keer bij. Alleen adressen van Tailscale mogen naar binnen.
  return vraag(['delete','rule','name='+REGEL]).then(()=>!aan||vraag(['add','rule','name='+REGEL,'dir=in','action=allow','protocol=TCP','localport='+POORT,'remoteip=100.64.0.0/10']));
}

module.exports=function({status,portfolio,sessie,hulp,optionalRead,writeAtomic,candles=async()=>({}),lang=async()=>null,windows=process.platform==='win32',netsh,haal,tailscale}){
  // in de zip staat Koers in Programma\koers, in GitHub naast de map van het kantoor
  const deel=['koers','../../forex-geheugen/Programma'].map(p=>path.join(__dirname,p,'telefoon.cjs')).find(f=>fs.existsSync(f));
  const bewaar=(naam,x)=>writeAtomic(map,naam,JSON.stringify(x)),lees=async naam=>{const r=await optionalRead(map,naam);try{return r?JSON.parse(r):null;}catch{return null;}};
  const meter=async()=>hulp.meter?await hulp.meter().catch(()=>null):null;
  const melding=meldingdeel({portfolio,bewaar,lees,omschrijf,poort:LOKAAL,haal,hart:hulp.hart,reden:async()=>{const [t,p]=await Promise.all([status(false),portfolio().catch(()=>null)]);return oordeel({nu:Date.now(),t,s:sessie(),noodstop:hulp.stand().noodstop,verslag,portfolio:p}).redenen[0]||'';},
    dagtekst:async(p,dag)=>dagtekst(p,await status(false),await meter(),dag,x=>meldingdeel.nl(x).dag)});
  const boek=boekdeel({portfolio,lees,bewaar,candles,lang,waaromTrade,waaromDicht});
  let verslag=null,muur=true;
  function meld(o){verslag={...netjes(o),at:Date.now()};return {ok:true};}

  let memo=null;
  function stand(){
    // Meerdere telefoons of een ongeduldige: hoogstens een keer per 2 seconden lezen, zodat de handel er niets van merkt.
    if(!memo||Date.now()-memo.at>2000){memo={at:Date.now(),p:maak()};memo.p.catch(()=>{memo=null;});}
    return memo.p;
  }
  async function maak(){
    const [t,p,m]=await Promise.all([status(false),portfolio().catch(()=>null),meter()]),nu=Date.now(),s=sessie(),noodstop=hulp.stand().noodstop;
    await boek.bij(p).catch(()=>{});
    const stil=hulp.stilstand(nu,1),trade=x=>({markt:x.market,kant:x.side,lots:x.volume,deel:x.strategy||'',cijfers:Math.min(5,t.quotes?.[x.market]?.digits??2)});
    return {nu,...oordeel({nu,t,s,noodstop,verslag,portfolio:p}),
      loopt:!!s&&s.end>nu,altijd:!!s&&s.end>nu&&s.rolling===true,gekeken:s?.beat||0,stil:stil.gemeten?Math.round(stil.uren*60):null,
      soort:t.connected?(t.demo?'demo of challenge':'echt geld'):'',
      geld:p?{valuta:p.currency,saldo:p.balance,vermogen:p.equity,vandaag:t.connected&&Number.isFinite(t.dayPnl)?t.dayPnl:null,at:p.at,vers:p.live}:null,
      open:(p?.positions||[]).slice(0,40).map(x=>({...trade(x),id:x.id,van:x.opened,instap:x.entry,koers:x.price,stop:x.sl,doel:x.tp,rente:+x.swap||0,bijStop:x.slMoney,winst:x.pnl+(+x.swap||0),trend:/^Koers raakt /.test(x.reason||''),...waaromTrade(x)})),
      boek:boek.merk(vanaf()),
      grafiek:markten(t,p),melding:melding.publiek(),dagbericht:melding.dagbericht(),meter:meterKort(m),team:verslag};
  }
  // Welke markten een grafiek hebben: die van de tactiek en die met een open trade.
  const markten=(t,p)=>[...new Set([...(verslag?.waarom?.markten||[]).map(m=>m.code).filter(Boolean),...(p?.positions||[]).map(x=>x.market)])].concat(verslag?.waarom?.markten?.length?[]:['XAUUSD','BTCUSD']).filter((m,i,a)=>Object.hasOwn(t.quotes||{},m)&&a.indexOf(m)===i);
  const vanaf=()=>verslag?.vanaf||0;
  async function plaat(markt,tijd,n){
    const [t,p]=await Promise.all([status(false),portfolio().catch(()=>null)]);
    if(!markten(t,p).includes(markt))return null;
    // Het instappunt alleen als het verslag vers is en er niets is dat instappen nu tegenhoudt.
    const w=verslag&&Date.now()-verslag.at<3*MIN?verslag.waarom?.markten.find(m=>m.code===markt):null;
    return boek.grafiek({markt,tijd,n,p,quote:t.quotes[markt],koopt:w&&!w.nee?w.delen.find(d=>d.niveau)?.niveau:null,vanaf:vanaf()});
  }
  // Elke vraag hoogstens een keer per 2 seconden uitrekenen, ook met meer telefoons.
  const platen=new Map();
  function een(naam,doe){
    const oud=platen.get(naam);if(oud&&Date.now()-oud.at<2000)return oud.p;
    if(platen.size>60)platen.clear();
    const p=doe();platen.set(naam,{at:Date.now(),p});p.catch(()=>platen.delete(naam));return p;
  }
  async function bedien(req,res,{host,mag}){
    const stuur=(code,type,data)=>{res.writeHead(code,{...KOP,'Content-Type':type+(type.startsWith('image')?'':'; charset=utf-8')});res.end(data);};
    try{
      if(req.headers.host!==host)return stuur(403,'text/plain','Gebruik http://'+host);
      if(req.method==='POST'&&req.url==='/melding'){
        if(!mag(req))return stuur(401,'text/plain','Scan de QR-code in het kantoor opnieuw.');
        if(!/^application\/json\b/.test(req.headers['content-type']||'')||![undefined,'https://'+host,'http://'+host].includes(req.headers.origin))return stuur(403,'text/plain','Niet toegestaan.');
        let t='';for await(const d of req){t+=d;if(t.length>4096)return stuur(413,'text/plain','Te lang.');}
        try{return stuur(200,'application/json',JSON.stringify(await melding.vraag(JSON.parse(t))));}catch(e){return stuur(400,'text/plain',e instanceof SyntaxError?'Ongeldige vraag.':e.message);}
      }
      if(req.method!=='GET')return stuur(405,'text/plain','Alleen kijken.');
      const adres=new URL(req.url,'http://'+host),route=adres.pathname,f=Object.hasOwn(PAGINA,route)&&PAGINA[route];
      if(f)return stuur(200,f[1],await fs.promises.readFile(path.join(__dirname,f[0])));
      if(!mag(req))return stuur(401,'text/plain','Scan de QR-code in het kantoor opnieuw.');
      if(route==='/stand')return stuur(200,'application/json',JSON.stringify(await stand()));
      const json=(x,leeg)=>x?stuur(200,'application/json',JSON.stringify(x)):stuur(404,'text/plain',leeg),q=k=>adres.searchParams.get(k)||'';
      if(route==='/grafiek'){
        const markt=q('markt'),tijd=q('tijd'),n=+q('n')||0;
        if(!/^[A-Z0-9]{3,12}$/.test(markt)||!Object.hasOwn(boekdeel.TIJDEN,tijd)||!Number.isInteger(n)||n<0)return stuur(400,'text/plain','Ongeldige markt of periode.');
        return json(await een(markt+tijd+n,()=>plaat(markt,tijd,n)),'Geen koersen van deze markt.');
      }
      if(route==='/geschiedenis')return json(await een('boek',async()=>boek.lijst(vanaf(),(await status(false)).quotes)),'');
      if(route==='/trade'){
        const id=q('id');if(!/^\d{1,20}$/.test(id))return stuur(400,'text/plain','Ongeldige trade.');
        return json(await een('t'+id,async()=>{const [t,p]=await Promise.all([status(false),portfolio().catch(()=>null)]);return boek.trade(id,p,t.quotes);}),'Deze trade is niet bewaard.');
      }
      stuur(404,'text/plain','Onbekende pagina.');
    }catch(e){if(!res.headersSent)stuur(500,'text/plain','Er ging iets mis.');else res.end();console.error('Telefoon: '+e.message);}
  }
  const lijn=deel&&require(deel)({bedien,poort:POORT,alleen:'tailscale',lokaal:{poort:LOKAAL,host:melding.host},bewaar,lees});
  const weg={aan:false,adressen:[],fout:'Het onderdeel Koers ontbreekt. Pak de hele zip uit in een nieuwe map.'};
  const klaar=async()=>({...await lijn.stand(),muur,telefoons:melding.aantal()});
  return {
    meld,oordeel,
    begin:()=>{setInterval(()=>boek.bij().catch(()=>{}),5*MIN).unref();return lijn?melding.begin().then(()=>lijn.start()).then(a=>{if(a.length)console.log('Je telefoon kan het team volgen via '+a.join(' en ')+'.');}).catch(e=>console.error('Telefoon: '+e.message)):null;},
    stand:async()=>lijn?klaar():weg,
    async zet(o){
      if(o?.meldingen===true){
        if(!lijn||!(await lijn.stand()).aan)throw Error('Zet eerst de telefoon aan.');
        const r=await melding.maakVeilig(tailscale);return {...await klaar(),hulp:r.host?null:{fout:r.fout,link:r.link||''}};
      }
      if(typeof o?.aan!=='boolean')throw Error('Kies aan of uit.');
      if(!lijn)throw Error(weg.fout);
      if(windows)muur=await firewall(o.aan,netsh);
      if(!o.aan)await melding.leeg(tailscale);
      await lijn.zet(o.aan);return klaar();
    }
  };
};
Object.assign(module.exports,{netjes,dagtekst,meterKort,waaromTrade,waaromDicht,omschrijf,oordeel,firewall,POORT});
