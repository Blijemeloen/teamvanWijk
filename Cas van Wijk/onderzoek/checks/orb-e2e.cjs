// Ketentest V27.47: kopje ORB in een echte browser. DEEL=kantoor (zonder ORB-EA), ea (nagebootste ORB-EA), overgang (range en uitbraak live).
// TVW_PROG="$PWD/../kantoor/Programma" KLOK=<ms UTC> DEEL=<deel> bash checks/fund-run.sh checks/orb-e2e.cjs [map voor schermfoto's]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict');
const {load}=require('../o2/mt5.cjs'),{U}=require('../o2/stratG.cjs'),PROG=process.env.TVW_PROG||path.join(__dirname,'../../kantoor/Programma'),DEEL=process.env.DEEL||'kantoor',FOTO=process.argv[2],URL_='http://127.0.0.1:18764/';
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW'),W=ms=>new Promise(r=>setTimeout(r,ms)),NU=()=>+process.env.TVW_FAKE_NOW+(Date.now()-+process.env.START_REAL),M5=3e5,M15=9e5;
const D=JSON.parse(fs.readFileSync(PROG+'/orb-dossier.json','utf8')),schrijf=(f,x)=>{fs.mkdirSync(path.dirname(MAP+'/'+f),{recursive:true});fs.writeFileSync(MAP+'/'+f+'.t',x);fs.renameSync(MAP+'/'+f+'.t',MAP+'/'+f)};
let n=0;const ok=t=>{n++;console.log('OK',t)},nl=(x,d=2)=>new Intl.NumberFormat('nl-NL',{minimumFractionDigits:d,maximumFractionDigits:d}).format(x);
// Candlebestand zoals TeamVanWijk het schrijft: de laatste 150 M15-candles met de lopende erbij.
const B=load('M5').map(b=>({...b,t:U(b.t)}));let goud=null;
function candles(t){let a=0,z=B.length;while(a<z){const m=(a+z)>>1;B[m].t<=t?a=m+1:z=m}const K=[];for(let i=Math.max(0,a-460);i<a;i++){const b=B[i],q=Math.floor(b.t/M15)*M15,x=b.t+M5<=t?b:{o:b.o,h:b.o,l:b.o,c:b.o},k=K.at(-1);if(!k||k.t!==q)K.push({t:q,o:x.o,h:x.h,l:x.l,c:x.c});else{k.h=Math.max(k.h,x.h);k.l=Math.min(k.l,x.l);k.c=x.c}}goud=K;
 schrijf('candles/XAUUSD.txt',K.slice(-150).map(k=>['M15',k.t/1000,k.o,k.h,k.l,k.c,100].join(';')).join('\r\n')+'\r\n')}
