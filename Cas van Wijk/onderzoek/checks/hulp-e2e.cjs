// Ketentest V27.45 tot V27.58: Controle, noodstop, demo-meter, agenda en kosten. Gebruik:
// TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/hulp-e2e.cjs [map voor schermfoto's]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict');
const FOTO=process.argv[2],URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms));
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW');
let n=0;const ok=t=>{n++;console.log('OK',t)};
const PROG=process.env.TVW_PROG||path.join(__dirname,'../../kantoor/Programma');
// Kosten bij jouw broker, los getest met eigen koersen en trades
async function kosten(){
 const K=require(PROG+'/kosten.cjs');A.deepEqual(['Koers raakt het hoogste punt van de laatste 48 uur (3700.12). Alleen long.','Koers raakt eenheid 2 van 4 bij 3720.50 (vorige instap + 1,0x ATR48).','Azië-signaal omlaag, tegen (laatste 120 dagen: mee 1.0R)',undefined].map(K.instappunt),[3700.12,3720.5,0,0]);
 let t0=Date.UTC(2026,11,30,12),q={XAUUSD:{bid:4000,ask:4000.4,time:0},BTCUSD:{bid:90000,ask:90009,time:0}},pf={live:true,account:'1',positions:[],closed:[]},kluis={},acc='1';
 const maak=()=>K({status:async()=>({account:acc,quotes:q}),portfolio:async()=>pf,sleutel:t=>'k'+t.account,optionalRead:async(m,f)=>kluis[f]||null,writeAtomic:async(m,f,x)=>{kluis[f]=x}});
 let k=maak(),nu=t0;const T=()=>({account:acc,quotes:q}),ronde=async(n=1)=>{for(let i=0;i<n;i++){nu+=6e4;q.XAUUSD.time=q.BTCUSD.time=nu;await k.meet(nu)}};
 await ronde(29);A.deepEqual(k.regels(T()),[]);await ronde(1);let r=k.regels(T());A.deepEqual(r.map(x=>[x.naam,x.stand,x.doe]),[['Kosten goud','goed',''],['Kosten bitcoin','goed','']]);A.match(r[0].tekst,/^Spread gemiddeld 40 cent\. De test rekent 64 cent/);A.match(r[1].tekst,/^Spread gemiddeld 9,00 dollar\. De test rekent 63,00 dollar/);
 // een koers die stilstaat telt niet mee
 q.XAUUSD.time=nu;q.BTCUSD.time=nu;const voor=k.stand().markt.XAUUSD.spread.n;await k.meet(nu+2*36e5);A.equal(k.stand().markt.XAUUSD.spread.n,voor);nu+=2*36e5;ok('spread per minuut, naast de test, en oude koersen tellen niet mee');
 // instap 0,40 boven het punt; de stop schuift op naar 4010 en sluit op 4009,20
 pf.positions=[{id:'7',market:'XAUUSD',side:'LONG',entry:4020.4,sl:3990,reason:'Koers raakt het hoogste punt van de laatste 48 uur (4020.00). Alleen long.'}];await ronde();pf.positions[0].sl=4010;await ronde();pf={...pf,positions:[],closed:[{id:'7',market:'XAUUSD',side:'LONG',exit:4009.2,exitReason:'Stop-loss'}]};await ronde(2);
 let g=k.stand().markt.XAUUSD;A.deepEqual([g.instap.n,g.stop.n],[1,1]);A.ok(Math.abs(g.instap.som-.4/4020*1e4)<1e-9&&Math.abs(g.stop.som-.8/4010*1e4)<1e-9);A.match(k.regels(T())[0].tekst,/Stops sloten gemiddeld 80 cent slechter dan ingesteld \(test 24 cent slechter, 1 gemeten\)\. De trend stapte gemiddeld 40 cent boven het instappunt in \(1 gemeten\)\.$/);
 // verkocht: de andere kant op; met de hand gesloten telt niet
 pf={...pf,positions:[{id:'8',market:'BTCUSD',side:'SHORT',entry:90000,sl:91000,reason:'x'},{id:'9',market:'BTCUSD',side:'LONG',entry:90000,sl:89000,reason:'x'}]};await ronde();pf={...pf,positions:[],closed:[{id:'8',market:'BTCUSD',side:'SHORT',exit:91018.2,exitReason:'Stop-loss'},{id:'9',market:'BTCUSD',side:'LONG',exit:90500,exitReason:'Handmatig'}]};await ronde();
 g=k.stand().markt.BTCUSD;A.deepEqual([g.stop.n,+g.stop.som.toFixed(3),g.instap.n],[1,2,0]);ok('stop en instap: hoeveel slechter dan bedoeld, ook bij verkopen');
 // na een herstart verder, een andere rekening begint opnieuw, een kapot bestand ook
 const n=k.stand().markt.XAUUSD.spread.n;k=maak();await ronde();A.equal(k.stand().markt.XAUUSD.spread.n,n+1);q.XAUUSD.ask=4001;await ronde(200);r=k.regels(T());A.equal(r[0].stand,'let');A.match(r[0].doe,/meer dan in de test/);acc='2';A.deepEqual(k.regels(T()),[]);await ronde();A.equal(k.stand().markt.XAUUSD.spread.n,1);kluis['kosten-k3.json']='{kapot';acc='3';await ronde();A.equal(k.stand().markt.XAUUSD.spread.n,1);ok('kosten blijven bewaard per rekening en dure spread geeft een waarschuwing');
}
(async()=>{
 await kosten();
 const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1440,height:1000}}),errs=[];pg.on('pageerror',e=>errs.push(e.message));
 const klok={time:+process.env.TVW_FAKE_NOW+(Date.now()-+process.env.START_REAL)-2000};
 await pg.clock.install(klok);await pg.goto(URL);await pg.waitForTimeout(4000);
 const foto=async(naam,p=pg)=>{if(FOTO)await p.screenshot({path:FOTO+'/'+naam+'.png',fullPage:true})};
 const post=(route,body)=>pg.evaluate(([r,b])=>tvwBridge(r,b).catch(e=>({fout:e.message})),[route,body]);
 const orders=()=>fs.existsSync(MAP+'/results')?fs.readdirSync(MAP+'/results').length:0;

 // zonder sleutel mag niemand de noodstop bedienen
 const kaal=await pg.evaluate(()=>fetch('/tvw/noodstop',{method:'POST',headers:{'Content-Type':'application/json'},body:'{"aan":true}'}).then(r=>r.status));
 A.equal(kaal,400);ok('noodstop geweigerd zonder sleutel van de pagina');

 await pg.click('[data-nav=hulp]');await W(1500);
 A.match(await pg.textContent('[data-deel=meter]'),/Vul een keer in/);
 A.match((await post('meter-instellen',{account:'5550001',start:'2027-01-01',saldo:100000,fase:1})).fout,/startdatum/);
 A.match((await post('meter-instellen',{account:'5550001',start:'2026-12-01',saldo:0,fase:1})).fout,/startsaldo/);
 A.match((await post('meter-instellen',{account:'1',start:'2026-12-01',saldo:1,fase:1})).fout,/gewijzigd/);ok('foute invoer van de meter geweigerd');
 const vul=async(start,saldo,fase)=>{const d='[data-deel=meter] ';if(await pg.$(d+'details:last-of-type summary'))await pg.click(d+'details:last-of-type summary');
  await pg.fill(d+'input[type=date]',start);await pg.fill(d+'input[type=number]',String(saldo));await pg.locator(d+'select').last().selectOption(String(fase));await pg.click(d+'button.primary');await W(900);return pg.textContent('[data-deel=meter] h3')};
 // de rekening staat op 100.000; het startsaldo bepaalt dus de stand
 A.equal(await vul('2026-11-18',101000,1),'Normaal');await foto('1-controle');ok('meter normaal: 99,0 op dag 30');
 A.equal(await vul('2026-11-18',105100,1),'Laag, maar komt voor');ok('meter laag: 95,1 op dag 30');
 A.equal(await vul('2026-11-18',107000,1),'Ongewoon laag');ok('meter ongewoon: 93,5 op dag 30');
 A.equal(await vul('2026-11-18',90900,1),'Doel gehaald');A.equal(await vul('2026-11-18',95200,2),'Doel gehaald');A.equal(await vul('2026-11-18',95300,2),'Normaal');ok('meter doel: 10% in fase 1, 5% in fase 2');
 A.equal(await vul('2026-11-18',112000,1),'Onder de verliesgrens');A.equal(await vul('2026-12-17',100000,1),'Te vroeg om te oordelen');ok('meter verliesgrens en eerste dagen');
 const tac=async(t,...a)=>{const d='[data-deel=meter] ';if(!await pg.isVisible(d+'select'))await pg.click(d+'details:last-of-type summary');await pg.locator(d+'select').first().selectOption(t);await pg.locator(d+'details:last-of-type').evaluate(e=>{e.open=true});await pg.fill(d+'input[type=date]',a[0]);await pg.fill(d+'input[type=number]',String(a[1]));await pg.locator(d+'select').last().selectOption(String(a[2]));await pg.click(d+'button.primary');await W(900);return [await pg.textContent(d+'h3'),await pg.innerText(d.trim())]};
 let mt=await tac('halen','2026-11-18',101000,1);A.equal(mt[0],'Normaal');A.match(mt[1],/Demo-meter voor Challenge halen/);A.match(mt[1],/doel 111\.100/);A.deepEqual(await pg.evaluate(()=>tvwBridge('meter').then(m=>[m.doel,m.laatste,m.kleur])),[110,180,'goed']);A.match(await pg.textContent('[data-deel=meter]'),/Vergeleken met 976 starts van Challenge halen.*kosten van FTMO/);await foto('1b-halen');mt=await tac('halen','2026-11-18',109000,1);A.equal(mt[0],'Ongewoon laag');mt=await tac('halen','2026-11-18',100500,2);A.equal(mt[0],'Normaal');A.match(await pg.textContent('[data-deel=meter]'),/789 starts/);
 mt=await tac('funded','2026-11-18',90000,1);A.equal(mt[0],'Normaal');A.doesNotMatch(mt[1],/doel/);A.deepEqual(await pg.evaluate(()=>tvwBridge('meter').then(m=>[m.doel,m.laatste,Math.round(m.stand)])),[null,357,111]);await foto('1c-funded');mt=await tac('funded','2026-11-18',105000,1);A.equal(mt[0],'Ongewoon laag');mt=await tac('1.3','2026-11-18',101000,1);A.match(mt[1],/Demo-meter voor 1\.3/);ok('meter kent Challenge halen (fase 1 en 2) en Funded houden (geen doel)');
 A.equal(await vul('2026-08-01',101000,1),'Normaal');A.match(await pg.textContent('[data-deel=meter]'),/De test loopt tot dag 90/);ok('meter na dag 90');
 const m0=await pg.evaluate(()=>tvwBridge('meter'));A.equal(m0.punten.at(-1)[1].toFixed(2),(1e5/101000*100).toFixed(2));ok('stand = vermogen gedeeld door startsaldo');
 await vul('2026-11-18',101000,1);

 A.match(await pg.textContent('[data-deel=agenda]'),/geen groot dollarnieuws/);ok('agenda zonder groot nieuws');
 await pg.evaluate(()=>{const nu=Date.now();tvwCalendar={at:nu,events:[{title:'Non-Farm Employment Change',country:'USD',impact:'High',time:nu+12e5,forecast:'150K',previous:'120K'},{title:'CPI y/y',country:'GBP',impact:'High',time:nu+36e5},{title:'Core PCE',country:'USD',impact:'High',time:nu+90e6}]};document.querySelector('[data-nav=overview]').click();document.querySelector('[data-nav=hulp]').click()});await W(800);
 const ag=await pg.textContent('[data-deel=agenda]');A.match(ag,/Non-Farm Employment Change is over 20 min/);A.doesNotMatch(ag,/CPI y\/y/);await pg.click('[data-deel=agenda] input');await W(300);A.match(await pg.textContent('[data-deel=agenda]'),/GBP · CPI/);ok('agenda met blokkade en andere landen');

 await pg.click('[data-deel=controle] button');await pg.waitForSelector('[data-deel=controle] table',{timeout:40000});
 A.doesNotMatch(await pg.innerText('.hulp'),/null|undefined|NaN/);
 const c=await pg.$$eval('[data-deel=controle] tr',r=>r.map(x=>x.innerText.replace(/\s+/g,' ')));console.log(c.join('\n'));
 A.ok(c.some(x=>/Goed MetaTrader 5/.test(x))&&c.some(x=>/Goed Historie goud/.test(x))&&c.some(x=>/Let op Live sessie/.test(x)));await foto('2-controle-uitslag');ok('controle leest echte standen');

 // noodstop: sessie loopt, order wordt geweigerd, stopbeheer gaat door
 const proef=await pg.evaluate(async()=>{
  tvwSettings.mode='own';tvwLearning=[];await tvwReadTerminal();tvwCalendar.at=0;await tvwNews();tvwPortfolio=await tvwRequest('/tvw/portfolio');
  tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:100000};
  Object.assign(tvwLive.config,{markets:['XAU/USD','BTC/USD'],strategies:[tvwChalPack13],auto:true,total:10,open:8,cooldown:0,repeat:false,losses:5,interval:900,hours:1,pick:null});
  document.querySelector('#noodstop').click();await new Promise(r=>setTimeout(r,800));
  tvwLive.session=null;const voor=(await tvwRequest('/tvw/portfolio')).positions.map(p=>p.sl);
  await tvwStartLive(false,true,tvwTerminal.binding);
  for(let i=0;i<40&&tvwLive.session.rounds<1;i++)await new Promise(r=>setTimeout(r,500));await new Promise(r=>setTimeout(r,5000));
  return {voor,na:(await tvwRequest('/tvw/portfolio')).positions.map(p=>p.sl),log:tvwLive.session.log.map(x=>x.line),orders:tvwLive.session.orders.length,actief:tvwLive.session.active,balk:document.querySelector('#noodbalk').innerText,knop:document.querySelector('#noodstop').hidden};
 });
 console.log(proef.log.filter(x=>/NOODSTOP|[Ss]top/.test(x)).join('\n'));
 A.ok(proef.log.some(x=>/NOODSTOP staat aan/.test(x)));A.equal(proef.orders,0);A.equal(orders(),0);ok('noodstop: geen enkele order naar MT5');
 A.notDeepEqual(proef.voor,proef.na);A.ok(proef.actief);ok('noodstop: stops van open trades schuiven door ('+proef.voor[0]+' naar '+proef.na[0]+')');
 A.match(proef.balk,/NOODSTOP AAN/);A.ok(proef.knop);await foto('3-noodstop');
 A.equal(JSON.parse(fs.readFileSync(MAP+'/kantoor-hulp/noodstop.json','utf8')).aan,true);ok('noodstop bewaard voor na opnieuw starten');
 A.match((await post('noodstop',{aan:false})).fout,/Bevestig/);A.match((await post('noodstop',{aan:'ja'})).fout,/Kies/);
 await pg.click('#noodbalk button');await pg.click('#dialogbody .primary');await W(700);A.ok(await pg.isHidden('#noodbalk'));ok('uitzetten vraagt een bevestiging');
 const later=await pg.evaluate(async()=>{const s=tvwLive.session,k=s.rounds;clearTimeout(tvwLiveTimer);tvwRunLive(s);for(let i=0;i<40&&s.rounds<=k;i++)await new Promise(r=>setTimeout(r,500));await new Promise(r=>setTimeout(r,3000));const x=s.orders.length;await tvwStopLive('klaar');return x});
 A.ok(later>0);ok('na uitzetten gaan orders weer door ('+later+')');

 for(const [naam,w,h] of [['4-laptop',1130,800],['5-telefoon',390,844]]){await pg.setViewportSize({width:w,height:h});await W(400);await foto(naam);
  A.ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),naam+' schuift opzij');}
 ok('past op laptop en telefoon');
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
