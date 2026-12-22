'use strict';
// Test forex-geheugen met kunstmatige koersen na het einde van het geheugen. node test/test.cjs
// 1. groeit het geheugen goed door uit MT5-bestanden? 2. klopt de live koers in de kaarsen? 3. werkt de server: melding, uitkomst,
// herstart, alleen lezen, geen rekeninggegevens? 4. komt een telefoon er alleen in met de sleutel?
const fs=require('fs'),os=require('os'),path=require('path'),assert=require('assert'),{spawn}=require('child_process'),K=require('../Programma/kern.js');
const PRG=path.join(__dirname,'..','Programma'),lees=p=>{const window={};new Function('window',fs.readFileSync(path.join(PRG,'geheugen',p+'.js'),'utf8'))(window);return window.GEHEUGEN[p];};
let zaad=7;const rnd=()=>{zaad=zaad+0x6D2B79F5|0;let t=Math.imul(zaad^zaad>>>15,1|zaad);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},norm=()=>Math.sqrt(-2*Math.log(1-rnd()))*Math.cos(2*Math.PI*rnd());
// 5-minutenbalken in servertijd vanaf 'tot', maandag tot en met vrijdag
function koersen(g,dagen){
  const b=[],pip=g.pip,sd=g.s.at/28,r=x=>+x.toFixed(pip>.001?3:5);let p=g.s.dc,d=Math.floor(g.s.tot/K.DAG);
  for(let n=0;n<dagen;d++){if((d+3)%7>4)continue;n++;for(let i=0;i<288;i++){const o=p;let h=p,l=p;for(let j=0;j<4;j++){p+=norm()*sd/2;h=Math.max(h,p);l=Math.min(l,p);}b.push([d*K.DAG+i*300,r(o),r(h),r(l),r(p)]);}}
  return b;
}
const AANTAL={M5:80,M15:150,H1:125,H4:80,D1:220};
function samen(b,duur){const u=[];for(const x of b){const t=Math.floor(x[0]/duur)*duur,z=u[u.length-1];if(z&&z[0]===t){z[2]=Math.max(z[2],x[2]);z[3]=Math.min(z[3],x[3]);z[4]=x[4];}else u.push([t,...x.slice(1)]);}return u;}
// het bestand zoals de EA het schrijft: UTC-seconden, laatste balk loopt nog
function mt5(g0,b,cijfers){const r=[];for(const f of['M5','M15','H1','H4','D1']){let u=samen(b,K.DUUR[f]);if(f==='D1')u=[...g0.dagen.map(x=>[x[0]*K.DAG,...x.slice(1)]),...u];for(const x of u.slice(-AANTAL[f]))r.push([f,x[0]-7200,...x.slice(1).map(y=>y.toFixed(cijfers)),100].join(';'));}return r.join('\r\n')+'\r\n';}

const vast=lees('EURUSD'),g0=K.Geheugen.van(vast),b=koersen(g0,60),alles=K.Geheugen.van(vast);
assert.deepEqual(K.Geheugen.van(JSON.parse(JSON.stringify(K.Geheugen.van(vast).pak()))).bez.length,g0.bez.length,'opslaan en lezen');
for(const x of b.slice(0,-1))alles.balk(x[0],300,...x.slice(1));
const nieuw=g=>g.draai.slice(g.vast.draai).map(x=>x.join()),ref=nieuw(alles),nb=alles.bez.length-alles.vast.bez;
console.log(`echt verloop: ${ref.length} nieuwe draaipunten, ${nb} nieuwe bezoeken in 60 dagen`);
for(const[naam,stap,gelijk]of[['elk uur bijgewerkt',12,1],['een keer per dag',288,.9],['een keer per week',1440,.85],['een keer per 30 dagen',8640,.75]]){
  let groei=null,g=K.Geheugen.van(vast),ronde=0;const her=Math.max(1,Math.round(b.length/stap/12)); // ongeveer 12 keer opslaan en opnieuw laden
  for(let i=stap;i<=b.length+stap-1;i+=stap){
    if(ronde++%her===0&&groei)g=K.Geheugen.van(vast,groei);const deel=b.slice(0,Math.min(i,b.length)),q=K.leesKaarsen(mt5(g0,deel,5));
    assert.equal(q.verschuiving,7200,'verschuiving uit de dagbalken');
    const k=K.keten(q.frames,g.s.tot,q.frames.M5.at(-1)[0]);for(let j=1;j<k.length;j++)assert(k[j][0]>=k[j-1][0]+k[j-1][1],'balken mogen niet overlappen');
    for(const x of k)g.balk(...x);if(ronde%her===0||i+stap>b.length+stap-1)groei=JSON.parse(JSON.stringify(g.groei()));
  }
  g=K.Geheugen.van(vast,groei);const n=nieuw(g),zelf=n.filter(x=>ref.includes(x)).length/ref.length,db=(g.bez.length-g.vast.bez)/nb;
  console.log(`${naam.padEnd(24)} zelfde draaipunten ${(100*zelf).toFixed(0)}% (${n.length}), bezoeken ${(100*db).toFixed(0)}%, tot ${g.s.tot===alles.s.tot?'bij':'niet bij'}`);
  assert(zelf>=gelijk,naam+': te veel verschil');if(gelijk===1){assert.deepEqual(n,ref);assert.deepEqual(groei.bez,alles.groei().bez);assert.deepEqual(groei.s,JSON.parse(JSON.stringify(alles.staat())));}
}