(async()=>{
 candles(NU());const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1440,height:1000}}),errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.clock.install({time:NU()-2000});await pg.goto(URL_);await pg.waitForTimeout(3000);
 const foto=async(naam,o={fullPage:true})=>{if(FOTO)await pg.screenshot({path:FOTO+'/orb-'+DEEL+'-'+naam+'.png',...o})},post=(r,x)=>pg.evaluate(([r,x])=>tvwBridge(r,x).catch(e=>({fout:e.message})),[r,x]),deel=d=>pg.innerText('[data-deel='+d+']'),live=()=>pg.evaluate(()=>tvwBridge('orb'));
 const veld=async w=>pg.evaluate(w=>[...document.querySelectorAll('[data-deel=detail] dt')].find(x=>x.textContent===w)?.nextSibling.textContent,w),kies=i=>pg.click('[data-deel=nu] .sessie:nth-child('+i+')');
 const uit=async d=>{const l=pg.locator('[data-deel='+d+'] details:not([open]) > summary');for(let i=0;i<40&&await l.count();i++)await l.first().click();A.equal(await l.count(),0)};
 const schoon=async()=>A.doesNotMatch(await pg.innerText('.orb'),/null|undefined|NaN|\[object/);
 await pg.click('[data-nav=orb]');await pg.waitForSelector('[data-deel=nu] .sessie');await W(700);

 if(DEEL==='kantoor'){
  const x=await live();A.equal(x.ea,null);A.equal(x.sessies.length,4);A.match(await deel('nu'),/De ORB-EA draait niet/);
  for(const [i,s] of x.sessies.entries()){await kies(i+1);await W(200);A.match(await deel('detail'),new RegExp('^'+s.naam.replace(/[().]/g,'.')));A.ok((await veld('Status')).includes(s.status));if(s.hoog!=null){A.equal(await veld('Range High'),nl(s.hoog));A.equal(await veld('Range Low'),nl(s.laag));A.equal(await pg.locator('[data-deel=grafiek] line.range').count(),2);A.ok((await veld('Rangegrootte')).startsWith('$'+nl(s.hoog-s.laag)))}
   if(s.richting){A.match(await veld('Bevestiging'),s.richting>0?/BUY/:/SELL/);A.equal(await veld('Stop-loss'),nl(s.richting>0?s.laag:s.hoog));A.match(await veld('Entry'),/niet gehandeld/)}}
  ok('vier sessies kloppen met de gegevens, met twee blauwe lijnen');await schoon();
  const bev=x.sessies.find(s=>s.status==='BREAKOUT BEVESTIGD');A.ok(bev);await kies(x.sessies.indexOf(bev)+1);await foto('1-boven');
  const t1=await pg.textContent('[data-tel=opening]');await W(2500);A.notEqual(await pg.textContent('[data-tel=opening]'),t1);ok('aftellen loopt ('+t1+')');
  // muis boven de grafiek toont de candle
  await pg.locator('[data-deel=grafiek] svg').scrollIntoViewIfNeeded();const vak=await pg.locator('[data-deel=grafiek] svg').boundingBox();await pg.mouse.move(vak.x+vak.width*.3,vak.y+vak.height/2);A.match(await pg.innerText('[data-deel=grafiek] .tip'),/open .* hoog .* laag .* slot/);ok('grafiek toont de candle onder de muis');
  // instelling van de pagina
  const ea=pg.locator('[data-deel=ea]');A.equal(await ea.locator('select').first().locator('option').count(),19);await ea.locator('select').first().selectOption({label:'$10 (A)'});await ea.locator('select').nth(1).selectOption({label:'0,50%'});await ea.locator('button.primary').click();await W(900);
  const y=await live();A.deepEqual([y.doel,y.risicoPct],[{soort:'dollar',waarde:10},.5]);const tr=y.sessies.find(s=>s.id===bev.id).trade;A.ok(Math.abs(Math.abs(tr.doel-tr.instap)-10)<1e-6);A.ok(!tr.lots||tr.risico<=y.geld.vermogen*.005+1e-6);A.deepEqual(JSON.parse(fs.readFileSync(MAP+'/orb/instellingen.json','utf8')),{doel:{soort:'dollar',waarde:10},risicoPct:.5});ok('winstdoel en risico bewaard, plan rekent mee ('+tr.lots+' lot)');
  for(const [o,re] of [[{doel:{soort:'dollar',waarde:11},risicoPct:.5},/winstdoel/],[{doel:{soort:'rr',waarde:1},risicoPct:2},/risico/],[{},/winstdoel/]])A.match((await post('orb-instellen',o)).fout,re);
  A.equal(await pg.evaluate(()=>fetch('/tvw/orb-denk',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).then(r=>r.status)),400);ok('foute keuze en verzoek zonder sleutel geweigerd');
  A.equal(await pg.evaluate(()=>fetch('/TVW-ORB.mq5').then(r=>r.text())),fs.readFileSync(PROG+'/../TVW-ORB.mq5','utf8'));ok('EA te downloaden, gelijk aan het bestand');
  // historie
  A.equal(await pg.locator('.warmte tbody td').count(),19*6);A.equal(await pg.locator('[data-deel=historie] .beeld path').count(),D.jaren.find(j=>j[0]===0&&j[1]===9).slice(2).filter(Boolean).length);
  for(const [o,j,p,s] of [[0,9,2,0],[4,7,2,0],[1,5,4,1],[3,18,6,0],[2,0,5,0]]){for(const [i,v] of [o,j,p,s].entries())await pg.locator('[data-deel=historie] .rij select').nth(i).selectOption(String(v));const r=D.varianten.find(q=>q[0]===s&&q[1]===o&&q[2]===j&&q[3]===p).slice(4),T=await pg.locator('[data-deel=historie] .tegel strong').allInnerTexts();A.deepEqual(T.slice(0,5).map(q=>q.replace(/^\+/,'')),[nl(r[0],0),nl(r[2],1)+'%',nl(r[4],1)+'%',nl(r[5])+'%',nl(r[6],1)+'%']);A.equal(T[5],nl(r[7]))}
  ok('cijfers gelijk aan het dossier bij vijf keuzes');await uit('historie');await W(300);await schoon();await foto('2-historie');
  A.equal(await pg.locator('#orb-vergelijking > .schuif tbody tr').count(),7);A.equal(await pg.locator('#orb-vergelijking .team .tegel').count(),6);const oordeel=await pg.innerText('#orb-vergelijking .team');A.match(oordeel,/1\.3 snel challenge 53%/);A.match(oordeel,/ORB alleen op een aparte demo/);ok('vergelijking met 1.0, 1.2 en 1.3 en oordeel per medewerker');
  // team: gratis modus opent de kopieerroute met de cijfers, met een sleutel gaat er een echte teamopdracht uit
  A.equal(await pg.evaluate(()=>engine()),'free');await pg.click('#orb-vergelijking button');await W(700);const tekst=await pg.inputValue('textarea[placeholder^="Wat wil je weten"]');A.ok(tekst.length<=4000&&/1\.2 geen haast/.test(tekst)&&/Verzin geen cijfers/.test(tekst),tekst.length);await pg.evaluate(()=>closeModal());
  const op=await pg.evaluate(async()=>{const oud=startJob,m=state.mode;let k;startJob=(...a)=>{k=a};state.mode='api';document.querySelector('#orb-vergelijking button').click();await new Promise(r=>setTimeout(r,300));state.mode=m;startJob=oud;return [...k,view.page]});A.equal(op[0],'auto');A.ok(op[1].length<8000);A.equal(op.at(-1),'jobs');ok('teamknop: '+tekst.length+' tekens naar je eigen AI, of een echte teamopdracht');
  await pg.click('[data-nav=orb]');
  // brein: start vanzelf, daarna extra ronde
  let br;for(let i=0;i<60;i++){br=await pg.evaluate(()=>tvwBridge('orb-brein'));if(br.toon&&!br.bezig)break;await W(500)}A.ok(br.toon,'brein start niet: '+br.fout);A.equal(br.fout,'');A.equal(br.toon.vragen.length,10);const g0=br.toon.getest;A.equal(g0,br.toon.begin+40);
  await pg.waitForFunction(()=>/Laatste ronde/.test(document.querySelector('[data-deel=brein]').innerText),null,{timeout:25000});await pg.click('[data-deel=brein] .rij button');for(let i=0;i<60;i++){br=await pg.evaluate(()=>tvwBridge('orb-brein'));if(!br.bezig&&br.toon.getest>g0)break;await W(500)}
  A.equal(br.toon.getest,g0+500);const hyp=fs.readFileSync(MAP+'/orb/hypothesen-2026.csv','utf8').trim().split(/\r?\n/);A.equal(hyp.length,541);A.ok(fs.readFileSync(MAP+'/orb/kennis.txt','utf8').startsWith('1;'));ok('brein: 40 regels vanzelf, 500 op de knop, elke regel met uitslag bewaard');
  await pg.waitForFunction(g=>document.querySelector('[data-deel=brein]').innerText.replace(/\./g,'').includes(String(g)),br.toon.getest,{timeout:25000});await uit('brein');await W(200);await schoon();await foto('3-brein');
  const open=await pg.locator('[data-deel=brein] details[open]').count();await pg.evaluate(()=>{orbOnderzoek.toon(document.querySelector('[data-deel=historie]'),document.querySelector('[data-deel=brein]'))});await W(900);A.equal(await pg.locator('[data-deel=brein] details[open]').count(),open);ok('uitklappers blijven open na verversen');
  // kennis voor het bestaande brein
  const k=await pg.evaluate(async()=>{for(let i=0;i<40&&(await officeMemory()).docs.filter(d=>d.topic==='orb').length<6;i++)await new Promise(r=>setTimeout(r,500));const m=await officeMemory(),d=m.docs.filter(d=>d.topic==='orb');return {n:d.length,uniek:new Set(d.map(x=>x.url)).size,vraag:WijkKennis.ask(m,'Welke sessie is het beste bij de opening range breakout op goud?').map(x=>x.title),lessen:(await orbOnderzoek.lessen()).map(x=>x.passage.length)}});
  A.equal(k.n,6);A.equal(k.uniek,6);A.ok(k.vraag.some(t=>/TVW-ORB/.test(t)));A.ok(k.lessen.every(l=>l>=90&&l<=1600),k.lessen.join());ok('zes lessen in het bestaande brein, vindbaar bij een vraag');
  await pg.click('[data-nav=hulp]');await W(1000);await pg.click('[data-deel=controle] button');await pg.waitForSelector('[data-deel=controle] table',{timeout:40000});const c=(await pg.$$eval('[data-deel=controle] tr',r=>r.map(x=>x.innerText.replace(/\s+/g,' ')))).find(x=>/TVW-ORB/.test(x));A.match(c||'',/Goed TVW-ORB De ORB-EA draait niet/);ok('Controle noemt de ORB-EA');
  await pg.click('[data-nav=orb]');await W(600);
  for(const [naam,w,h] of [['4-breed',1920,1080],['5-laptop',1130,800],['6-telefoon',390,844]]){await pg.setViewportSize({width:w,height:h});await W(900);A.ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),naam+' schuift opzij');await foto(naam)}
  await pg.setViewportSize({width:1440,height:1000});await pg.click('[data-act=theme]');await W(700);await foto('7-licht');ok('past op breed scherm, laptop en telefoon');
 }

 if(DEEL==='ea'){
  // Nagebootste ORB-EA op een eigen demo. Range en tijden komen uit de candles, zodat het kantoor het ermee eens moet zijn.
  const kaal=(await live()).sessies,CODE={azie:'AZI',londen:'LON',newyork:'NYK',beurs:'BRS'},START={azie:540,londen:480,newyork:480,beurs:570},laatste=goud.at(-1);let mod=()=>{},aan=true,tweede=false,ruw=null;
  const stand=(login,later=0)=>{const d={versie:'1.00',tijd:Math.floor(NU()/1000)-later,rekening:login,demo:true,handelt:true,waarom:'',symbool:'XAUUSD',valuta:'EUR',vermogen:25000,vandaag:0,terugval:1.2,bid:laatste.c,ask:laatste.c+.21,koersTijd:Math.floor(NU()/1000)+5,contract:{tickSize:.01,tickValue:.85,punt:.01,grootte:100,minLot:.01,maxLot:20,lotStap:.01,commissiePerLot:6},doelSoort:'rr',doelWaarde:1.5,risicoPct:.25,tweede:false,kennis:false,
    sessies:kaal.map(s=>({code:CODE[s.id],start:START[s.id],dag:s.dag/1000,open:s.open/1000,sluit:s.eind/1000,status:s.status,hoog:s.hoog||0,laag:s.laag||0,richting:s.richting,signaal:s.signaal/1000,instap:0,stop:0,doel:0,lots:0,risico:0,positie:0,reden:''}))};mod(d);return JSON.stringify(d)};
  const klok=setInterval(()=>{if(!aan)return;schrijf('orb/stand-7001.json',ruw||stand('7001'));if(tweede)schrijf('orb/stand-7002.json',stand('7002',2))},500);
  const u=kaal.find(s=>s.richting&&s.status==='BREAKOUT BEVESTIGD'),i=kaal.indexOf(u);A.ok(u);
  await pg.waitForFunction(()=>/handelt op demo 7001/.test(document.querySelector('[data-deel=nu]').innerText),null,{timeout:12000});let x=await live();A.ok(x.ea.vers);A.deepEqual(x.verschil,[]);A.equal(x.doelNaam,'1:1,5');A.equal(x.geld.valuta,'EUR');ok('EA gevonden, kantoor en EA zijn het eens over range en uitbraak');
  for(const status of ['WACHTEN OP SESSIE','RANGE OPBOUWEN','WACHTEN OP BREAKOUT','BREAKOUT BEVESTIGD','TRADE GEOPEND','TRADE GESLOTEN','TRADE AFGEWEZEN','SESSIE AFGEROND']){
   mod=d=>{const s=d.sessies[i];s.status=status;if(['TRADE GEOPEND','TRADE GESLOTEN','TRADE AFGEWEZEN'].includes(status))Object.assign(s,{instap:u.richting>0?u.hoog+1:u.laag-1,stop:u.richting>0?u.laag:u.hoog,doel:u.richting>0?u.hoog+30:u.laag-30,lots:status==='TRADE AFGEWEZEN'?0:.07,risico:status==='TRADE AFGEWEZEN'?0:61.5,positie:status==='TRADE GEOPEND'?88001:0,reden:status==='TRADE AFGEWEZEN'?'Groot dollarnieuws <img src=x onerror=alert(1)>':'Uitbraak bevestigd'})};
   await kies(i+1);await pg.waitForFunction(([i,s])=>document.querySelectorAll('[data-deel=nu] .sessie')[i].innerText.includes(s)&&document.querySelector('[data-deel=detail]').innerText.includes(s),[i,status],{timeout:9000});await schoon();
   if(status==='TRADE GEOPEND'){A.equal(await veld('Lotgrootte'),'0,07 lot');A.match(await veld('Risico'),/€ 61,50 · 0,25%/);A.doesNotMatch(await veld('Entry'),/niet gehandeld/);A.equal(await pg.locator('[data-deel=grafiek] line.doel').count(),1);await foto('1-trade')}
   if(status==='TRADE AFGEWEZEN'){A.match(await veld('Reden'),/Groot dollarnieuws <img/);A.equal(await pg.locator('.orb img').count(),0);A.match(await veld('Lotgrootte'),/–/)}}
  ok('alle acht statussen in beeld, tekst van de EA blijft tekst');
  // logboek: zelfde vorm als de EA schrijft
  const dag=u.dag/1000,sig=u.signaal/1000,kort=new Date(u.dag).toISOString().slice(2,10).replace(/-/g,''),c=CODE[u.id],regel=(d,s,b,r,lots,ris)=>['B',s+2,c,d,s,u.richting,b,r,'4300.00','4300.10','4290.00','4315.00',lots,ris,'0.21','1.000','2.100','1.000','1.000','0.300',1,1,-1].join(';');
  const oud=dag-7*86400,ok1=new Date(oud*1000).toISOString().slice(2,10).replace(/-/g,'');
  schrijf('orb/logboek-7001.txt',['R;'+dag+';'+c+';'+dag+';'+u.open/1000+';'+u.hoog+';'+u.laag,regel(oud,sig-7*86400,'geopend','Uitbraak boven de range','0.07','60.00'),'D;'+(oud+50000)+';88000;TVW-ORB '+c+' '+ok1+';4300.00;4315.00;93.00;-1.00;-2.00;doel',regel(dag,sig,'geopend','Uitbraak bevestigd','0.05','50.00'),'kapotte;regel','D;1;2'].join('\r\n')+'\r\n');
  mod=d=>{d.sessies[i].status='TRADE GEOPEND'};await W(3500);x=await live();A.equal(x.sessies[i].trade.lots,.05);A.equal(x.sessies[i].trade.instap,4300);A.equal(x.log.totaal.n,1);A.ok(Math.abs(x.log.totaal.R-1.5)<1e-9);A.equal(x.log.besluiten.length,2);A.match(await deel('log'),/1 gesloten trade, 1 met winst · samen 90,00 EUR · gemiddeld \+1,50R/);A.equal(await veld('Lotgrootte'),'0,05 lot');ok('na een herstart van de EA komt de trade uit het logboek');await foto('2-logboek');
  mod=d=>{d.sessies[i].hoog+=1};await W(3000);A.match(await deel('nu'),/andere range dan het kantoor/);mod=()=>{};ok('waarschuwt als EA en kantoor verschillen');
  tweede=true;await W(3000);A.match(await deel('nu'),/2 ORB-EA's/);tweede=false;ruw='{"tijd":';await W(3500);x=await live();A.ok(x.ea?.rekening==='7002');fs.unlinkSync(MAP+'/orb/stand-7002.json');await W(2500);A.equal((await live()).ea,null);ruw=null;ok('meer rekeningen gemeld, kapot bestand telt niet');
  mod=d=>{d.handelt=false;d.waarom='Alleen meekijken staat aan.'};await W(3000);A.match(await deel('nu'),/handelt niet: Alleen meekijken staat aan/);mod=()=>{};await W(1500);aan=false;await W(12500);A.match(await deel('nu'),/geeft geen teken meer sinds/);ok('stilgevallen EA wordt gemeld');clearInterval(klok);
  // Leren van trades: ORB apart, oordeel over de andere tactieken gelijk
  const leer=await pg.evaluate(async()=>{const acc='5550001',nu=Date.now(),mk=(id,strategy,pnl,extra={})=>({id:tvwHex32('t'+id),market:'XAU/USD',strategy,account:acc,at:nu-(40-id)*36e5,closedAt:nu-(39-id)*36e5,position:String(id),side:'LONG',pnl,riskMoney:100,r:pnl/100,ctx:{session:'Londen',trend:'Met de D1-trend',news:'',day:'maandag',side:'Koop'},checked:true,...extra});
   const oud=tvwLearning;tvwLearning=Array.from({length:12},(_,i)=>mk(i,i%2?'Funded goud-trend: 48-uurs uitbraak (long)':'Handmatig',i%3?-100:220,i%2?{}:{manual:true}));const los=()=>{const s=tvwLearnState(acc);return JSON.stringify([s.groups.filter(g=>!/^TVW-ORB/.test(g.strategy)).map(({rows,...g})=>[g,rows.map(r=>tvwLossAnalysis(r,s.rows,s.rules))]),s.rules.filter(r=>!/TVW-ORB/.test(r.scope))])},voor=los();
   const pos=k=>({id:String(9000+k),market:'XAU/USD',side:k%2?'LONG':'SHORT',opened:nu-1000,entry:4300,sl:4290,slMoney:-50,brokerComment:'TVW-ORB '+['AZI','LON','NYK','BRS'][k%4]+' 261217'}),dicht=(k,p)=>({...pos(k),closed:nu-1000+k,opened:nu-36e5,exit:4290,pnl:p,exitReason:'Stop-loss'}),waarsch=tvwManualWarnings.length;
   await tvwLearnManual({account:acc,positions:[pos(1),pos(2)],closed:[]});await tvwLearnManual({account:acc,positions:[],closed:Array.from({length:130},(_,k)=>dicht(k,-50))});const s=tvwLearnState(acc),r={voor,na:los(),orb:tvwLearning.filter(x=>x.orb).length,rest:tvwLearning.filter(x=>!x.orb).length,groepen:s.groups.map(g=>g.strategy),waarsch:tvwManualWarnings.length-waarsch,R:tvwLearning.find(x=>x.position==='9001')?.r,paneel:tvwLearnPanel().textContent};tvwLearning=oud;return r});
  A.equal(leer.voor,leer.na);A.equal(leer.orb,100);A.equal(leer.rest,12);A.equal(leer.waarsch,0);A.equal(leer.groepen.filter(g=>/^TVW-ORB (Azië|Londen|New York|aandelenopening)$/.test(g)).length,4);A.match(leer.paneel,/TVW-ORB Londen · Kijkt alleen mee/);ok('Leren van trades: ORB apart per sessie, oordeel over de rest exact gelijk');
 }

 if(DEEL==='overgang'){
  // Het candlebestand wordt net als in MT5 elke minuut herschreven; hier elke 2 seconden om niet te hoeven wachten.
  const wacht=process.env.VAN,naar=process.env.NAAR,id=process.env.SESSIE;const klok=setInterval(()=>candles(NU()),2000),s=async()=>(await live()).sessies.find(x=>x.id===id),L=[];await kies(['azie','londen','newyork','beurs'].indexOf(id)+1);
  let x=await s();A.equal(x.status,wacht);L.push(x.status);const range=[x.hoog,x.laag];await foto('voor-'+naar.replace(/ /g,'-'));const t=Date.now();while(Date.now()-t<75000){x=await s();if(x.status!==L.at(-1))L.push(x.status);if(x.status===naar)break;await W(400)}
  A.deepEqual(L,[wacht,naar]);const na=NU();await pg.waitForFunction(n=>document.querySelector('[data-deel=detail]').innerText.includes(n),naar,{timeout:6000});if(naar==='BREAKOUT BEVESTIGD'){A.deepEqual([x.hoog,x.laag],range);A.ok(na-x.signaal<6000&&na>=x.signaal);A.match(await veld('Bevestiging'),x.richting>0?/BUY bevestigd/:/SELL bevestigd/)}else{A.ok(x.hoog>x.laag);A.equal(x.kaarsen.length,2);A.equal(await pg.locator('[data-deel=grafiek] line.range').count(),2);A.match(await deel('detail'),/omhoog/)}
  await schoon();await foto('na-'+naar.replace(/ /g,'-'));clearInterval(klok);ok(wacht+' → '+naar+' live in beeld');
 }
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
