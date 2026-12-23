// Ketentest V27.45: Controle, noodstop, demo-meter en agenda. Gebruik:
// TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/hulp-e2e.cjs [map voor schermfoto's]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict');
const FOTO=process.argv[2],URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms));
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW');
let n=0;const ok=t=>{n++;console.log('OK',t)};
(async()=>{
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