// live koers: elke koers in de lopende kaarsen verwerken geeft dezelfde kaarsen als achteraf samenvoegen
{
  const half=b.length>>1,F=Object.fromEntries(Object.entries(K.DUUR).map(([f,d])=>[f,samen(b.slice(0,half),d)])),n=Object.fromEntries(Object.entries(F).map(([f,x])=>[f,x.length]));
  for(const[t,o,h,l,c]of b.slice(half))[o,h,l,c].forEach((p,i)=>K.tik(F,p,t+60*i));
  for(const[f,d]of Object.entries(K.DUUR)){const u=samen(b,d);assert.deepEqual(F[f],u.slice(-n[f]),'live kaarsen '+f);assert.equal(F[f].length,n[f]);}
  const voor=JSON.stringify(F);K.tik(F,1,b[0][0]);assert.equal(JSON.stringify(F),voor,'een oude koers verandert niets');console.log('live koers geeft dezelfde kaarsen in alle vijf de tijden');
}
// status.txt zoals de EA het schrijft, met rekeninggegevens die nooit verder mogen
const GEHEIM=['99887766','12345.67','Geheime Broker','GeheimServer','218-1-2-3-4','5551234','44.10','XAUUSD'];
const statusTekst=(t,bied,verbonden=1)=>[`2.0;${t};99887766;demo;12345.67;EUR;${verbonden};1;0;2;0;-12.50;Geheime Broker BV;0.90;3.0;GeheimServer-Demo;218-1-2-3-4;12400.00`,`Q;EURUSD;${bied.toFixed(5)};${(bied+.00008).toFixed(5)};5;100000.0000;${t}`,`Q;USDJPY;150.001;150.010;3;100000.0000;${t}`,`Q;GBPUSD;1.3;1.2;5;1;${t}`,`Q;XAUUSD;4210.10;4210.35;2;100.0000;${t}`,'Q;EURJPY;kapot','P;EURUSD;5551234','C;5551233;44.10'].join('\r\n')+'\r\n';
{
  const q=K.leesKoersen(statusTekst(1790000000,1.08123),['EURUSD','USDJPY','GBPUSD','EURJPY']);
  assert.deepEqual(q,{verbonden:true,q:{EURUSD:[1.08123,1.08131,5,1790000000],USDJPY:[150.001,150.01,3,1790000000]}});
  assert.equal(K.leesKoersen('',['EURUSD']),null);assert.equal(K.leesKoersen('3.0;1;2',['EURUSD']),null);assert.equal(K.leesKoersen(statusTekst(1,1,0),[]).verbonden,false);
}

