'use strict';
// Test forex-geheugen met kunstmatige koersen na het einde van het geheugen. node test/test.cjs
// 1. groeit het geheugen goed door uit MT5-bestanden? 2. werkt de server: melding, uitkomst, herstart, alleen lezen?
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

// server
(async()=>{
  const thuis=fs.mkdtempSync(path.join(process.env.TMPDIR||os.tmpdir(),'forex-')),bron=path.join(thuis,'MetaQuotes','Terminal','Common','Files','TvW','candles'),poort=18779,O='http://127.0.0.1:'+poort;fs.mkdirSync(bron,{recursive:true});
  const start=()=>new Promise((ok,nee)=>{const p=spawn(process.execPath,[path.join(PRG,'server.cjs')],{env:{...process.env,APPDATA:thuis,LOCALAPPDATA:thuis,FOREX_POORT:poort,FOREX_RONDE:250}});let t='';p.stdout.on('data',x=>{t+=x;if(t.includes('Koersen uit MT5')||t.includes('Nog geen koersen'))ok({p,tekst:()=>t});});p.stderr.on('data',x=>t+=x);p.on('exit',()=>nee(Error(t)));setTimeout(()=>nee(Error('start duurt te lang '+t)),20000).unref();});
  const stop=s=>new Promise(ok=>{s.p.removeAllListeners('exit');s.p.on('exit',ok);s.p.kill();}),wacht=ms=>new Promise(r=>setTimeout(r,ms)),st=async()=>(await fetch(O+'/stand')).json();
  let s=await start();
  try{
    assert(s.tekst().includes('Nog geen koersen'));let q=await st();assert.equal(q.paren.EURUSD.prijs,null);
    for(const f of['/','/kern.js','/geheugen/EURUSD.js','/geheugen/kansen.js']){const r=await fetch(O+f);assert.equal(r.status,f==='/'&&!fs.existsSync(path.join(PRG,'index.html'))?500:200,f);}
    for(const f of['/server.cjs','/geheugen/..%2f..%2fserver.cjs','/../server.cjs','/onzin'])assert.equal((await fetch(O+f)).status,404,f);
    assert.equal((await fetch(O+'/stand',{method:'POST'})).status,405);
    await new Promise(ok=>require('http').get({host:'127.0.0.1',port:poort,path:'/stand',headers:{host:'kwaad.example'}},r=>{assert.equal(r.statusCode,403);r.resume();r.on('end',ok);}));
    // rustig verloop onder een sterk niveau, dan er naartoe
    const z=g0.zones(g0.s.dc+.5*g0.s.at,g0.s.dc+8*g0.s.at)[0]||g0.zones(g0.s.dc-9*g0.s.at,g0.s.dc-.5*g0.s.at).at(-1);assert(z,'geen sterk niveau in de buurt');
    const doel=z.k*K.G*g0.pip,kant=doel>g0.s.dc?-1:1,ver=doel+kant*1.6*g0.s.at,rij=[];let p=g0.s.dc;const d0=Math.floor(g0.s.tot/K.DAG);
    const balk=naar=>{const i=rij.length,o=p;p+=Math.max(-.0004,Math.min(.0004,naar-p));rij.push([(d0+Math.floor(i/288))*K.DAG+i%288*300,o,Math.max(o,p)+.0001,Math.min(o,p)-.0001,p]);},schrijf=()=>{fs.writeFileSync(path.join(bron,'x.tmp'),mt5(g0,rij,5));fs.renameSync(path.join(bron,'x.tmp'),path.join(bron,'EURUSD.txt'));};
    for(let i=0;i<100;i++)balk(ver);schrijf();await wacht(1200);q=await st();
    assert(Math.abs(q.paren.EURUSD.prijs-p)<1e-5,'prijs');const voor=q.log.length;assert(!q.log.some(x=>x.live),'nog geen live melding');
    while(kant<0?rij.at(-1)[2]<doel:rij.at(-1)[3]>doel)balk(doel+-kant*.0002);schrijf();await wacht(1200);q=await st();
    const m=q.log.filter(x=>x.soort==='niveau'&&x.live);console.log('melding:',JSON.stringify(m));assert.equal(m.length,1,'precies een live melding');assert(Math.abs(m[0].k-z.k)<=4);assert.equal(m[0].uit,null);assert(q.log.length>voor);
    const na=doel+kant*.8*g0.s.at;for(let i=0;i<40;i++)balk(na);schrijf();await wacht(1200);q=await st();
    const u=q.log.find(x=>x.id===m[0].id);console.log('uitkomst:',u.uit);assert.equal(u.uit,'D','de prijs draaide terug');assert.equal(q.log.filter(x=>x.soort==='niveau'&&x.live).length,1);
    const bestanden=fs.readdirSync(bron);assert.deepEqual(bestanden,['EURUSD.txt'],'server schrijft niets bij MT5');
    await stop(s);s=await start();const h=await st();assert.deepEqual(h.log,q.log,'logboek blijft na herstart');assert.deepEqual(h.paren.EURUSD.groei,q.paren.EURUSD.groei,'geheugen blijft na herstart');
    console.log('server goed: melding, uitkomst, herstart, alleen lezen');
  }finally{await stop(s);fs.rmSync(thuis,{recursive:true,force:true});}
})().catch(e=>{console.error('FOUT',e.message);process.exit(1);});
