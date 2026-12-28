// Ketentest V27.46: doorlopende sessie, lots, nieuws, leren en instapmomenten. Gebruik vanuit de map onderzoek:
// DEEL=regels|sessie|vensters|weigering|herstart|storing|signaal TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/sessie-e2e.cjs [map voor schermfoto's]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict'),{spawn,execSync}=require('child_process');
const URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms)),DEEL=process.env.DEEL||'regels',FOTO=process.argv[2];
const APP=path.join(__dirname,'../run34/app'),MAP=APP+'/MetaQuotes/Terminal/Common/Files/TvW',EA=path.join(__dirname,'mock/mock-ea-fund.log');
const nu=()=>+process.env.TVW_FAKE_NOW+Date.now()-+process.env.START_REAL;
const stuur=o=>fs.writeFileSync(MAP+'/stuur.json',JSON.stringify(o)),orders=()=>fs.readFileSync(EA,'utf8').split('\n').filter(r=>r.includes(' ORDER '));
let n=0;const ok=t=>{n++;console.log('OK',t)};
const tot=async(f,wat,s=30)=>{for(let i=0;i<s*4;i++){const x=await f();if(x)return x;await W(250)}throw Error('niet gelukt binnen '+s+' s: '+wat)};
(async()=>{
 const b=await chromium.launch(),ctx=await b.newContext({viewport:{width:1440,height:1000}}),errs=[];await ctx.clock.install({time:nu()-1000});
 const open=async()=>{const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto(URL);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(400);return p};
 const live=p=>p.evaluate(()=>({s:tvwLive.session&&{id:tvwLive.session.id,active:!!tvwLive.session.active,wacht:!!tvwLive.session.wacht,rondes:tvwLive.session.rounds,rol:tvwRolling(tvwLive.session),bind:tvwLive.session.binding,over:(tvwLive.session.end-Date.now())/36e5,orders:tvwLive.session.orders},log:(tvwLive.session?.log||[]).map(x=>x.line+(x.n?' ×'+x.n:'')),elders:tvwElders,cfg:tvwLive.config}));
 const logt=(p,re,s)=>tot(async()=>(await live(p)).log.find(x=>re.test(x)),re,s),foto=async(p,naam)=>{if(FOTO)await p.screenshot({path:FOTO+'/'+naam+'.png',fullPage:true})};
 const snel=(p,s=1)=>p.evaluate(x=>{const l=tvwLive.session;l.config.interval=x;clearTimeout(tvwLiveTimer);tvwNext(l)},s),paneel=p=>p.click('[data-key=live]').then(()=>W(300));
 const fonds=(p,start=100000)=>p.evaluate(async s=>{tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:s};await tvwDoc('funded-profiel',tvwFundedProfile)},start);
 const begin=async p=>{await paneel(p);if(!await p.isVisible('[data-tactiek="1.3"]'))await p.click('details.andere > summary');await p.click('[data-tactiek="1.3"]');await W(300);await p.click('button:has-text("Start sessie")');await tot(async()=>(await live(p)).s?.rondes>0,'eerste ronde')};

 if(DEEL==='regels'){
  const p=await open();
  const r=await p.evaluate(()=>{
   const out={},T=(eq,cur,q)=>({equity:eq,currency:cur,maxRisk:2,quotes:{XAUUSD:{contract:100},BTCUSD:{contract:1},...q}}),lot=(m,soort,eq,dist,wens,cur='USD',q={})=>{tvwFundMode=soort;return tvwLotRisk({strategy:m==='XAU/USD'?tvwFundTrend:tvwFundBtc,market:m,entry:4000,stop:4000-dist},T(eq,cur,q),wens)};
   out.een=lot('XAU/USD','challenge',10000,60,.35);out.kwart=lot('XAU/USD','challenge',10000,60,.14);out.fundeen=lot('XAU/USD','funded',10000,60,.31);out.fundklein=lot('XAU/USD','funded',10000,60,.29);
   out.groot=lot('XAU/USD','challenge',5000,60,.7);out.bijna=lot('XAU/USD','challenge',10000,88,.7);out.euro=lot('XAU/USD','challenge',10000,60,.35,'EUR',{EURUSD:{bid:1.2,ask:1.2}});out.geen=lot('XAU/USD','challenge',10000,60,.35,'EUR');
   out.ander=tvwLotRisk({strategy:'Crypto-trend: 20-daagse uitbraak BTC/ETH',market:'BTC/USD',entry:100000,stop:95000},T(10000,'USD'),.7);
   // duizenden willekeurige gevallen langs de rekenregel van de EA (MakeOrder)
   let mis=0,boven=0,max=0,over=0,s=1;const rnd=()=>(s=s*16807%2147483647)/2147483647;
   for(let i=0;i<40000;i++){
    const goud=rnd()<.5,m=goud?'XAU/USD':'BTC/USD',eq=5000*Math.exp(rnd()*3.7),dist=goud?3+rnd()*90:300+rnd()*6000,wens=.02+rnd()*.78,soort=rnd()<.5?'challenge':'funded',x=lot(m,soort,eq,dist,wens),een=.01*(goud?100:1)*dist/eq*100;
    const n0=Math.floor(wens/een+.5),grens=Math.floor(.9/een+1e-9),deel=soort==='challenge'?.25:.5,n=Math.max(Math.min(n0,grens),een<=.9&&wens>=deel*een?1:0);
    if(!n){if(!x.skip)mis++;continue}
    if(x.skip){mis++;continue}
    if(x.risk>.9)boven++;
    const drift=(rnd()-.5)*.03,verlies=een*(1+drift)+.01*(goud?100:1)*.1/eq*100,ea=Math.floor(x.risk/verlies+1e-9);max=Math.max(max,ea*een);
    if(x.risk>=.9-1e-9){over++;continue} // tegen de grens aan mag de EA een lot lager uitkomen of weigeren
    if(Math.abs(ea-n)>(n<=10?0:Math.ceil(n*.05)))mis++; // bij heel veel lots: hooguit 5% kleiner
   }
   out.fuzz={mis,boven,max,over};
   const pos=[{market:'XAUUSD',strategy:tvwFundTrend,side:'LONG',entry:3950,price:4000,sl:3900,volume:.6,slMoney:-3000,pnl:3000}];
   out.cap=['challenge','funded'].map(k=>{tvwFundMode=k;return tvwFundCapStops(pos,100000,95000,100000)});out.capRauw=JSON.stringify(out.cap);
   const U=(...a)=>Date.UTC(...a),f=(m,c,a)=>tvwFundFresh(m,c,a);
   out.vers=[f('XAU/USD',U(2026,11,17,22),U(2026,11,17,23,0,30)),f('XAU/USD',U(2026,11,17,22),U(2026,11,17,23,59)),f('XAU/USD',U(2026,11,18,22),U(2026,11,20,23,1)),f('XAU/USD',U(2026,6,16,21),U(2026,6,16,22,5)),f('XAU/USD',U(2026,11,17,20),U(2026,11,17,20,30))];
   out.oud=[f('XAU/USD',U(2026,11,17,22),U(2026,11,18,0,5)),f('XAU/USD',U(2026,11,18,22),U(2026,11,21,0,5)),f('XAU/USD',U(2026,11,17,15),U(2026,11,17,16,30)),f('BTC/USD',U(2026,11,17,22),U(2026,11,17,23,5)),f('XAU/USD',U(2026,11,10,22),U(2026,11,17,23,5))];
   const L=[...tvwLearning],e=(o)=>({market:'XAU/USD',strategy:tvwFundAsia,at:Date.now(),...o}),bl=a=>{tvwLearning=a;return tvwFundBlocked('XAU/USD',tvwFundAsia,Date.now()-6e4)};
   const P=tvwPortfolio;tvwPortfolio={positions:[]};
   out.dicht=[bl([]),bl([e({final:true})]),bl([e({final:true}),e({final:true})]),bl([e({final:true}),e({final:true}),e({final:true})]),bl([e({})]),bl([e({final:true,position:'7'})])].map(Boolean);tvwLearning=L;tvwPortfolio=P;
   return out});
  const rond=x=>[+(x.real??0).toFixed(3),x.risk];
  A.deepEqual(rond(r.een),[.6,.63]);A.deepEqual(rond(r.kwart),[0,undefined]);A.match(r.kwart.skip,/kleinste lot is 0,60% risico/);A.deepEqual(rond(r.fundeen),[.6,.63]);A.match(r.fundklein.skip,/Te klein/);
  A.match(r.groot.skip,/1,20%/);A.deepEqual(rond(r.bijna),[.88,.9]);A.deepEqual(rond(r.euro),[.5,.525]);A.deepEqual([r.geen,r.ander],[{risk:.35},{risk:.7}]);ok('lots: dichtstbijzijnde lot, nooit boven 0,90%, ook met een rekening in euro');
  A.equal(r.fuzz.mis,0);A.equal(r.fuzz.boven,0);A.ok(r.fuzz.max<=.9);ok('lots: 40.000 willekeurige gevallen gelijk aan de rekenregel van de EA (hoogste risico '+r.fuzz.max.toFixed(3)+'%)');
  console.log(r.capRauw);A.notDeepEqual(r.cap[0],r.cap[1]);ok('plafond: vast 4,5% in de challenge, met rem bij funded');
  A.deepEqual(r.vers,[true,true,true,true,true]);A.deepEqual(r.oud,[false,false,false,false,false]);ok('goud: eerste uur na de dagpauze en het weekend telt mee, andere gaten niet');
  A.deepEqual(r.dicht,[false,false,false,true,true,true]);ok('na een weigering door MT5 nog hooguit twee pogingen in dat uur');
  const a=await p.evaluate(async()=>{
   tvwLearning=[];tvwPortfolio=await tvwRequest('/tvw/portfolio');tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:100000};
   const t=await tvwReadTerminal();await tvwNews();const cfg={strategies:[tvwChalPack13]},g=await tvwLoadGoldLong();await tvwUpdateShadow(g);
   const kijk=async()=>{const q=await tvwMarketData('XAU/USD',t);q.goldLong=g;return tvwAnalyse('XAU/USD',q,Date.now(),tvwLiveTactics(cfg))},kort=r=>({d:r.direction,s:r.strategy,f:r.riskFactor,b:r.baseRisk,reden:r.reason,cond:(r.audit?.conditions||[]).join(' | ')}),uit={};
   uit.gewoon=kort(await kijk());const kal=tvwCalendar,ev=m=>({at:Date.now(),events:[{title:'CPI',country:'USD',impact:'High',time:Date.now()+m*6e4}]});
   tvwCalendar=ev(90);uit.straks=kort(await kijk());tvwCalendar=ev(20);uit.dicht=kort(await kijk());tvwCalendar=kal;
   const oud=tvwLearnCheck;tvwLearnCheck=()=>({block:true,factor:0,reason:'Pauze na verliezen',note:''});uit.kijktmee=kort(await kijk());tvwSettings.leerVast=true;uit.grijptin=kort(await kijk());tvwSettings.leerVast=false;tvwLearnCheck=oud;
   const m=tvwModelAvailable,v=tvwReview;let n=0;tvwModelAvailable=()=>true;tvwReview=async()=>{n++;return []};
   tvwSettings.mode='auto';await tvwReviewLiveOrder({strategy:tvwFundAsia});uit.auto=n;await tvwReviewLiveOrder({strategy:tvwStrategies[0]});uit.ander=n;tvwSettings.mode='claude';await tvwReviewLiveOrder({strategy:tvwFundAsia});uit.claude=n;tvwSettings.mode='auto';tvwModelAvailable=m;tvwReview=v;
   return uit});
  A.equal(a.gewoon.d,'LONG');A.equal(a.gewoon.s,a.straks.s);A.equal(a.gewoon.f,a.straks.f);A.doesNotMatch(a.straks.cond,/gehalveerd/);A.equal(a.dicht.d,'WACHTEN');A.match(a.dicht.reden,/Nora: CPI/);ok('nieuws: wel wachten rond het bericht, geen half risico meer');
  A.equal(a.kijktmee.d,'LONG');A.equal(a.kijktmee.f,a.gewoon.f);A.equal(a.grijptin.d,'WACHTEN');ok('leren van trades kijkt alleen mee, tenzij je het vinkje zet');
  A.deepEqual([a.auto,a.ander,a.claude],[0,1,2]);ok('geen veto van Claude op 1.0 tot en met 1.3, behalve bij Altijd Claude');
  // bijwerken vanaf V27.45: instellingen blijven, de oude sessie gaat niet stil verder en Controle wijst op de afwijking
  await p.evaluate(async()=>{const c={hours:24,interval:300,markets:['XAU/USD','BTC/USD'],strategies:[tvwChalPack13],auto:true,total:20,open:8,cooldown:0,repeat:false,losses:20};delete tvwSettings.leerVast;await tvwDoc('eigen',tvwSettings);
   await tvwDoc('live',{config:c,session:{id:'a'.repeat(32),config:{...c},active:true,account:'5550001',binding:'218-0-0-0-0',end:Date.now()+36e5,rounds:9,signals:1,log:[{at:Date.now(),line:'oud'}],orders:[],lastOrder:0}})});
  await p.reload();await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(2500);const u=await live(p);
  A.deepEqual([u.s.active,u.s.wacht,u.cfg.interval,u.cfg.strategies.length,u.cfg.doorlopend],[false,false,300,1,true]);A.match(u.log[0],/Start een nieuwe sessie/);A.equal(await p.evaluate(()=>tvwLearnWatch(tvwFundAsia)),true);
  await p.evaluate(()=>document.querySelector('[data-nav=hulp]').click());await W(600);await p.click('[data-deel=controle] button');await p.waitForFunction(()=>!document.querySelector('[data-deel=controle] button').disabled&&document.querySelector('[data-deel=controle] table'),null,{timeout:40000});
  A.match((await p.innerText('[data-deel=controle]')).replace(/\s+/g,' '),/Let op Instellingen van de sessie Wijkt af van de test: kijkt maar elke 5 minuten\./);ok('bijwerken vanaf V27.45: instellingen blijven en Controle wijst op het verschil');
 }

 if(DEEL==='sessie'){
  const p=await open();await fonds(p);await begin(p);await foto(p,'1-live');let l=await live(p);
  A.deepEqual([l.cfg.interval,l.cfg.open,l.cfg.markets.join(),l.cfg.doorlopend,l.s.rol],[60,10,'XAU/USD,BTC/USD',true,true]);A.ok(l.s.over>23.9);const id=l.s.id;ok('knop zet alles goed en de sessie loopt door');
  A.match(await p.innerText('.tvw-board'),/Actief, 24\/7: loopt door tot jij stopt/);
  await tot(()=>orders().length>0,'order van het Azië-signaal');ok('order verstuurd: '+orders()[0].split(' ORDER ')[1].slice(0,0)+orders()[0].match(/lots=.*/)[0]);
  await snel(p);await tot(async()=>(await live(p)).s.rondes>4,'rondes');const voor=orders().length;
  await p.reload();await logt(p,/De sessie loopt weer/,15);l=await live(p);A.equal(l.s.id,id);A.ok(l.s.active);A.equal(l.s.orders.length,1);await W(2500);A.equal(orders().length,voor);ok('na herladen loopt dezelfde sessie door, zonder dubbele order');
  // zonder doorlopend: zoals vroeger
  await paneel(p);await p.click('button:has-text("Stop sessie")');await tot(async()=>!(await live(p)).s.active,'gestopt');await p.click('.meerlive>summary');await p.click('label:has-text("24/7 door, tot ik stop") input');await W(300);await p.click('button:has-text("Start sessie")');await tot(async()=>(await live(p)).s?.active,'nieuwe sessie');A.equal((await live(p)).s.rol,false);
  await p.reload();await W(4500);l=await live(p);A.equal(l.s.active,false);A.ok(l.log.some(x=>/Start een nieuwe sessie/.test(x)));ok('zonder 24/7 stopt de sessie na herladen, zoals eerst');
 }

 if(DEEL==='vensters'){
  const p=await open();await fonds(p);await begin(p);await snel(p);let l=await live(p);const id=l.s.id;
  const q=await open();await tot(async()=>(await live(q)).elders,'tweede venster');await W(1800);l=await live(q);A.equal(l.elders,true);A.equal(l.s.active,false);await paneel(q);A.match(await q.innerText('.tvw-board'),/Loopt in een ander venster/);A.ok(await q.isDisabled('.tvw-board input[type=number]'));await foto(q,'2-tweede-venster');
  A.match(await q.evaluate(()=>tvwStartLive(false,true,tvwTerminal.binding).then(()=>'gestart',e=>e.message)),/ander venster/);ok('tweede venster kijkt alleen mee');
  await p.close();await tot(async()=>(await live(q)).s.active,'overname',35);A.equal((await live(q)).s.id,id);ok('eerste venster dicht: het tweede gaat verder met dezelfde sessie');
  await snel(q);const r=await open();await tot(async()=>(await live(r)).elders,'derde venster');await W(1800);A.equal((await live(r)).elders,true);await paneel(r);await r.click('button:has-text("Stop sessie")');
  await logt(q,/in een ander venster gestopt/,10);A.equal((await live(q)).s.active,false);ok('stop in het ene venster stopt ook het andere');
  await q.reload();await W(5000);l=await live(q);A.deepEqual([l.s.active,l.s.wacht],[false,false]);
  A.match(await q.evaluate(i=>tvwBridge('session-start',{...tvwLive.config,id:i,account:tvwTerminal.account,binding:tvwTerminal.binding,end:Date.now()+36e5}).then(()=>'gestart',e=>e.message),id),/sessie is gestopt/);ok('een gestopte sessie komt niet vanzelf terug');
 }

 if(DEEL==='weigering'){
  stuur({weiger:'Nagebootste weigering'});const p=await open();await fonds(p);await begin(p);await snel(p);
  await tot(()=>orders().length>=3,'drie pogingen',75);await W(4000);A.equal(orders().filter(x=>x.includes(';XAUUSD;')).length,3);A.ok((await live(p)).s.active);ok('geweigerde order: drie pogingen in dat uur, daarna wachten');
 }

 if(DEEL==='herstart'){
  const p=await open();await fonds(p);await begin(p);await tot(()=>orders().length===1,'order');await snel(p);let l=await live(p);const id=l.s.id,b1=l.s.bind;
  stuur({bind:'218-9-9-9-9'});await logt(p,/is opnieuw gestart/,20);l=await live(p);A.equal(l.s.id,id);A.ok(l.s.active);A.notEqual(l.s.bind,b1);await W(2500);A.equal(orders().filter(x=>x.includes('Azi')).length,0);A.equal(l.s.orders.length,1);ok('EA opnieuw gestart: de sessie loopt door op dezelfde rekening');
  stuur({bind:'218-9-9-9-9',geenPortfolio:true});await W(7500);const m=orders().length;await p.evaluate(()=>{tvwLearning=[]});
  await logt(p,/open trades nog niet bekend/,15);A.equal(orders().length,m);ok('geen order zolang de open trades niet bekend zijn');
  stuur({bind:'218-9-9-9-9',dagPnl:-5600});await logt(p,/dagverlieslimiet bereikt/,15);l=await live(p);A.ok(l.s.active);A.equal(orders().length,m);ok('dagverliesgrens: geen nieuwe orders, de sessie en het stopbeheer lopen door');
  await p.evaluate(()=>{const s=tvwLive.session;s.beat=Date.now()-4*864e5});await logt(p,/langer dan 3 dagen stil/,10);A.equal((await live(p)).s.active,false);ok('langer dan 3 dagen stil: eerst zelf kijken en opnieuw starten');
  stuur({bind:'218-9-9-9-9'});await W(1500);await paneel(p);await p.click('button:has-text("Start sessie")');await tot(async()=>(await live(p)).s.active,'nieuwe sessie');await snel(p);
  stuur({bind:'218-7-7-7-7',acc:'5550002'});await logt(p,/koppeling is gewijzigd/,20);l=await live(p);A.deepEqual([l.s.active,l.s.wacht],[false,false]);ok('andere rekening: de sessie stopt');
  // echt geld: nooit doorlopend
  stuur({bind:'218-6-6-6-6',mode:'live'});await W(1500);const e=await p.evaluate(async()=>{const t=await tvwReadTerminal(),fout=await tvwStartLive(false,false,t.binding).then(()=>'',x=>x.message);await tvwStartLive(false,true,t.binding);return {fout,rol:tvwRolling(tvwLive.session),uren:(tvwLive.session.end-Date.now())/36e5}});
  A.match(e.fout,/live-account/);A.equal(e.rol,false);A.ok(e.uren<=24);ok('echt geld: vraagt een bevestiging en loopt nooit vanzelf door');
 }

 if(DEEL==='storing'){
  const brug=()=>{spawn('node',['-r',__dirname+'/mock/fake-clock.cjs','-r',__dirname+'/mock/mock-fetch.cjs',process.env.TVW_PROG+'/bridge.cjs'],{env:{...process.env,TVW_FAKE_NOW:String(nu()),APPDATA:APP,LOCALAPPDATA:APP+'/../local'},stdio:'ignore',detached:true}).unref()},stop=()=>{try{execSync('pkill -f Programma/bridge.cjs')}catch{}};
  const rij=async(p,naam)=>{await p.evaluate(()=>document.querySelector('[data-nav=hulp]').click());await W(600);await p.click('[data-deel=controle] button');await p.waitForFunction(()=>!document.querySelector('[data-deel=controle] button').disabled&&document.querySelector('[data-deel=controle] table'),null,{timeout:40000});return p.$$eval('[data-deel=controle] tr',(r)=>r.map(x=>x.innerText.replace(/\s+/g,' ')))};
  const p=await open();await fonds(p);await begin(p);await tot(()=>orders().length===1,'order');await snel(p);let l=await live(p);const id=l.s.id;
  // het kantoor op de pc stopt en start weer
  stop();await logt(p,/Ronde mislukt/,15);A.ok((await live(p)).s.active);ok('storing: de sessie blijft staan en probeert het opnieuw');
  const hs=MAP+'/kantoor-hulp/hartslag.json',h=JSON.parse(fs.readFileSync(hs,'utf8'));A.ok(Math.abs(h.laatst-nu())<9e4);fs.writeFileSync(hs,JSON.stringify({laatst:nu()-8*36e5,stil:[]}));
  const ag=MAP+'/kantoor-hulp/agenda.json',ad=JSON.parse(fs.readFileSync(ag,'utf8'));fs.writeFileSync(ag,JSON.stringify({...ad,at:nu()-5*36e5}));fs.writeFileSync(APP+'/agenda-uit','x');
  brug();await tot(async()=>{const x=await live(p).catch(()=>null);return x?.log.some(r=>/De sessie loopt weer/.test(r))},'verder na herstart van het kantoor',40);l=await live(p);A.equal(l.s.id,id);A.ok(l.s.active);ok('kantoor op de pc opnieuw gestart: de pagina laadt vanzelf opnieuw en gaat verder');
  await W(1500);const c=await rij(p);console.log(c.join('\n'));await foto(p,'3-controle');
  A.ok(c.some(x=>/Let op Nieuwsagenda Vernieuwen lukt nu niet .*gebruikt de lijst van/.test(x)));ok('agenda: bij een storing telt de laatste goede lijst van deze week');
  A.ok(c.some(x=>/Let op Stilstand .* 8 uur stil/.test(x)));ok('controle laat zien dat de sessie 8 uur stilstond');
  A.ok(c.some(x=>/Goed Live sessie Loopt 24\/7 door tot jij stopt/.test(x))&&c.some(x=>/Goed Leren van trades/.test(x))&&c.some(x=>/Goed Kleinste lot Goud/.test(x))&&!c.some(x=>/Grootste lot/.test(x)));
  stuur({equity:400000});await tot(()=>p.evaluate(()=>tvwReadTerminal().then(t=>t.equity===400000)),'grote rekening',10);const g=await rij(p);
  A.ok(g.some(x=>/Let op Grootste lot De Azië-trade wil op deze rekening tot \d+,\d lot/.test(x))&&g.some(x=>/Let op Startsaldo en MT5 .*100\.000, maar MT5 heeft nu 400\.000/.test(x)));ok('controle: te lage lotgrens en verkeerd startsaldo vallen op');stuur({});
  // lijst van vorige week telt niet
  fs.writeFileSync(ag,JSON.stringify({at:nu()-5*36e5,lijst:ad.lijst.map(e=>({...e,date:new Date(Date.parse(e.date)-7*864e5).toISOString()}))}));stop();await W(500);brug();
  await tot(()=>fetch(URL+'tvw/hulp').then(r=>r.ok,()=>false),'brug',15);A.equal((await fetch(URL+'tvw/calendar')).status,400);ok('een lijst van vorige week telt niet: dan geen nieuwe orders');fs.unlinkSync(APP+'/agenda-uit');
 }

 if(DEEL==='signaal'){
  const p=await open();await fonds(p);await begin(p);await W(3000);const l=await live(p);console.log(l.log.join('\n'));console.log(orders().join('\n'));
  const s=await p.evaluate(()=>tvwLearning.map(x=>x.strategy));A.deepEqual(s,process.env.VERWACHT?[process.env.VERWACHT]:[]);ok('instapmoment: '+(s[0]||'geen order'));
 }
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