// server
(async()=>{
  const thuis=fs.mkdtempSync(path.join(process.env.TMPDIR||os.tmpdir(),'forex-')),bron=path.join(thuis,'MetaQuotes','Terminal','Common','Files','TvW','candles'),poort=18779,tpoort=18778,O='http://127.0.0.1:'+poort,T='http://127.0.0.2:'+tpoort;fs.mkdirSync(bron,{recursive:true});
  const start=()=>new Promise((ok,nee)=>{const p=spawn(process.execPath,[path.join(PRG,'server.cjs')],{env:{...process.env,APPDATA:thuis,LOCALAPPDATA:thuis,FOREX_POORT:poort,FOREX_TELEFOONPOORT:tpoort,FOREX_TESTADRES:'127.0.0.2',FOREX_RONDE:250}});let t='';p.stdout.on('data',x=>{t+=x;if(t.includes('Koersen uit MT5')||t.includes('Nog geen koersen'))ok({p,tekst:()=>t});});p.stderr.on('data',x=>t+=x);p.on('exit',()=>nee(Error(t)));setTimeout(()=>nee(Error('start duurt te lang '+t)),20000).unref();});
  const stop=s=>new Promise(ok=>{s.p.removeAllListeners('exit');s.p.on('exit',ok);s.p.kill();}),wacht=ms=>new Promise(r=>setTimeout(r,ms)),st=async()=>(await fetch(O+'/stand')).json();
  let s=await start();
  try{
    assert(s.tekst().includes('Nog geen koersen'));let q=await st();assert.equal(q.paren.EURUSD.prijs,null);
    for(const f of['/','/kern.js','/koers.js','/grafiek.js','/pagina.js','/icoon.png','/geheugen/EURUSD.js','/geheugen/kansen.js']){const r=await fetch(O+f);assert.equal(r.status,f==='/'&&!fs.existsSync(path.join(PRG,'index.html'))?500:200,f);}
    for(const f of['/server.cjs','/telefoon.cjs','/geheugen/..%2f..%2fserver.cjs','/../server.cjs','/kaarsen/XAUUSD','/kaarsen/..%2fstatus','/onzin'])assert.equal((await fetch(O+f)).status,404,f);
    assert.equal((await fetch(O+'/stand',{method:'POST'})).status,405);
    await new Promise(ok=>require('http').get({host:'127.0.0.1',port:poort,path:'/stand',headers:{host:'kwaad.example'}},r=>{assert.equal(r.statusCode,403);r.resume();r.on('end',ok);}));
    // live koers
    const status=path.join(bron,'..','status.txt'),live=async()=>(await fetch(O+'/live')).json();let v=await live();assert.equal(v.tijd,0);assert.deepEqual(v.q,{});assert.deepEqual(await(await fetch(O+'/kaarsen/EURUSD')).json(),{tijd:0});
    const nu=Math.floor(Date.now()/1000);fs.writeFileSync(status,statusTekst(nu,1.08123));v=await live();assert.deepEqual(v.q,{EURUSD:[1.08123,1.08131,5,nu],USDJPY:[150.001,150.01,3,nu]});assert.equal(v.verbonden,true);assert(Math.abs(v.nu-v.tijd)<3000);
    fs.writeFileSync(status,statusTekst(nu+3,1.08125,0));v=await live();assert.equal(v.q.EURUSD[0],1.08125);assert.equal(v.verbonden,false);
    // de pagina haalt alleen op wat nieuw is, en vaste bestanden maar een keer
    const heel=await st(),deel=await(await fetch(O+'/stand?EURUSD='+heel.paren.EURUSD.groei.s.tot+'&USDJPY=1')).json();assert.equal(deel.paren.EURUSD.groei,undefined);assert(deel.paren.USDJPY.groei);
    const pag=await fetch(O+'/kern.js'),merk=pag.headers.get('etag');assert.equal(await pag.text(),fs.readFileSync(path.join(PRG,'kern.js'),'utf8'));assert.equal((await fetch(O+'/kern.js',{headers:{'If-None-Match':merk}})).status,304);
    // telefoon: staat uit, alleen de pagina op de pc kan hem aanzetten, en zonder sleutel zie je geen gegevens
    const tel=async()=>(await fetch(O+'/telefoon')).json(),zet=(aan,kop={Origin:O})=>fetch(O+'/telefoon',{method:'POST',headers:{'Content-Type':'application/json',...kop},body:JSON.stringify({aan})});
    assert.deepEqual(await tel(),{aan:false,fout:'',adressen:[]});await assert.rejects(fetch(T+'/'));
    assert.equal((await zet(true,{})).status,403);assert.equal((await zet(true,{Origin:'http://kwaad.example'})).status,403);assert.equal((await zet(true,{Origin:O,'Content-Type':'text/plain'})).status,403);assert.equal((await zet('ja')).status,400);assert.equal((await tel()).aan,false);
    const m1=await(await zet(true)).json(),sleutel=m1.adressen[0].url.split('#sleutel=')[1],met={headers:{Authorization:'Bearer '+sleutel}};assert(m1.adressen[0].url.startsWith(T+'/#sleutel=')&&sleutel.length===32&&m1.adressen[0].qr.startsWith('M0 0h1'));
    assert.equal((await fetch(T+'/')).status,200);for(const f of['/live','/stand','/kaarsen/EURUSD']){assert.equal((await fetch(T+f)).status,401,f);assert.equal((await fetch(T+f,{headers:{Authorization:'Bearer '+'x'.repeat(32)}})).status,401,f);assert.equal((await fetch(T+f,met)).status,200,f);}
    assert.equal((await fetch(T+'/telefoon',met)).status,404,'de telefoon kan de code niet opvragen');assert.equal((await fetch(T+'/telefoon',{method:'POST',headers:{...met.headers,'Content-Type':'application/json',Origin:O},body:'{"aan":true}'})).status,405);
    await new Promise(ok=>require('http').get({host:'127.0.0.2',port:tpoort,path:'/live',headers:{host:'kwaad.example',...met.headers}},r=>{assert.equal(r.statusCode,403);r.resume();r.on('end',ok);}));
    for(const f of['/live','/stand','/kaarsen/EURUSD','/telefoon']){const t=await(await fetch(O+f)).text();for(const x of GEHEIM)assert(!t.includes(x),x+' staat in '+f);}
    console.log('live koers en telefoon goed: alleen met sleutel, geen rekeninggegevens');
    // rustig verloop onder een sterk niveau, dan er naartoe
    const z=g0.zones(g0.s.dc+.5*g0.s.at,g0.s.dc+8*g0.s.at)[0]||g0.zones(g0.s.dc-9*g0.s.at,g0.s.dc-.5*g0.s.at).at(-1);assert(z,'geen sterk niveau in de buurt');
    const doel=z.k*K.G*g0.pip,kant=doel>g0.s.dc?-1:1,ver=doel+kant*1.6*g0.s.at,rij=[];let p=g0.s.dc;const d0=Math.floor(g0.s.tot/K.DAG);
    const balk=naar=>{const i=rij.length,o=p;p+=Math.max(-.0004,Math.min(.0004,naar-p));rij.push([(d0+Math.floor(i/288))*K.DAG+i%288*300,o,Math.max(o,p)+.0001,Math.min(o,p)-.0001,p]);},schrijf=()=>{fs.writeFileSync(path.join(bron,'x.tmp'),mt5(g0,rij,5));fs.renameSync(path.join(bron,'x.tmp'),path.join(bron,'EURUSD.txt'));};
    for(let i=0;i<100;i++)balk(ver);schrijf();const versie=(await live()).versie;await wacht(1200);q=await st();assert.notEqual((await live()).versie,versie,'de pagina hoort dat het geheugen groeide');
    const kk=await(await fetch(T+'/kaarsen/EURUSD',met)).json();assert.deepEqual(kk.frames,K.leesKaarsen(fs.readFileSync(path.join(bron,'EURUSD.txt'),'utf8')).frames);assert.equal(kk.tijd,(await live()).kaarsen.EURUSD);
    assert(Math.abs(q.paren.EURUSD.prijs-p)<1e-5,'prijs');const voor=q.log.length;assert(!q.log.some(x=>x.live),'nog geen live melding');
    while(kant<0?rij.at(-1)[2]<doel:rij.at(-1)[3]>doel)balk(doel+-kant*.0002);schrijf();await wacht(1200);q=await st();
    const m=q.log.filter(x=>x.soort==='niveau'&&x.live);console.log('melding:',JSON.stringify(m));assert.equal(m.length,1,'precies een live melding');assert(Math.abs(m[0].k-z.k)<=4);assert.equal(m[0].uit,null);assert(q.log.length>voor);
    const na=doel+kant*.8*g0.s.at;for(let i=0;i<40;i++)balk(na);schrijf();await wacht(1200);q=await st();
    const u=q.log.find(x=>x.id===m[0].id);console.log('uitkomst:',u.uit);assert.equal(u.uit,'D','de prijs draaide terug');assert.equal(q.log.filter(x=>x.soort==='niveau'&&x.live).length,1);
    const bestanden=fs.readdirSync(bron);assert.deepEqual(bestanden,['EURUSD.txt'],'server schrijft niets bij MT5');assert.deepEqual(fs.readdirSync(path.join(bron,'..')).sort(),['candles','status.txt']);
    await stop(s);s=await start();const h=await st();assert.deepEqual(h.log,q.log,'logboek blijft na herstart');assert.deepEqual(h.paren.EURUSD.groei,q.paren.EURUSD.groei,'geheugen blijft na herstart');
    assert.equal((await tel()).adressen[0].url,m1.adressen[0].url,'de telefoon blijft gekoppeld na herstart');assert.equal((await fetch(T+'/live',met)).status,200);
    assert.deepEqual(await(await zet(false)).json(),{aan:false,fout:'',adressen:[]});await assert.rejects(fetch(T+'/live',met));const nieuwe=(await(await zet(true)).json()).adressen[0].url;assert.notEqual(nieuwe,m1.adressen[0].url);assert.equal((await fetch(T+'/live',met)).status,401,'een oude code werkt nooit meer');
    console.log('server goed: melding, uitkomst, herstart, alleen lezen');
  }finally{await stop(s);fs.rmSync(thuis,{recursive:true,force:true});}
})().catch(e=>{console.error('FOUT',e.message);process.exit(1);});
