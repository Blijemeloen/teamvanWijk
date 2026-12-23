// Ketentest V27.51: 1.3 Plus en Opnieuw beginnen in het echte kantoor. DEEL=regels|gelijk|handel|verlies|slot|meter|opnieuw|weigeren. Gebruik vanuit de map onderzoek:
// TACTIEK=plus KLOK=1793779230000 DEEL=handel TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/plus-e2e.cjs [map voor schermfoto's]
// De nagebootste MT5 heeft een eigen rekening (zie snel-e2e.cjs): orders worden posities, stops gaan af en het saldo telt mee.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict');
const URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms)),DEEL=process.env.DEEL||'regels',FOTO=process.argv[2],U=36e5,D=864e5;
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW'),EA=path.join(__dirname,'mock/mock-ea-fund.log'),PROG=process.env.TVW_PROG||path.join(__dirname,'../../kantoor/Programma');
let n=0,sprong=0;const ok=t=>{n++;console.log('OK',t)};
const nu=()=>+process.env.TVW_FAKE_NOW+Date.now()-+process.env.START_REAL+sprong,logEA=soort=>fs.readFileSync(EA,'utf8').split('\n').filter(r=>r.includes(' '+soort+' ')).map(r=>r.split(' '+soort+' ')[1]);
const leg=(f,x)=>{fs.writeFileSync(f+'.t',x);fs.renameSync(f+'.t',f)},stuur=o=>leg(MAP+'/stuur.json',JSON.stringify(o)),rek=()=>JSON.parse(fs.readFileSync(MAP+'/rekening.json','utf8'));
const tot=async(f,wat,s=30)=>{for(let i=0;i<s*4;i++){const x=await f();if(x)return x;await W(250)}throw Error('niet gelukt binnen '+s+' s: '+wat)};
const dagNL=t=>new Date(t).toLocaleDateString('sv-SE',{timeZone:'Europe/Amsterdam'}),som=(q,f)=>q.reduce((s,x)=>s+f(x),0);

function regels(){
 const S=require(PROG+'/snel.js'),t0=Date.UTC(2026,10,10,9),m=o=>({nu:t0,saldo:1e5,vermogen:1e5,dag:0,open:0,posities:[],gesloten:[],...o}),stap=(r,o)=>S.stap(r,m(o)).ronde;
 const nieuw=o=>S.begin({account:'5550001',nu:t0,saldo:1e5,...o}),r=nieuw({soort:'plus'}),snel=nieuw();A.equal(r.soort,'plus');A.equal('soort' in snel,false);A.match(r.log[0].tekst,/^Fase 1 begint/);A.match(snel.log[0].tekst,/^Challenge 1, fase 1 begint/);
 A.deepEqual([S.geldig(r),S.geldig({...r,poging:2}),S.geldig({...snel,poging:2}),S.geldig({...r,soort:'x'}),S.geldig(JSON.parse(JSON.stringify(r)))],[true,false,true,false,true]);ok('een ronde van 1.3 Plus heeft een challenge; een oude ronde zonder soort is van de snelle versie');
 let k=stap(r,{saldo:89000,vermogen:89000,dag:-6000});A.deepEqual([k.status,k.sluit,k.straks],['kwijt','kwijt',null]);A.match(k.log[0].tekst,/De challenge is verloren\. De ronde is klaar\./);k=stap(r,{open:1,vermogen:9e4});A.deepEqual([k.status,k.sluit],['sluit','kwijt']);A.equal(stap(snel,{saldo:89000,vermogen:89000,dag:-6000}).status,'wacht');ok('verloren is klaar: er komt geen tweede challenge, bij de snelle versie nog wel');
 let w=stap(stap({...r,dagen:['1','2','3','4']},{nu:t0+200*D,open:1,vermogen:110000}),{nu:t0+200*D+U,saldo:110010,vermogen:110010});A.deepEqual([w.status,w.straks,dagNL(w.tot)],['wacht',{poging:1,fase:2},'2027-06-01']);
 w=stap(w,{nu:w.tot+6e4,saldo:110010,vermogen:110010});A.deepEqual([w.status,w.fase,w.start,w.soort],['loopt',2,110010,'plus']);w=stap(stap(w,{nu:w.vanaf+U,open:1,vermogen:115600}),{nu:w.vanaf+2*U,saldo:115600,vermogen:115600});A.equal(w.status,'gehaald');A.match(w.log[0].tekst,/Beide fases gehaald op dag 20\d\. De ronde is klaar\./);ok('geen tijdslimiet: na 200 dagen loopt fase 1 gewoon door naar fase 2');
 const pos=(id,o)=>({id,market:'XAUUSD',side:'LONG',opened:t0,sl:4000,slMoney:-900,swap:0,...o}),v=stap(r,{open:2,posities:[pos('1'),pos('2')]});A.deepEqual(S.maat(v,'XAUUSD:LONG',t0,1e5,.2),{ruimte:.2,risico:.2});A.equal(S.maat(v,'XAUUSD:LONG',t0,1e5,.9).risico,0);ok('ook bij 1.3 Plus hoogstens 2% verlies per idee, gerekend na rem en filter');
}

(async()=>{
 if(DEEL==='regels'){regels();console.log(n+' controles goed');return}
 const b=await chromium.launch(),ctx=await b.newContext({viewport:{width:1440,height:1000},acceptDownloads:true}),errs=[];await ctx.clock.install({time:nu()-1000});
 const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));p.on('dialog',d=>d.accept());await p.goto(URL);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(400);
 const foto=async naam=>{if(FOTO)await p.screenshot({path:FOTO+'/'+naam+'.png',fullPage:true})},logt=()=>p.evaluate(()=>(tvwLive.session?.log||[]).map(x=>x.line)),staat=async re=>(await logt()).some(x=>re.test(x));
 const ronde=()=>p.evaluate(()=>tvwSnelRondes['5550001']?.ronde||null),tegel=()=>p.evaluate(()=>[...document.querySelectorAll('section.tvw-tile')].map(x=>x.innerText).find(x=>/1\.3 Plus ·/.test(x))||'');
 const klaar=async(id='plus')=>{await p.click('[data-nav=overview]');await W(200);await p.click('[data-key=live]');await W(300);await p.click('[data-tactiek="'+id+'"]');await W(300)},start=()=>p.click('button:has-text("Start sessie")');
 // Zie snel-e2e.cjs: eerst MT5 en de brug op de nieuwe tijd, dan de pagina, en nooit midden in een ronde van de sessie.
 const haak=()=>p.evaluate(()=>{if(tvwRunLive.haak)return;const echt=tvwRunLive;window.tvwBezig=0;tvwRunLive=async s=>{window.tvwBezig++;try{return await echt(s)}finally{window.tvwBezig--}};tvwRunLive.haak=true}),rust=async()=>{await haak();await tot(()=>p.evaluate(()=>!window.tvwBezig),'ronde klaar')};await haak();
 const vooruit=async ms=>{while(ms>0){await rust();const s=Math.min(ms,2*D);ms-=s;sprong+=s;leg(path.join(__dirname,'../run34/sprong'),String(sprong));await tot(()=>rek().at>nu()-4000,'MT5 op de nieuwe tijd');await W(400);await p.clock.fastForward(s);await W(900);await rust()}};
 const rondes=()=>p.evaluate(()=>tvwLive.session?.rounds||0),minuut=async(wat,f,s=20)=>{const x=await rondes();await vooruit(6e4);await tot(async()=>await rondes()>x,'nieuwe ronde');return f?tot(f,wat,s):0};
 const niveau=m=>p.evaluate(m=>{const naam=m==='XAUUSD'?tvwPlusGoud:tvwPlusBtc,pl=tvwFundPlan[naam],h=tvwTerminal.quotes[m].bars.H1.filter(b=>b.t+36e5<=Date.now()),atr=tvwH1Atr(h),eigen=(tvwPortfolio?.positions||[]).filter(x=>x.market===m&&x.strategy===naam);return {px:eigen.length?Math.max(...eigen.map(x=>x.entry))+atr:Math.max(...h.slice(-pl.n).map(b=>b.h)),atr}},m);
 const filter=()=>p.evaluate(()=>tvwShadowFactor);
 const vrijNu=(r,m,side,start)=>(start*.02+som([...r.positions,...r.dicht.filter(q=>q.closed*1000+U>r.at)].filter(q=>q.market===m&&q.side===side),q=>q.pnl??(q.sl-q.entry)*(q.side==='LONG'?1:-1)*q.volume*(m==='XAUUSD'?100:1)))/r.eq*100;
 // Het risico dat het kantoor hoort te vragen: dichtstbijzijnde lot, hoogstens 0,90% en hoogstens de ruimte van dit idee, plus de kleine marge voor de EA.
 const verwacht=(o,r,start,wens)=>{const x=o.split(';'),een=.01*(x[4]==='XAUUSD'?100:1)*Math.abs(+x[7]-+x[8])/r.eq*100,vrij=vrijNu(r,x[4],x[5],start),wil=Math.min(wens,vrij),k=Math.min(Math.floor(wil/een+.5),Math.floor(Math.min(.9,vrij)/een+1e-9));
  return {wens,vraag:Math.min(.9,vrij,Math.ceil((k+Math.min(.5,.05*k))*een*1000)/1000),kreeg:+x[10],lots:+o.match(/lots=([\d.]+)/)[1],k}};
 const prijs={},koop=async(m,wens,start=1e5)=>{const a=await niveau(m);prijs[m]=+(a.px+.05*a.atr).toFixed(2);stuur({prijs});await W(1500);const voor=logEA('ORDER').length,r0=rek();await minuut('order '+m,()=>logEA('ORDER').length>voor);await W(1300);const o=logEA('ORDER').at(-1),v=verwacht(o,r0,start,wens);console.log(m,JSON.stringify(v));
  A.equal(o.split(';')[4],m);A.ok(Math.abs(v.kreeg-v.vraag)<.0021,'risico '+v.kreeg+' tegen '+v.vraag);A.equal(v.lots,Math.round(v.k)/100);return v};

 if(DEEL==='gelijk'){
  // De signalen zijn in snel-e2e.cjs al uur voor uur naast de testmotor gelegd. Hier: 1.3 Plus geeft op elk uur hetzelfde signaal als 1.3, met alleen een ander risico, bij elke stand van rem en filter.
  const {MK}=require(path.join(__dirname,'../o2/mkt.cjs')),rij=(X,k)=>X.H().filter((_,i,q)=>i>q.length-6500).map(b=>[b.t,b.o,b.h,b.l,b.c]);
  const z=await p.evaluate(async([XH,BH])=>{
   const u={uren:0,nu:0,mis:0,gewicht:0,azie:0,eerst:[]},bewaar=[tvwPortfolio,tvwLearning,tvwLive.session,tvwFundedProfile,tvwShadowFactor,tvwSnelRondes,tvwTerminal],H=36e5,DG=864e5,acc='5550001';
   tvwLearning=[];tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:1e5};tvwLive.session={active:true,account:acc,config:{auto:true,strategies:[tvwPlusPack]},orders:[]};
   const stand=(saldo,f)=>{tvwShadowFactor=f;tvwPortfolio={live:true,account:acc,balance:saldo,equity:saldo,positions:[]};tvwTerminal={...tvwTerminal,account:acc,equity:saldo};tvwSnelRondes={[acc]:{ronde:tvwSnel.begin({account:acc,nu:Date.now(),saldo:1e5,soort:'plus'})}}};
   const mode=cfg=>tvwLiveTactics({strategies:[cfg]}),remTest=s=>{const d=(1-s/1e5)*100;return d>6?.1:d>4?.25:d>2?.4:d>.5?.7:1};
   const vergelijk=(a,b,w,saldo,f)=>{u.uren++;if(a.state!==b.state||a.sign!==b.sign||a.stop!==b.stop||a.target!==b.target||a.fund?.level!==b.fund?.level){u.mis++;if(u.eerst.length<3)u.eerst.push([a.state,b.state,b.reason])}
    if(b.state!=='NU')return;u.nu++;const wil=Math.min(.9,1.25*w*remTest(saldo)*f),k=tvwFundRiskNow()*b.weight;if(Math.abs(k-wil)>1e-9){u.gewicht++;if(u.eerst.length<5)u.eerst.push(['risico',saldo,f,wil,k])}};
   const standen=[[1e5,1],[1e5,.5],[99400,1],[97500,1],[97500,.5],[95500,1],[93500,.5],[104000,1]];let i=0;
   for(const [B0,markt,oud,nieuw,w,n] of [[XH,'XAU/USD',tvwFundTrend,tvwPlusGoud,.7,48],[BH,'BTC/USD',tvwFundBtc,tvwPlusBtc,.5,96]]){const B=B0.map(([t,o,h,l,c])=>({t,o,h,l,c}));
    for(let j=130;j<B.length;j+=2){const kort=B.slice(j-123,j+1),at=B[j].t+H+3e4,hi=Math.max(...kort.slice(-n).map(b=>b.h)),px=j%4?hi*1.0001:B[j].c,[s,f]=standen[i++%standen.length];stand(s,f);mode(tvwChalPack13);const a=tvwFundTrendSetup({H1:kort},markt,at,px,oud);mode(tvwPlusPack);const c=tvwFundTrendSetup({H1:kort},markt,at,px,nieuw);vergelijk(a,c,w,s,f)}}
   const l=await tvwLoadGoldLong(true),open=new Map(l.M15.map(b=>[b.t,b.o])),uur=new Map(l.H1.map((b,k)=>[b.t,k]));
   for(const r of l.rows){const at=r.d*DG+2*H+3e4,k=uur.get(r.d*DG+H),px=open.get(r.d*DG+2*H);if(!(k>1500)||!px)continue;const lang={...l,H1:l.H1.slice(0,k+1)},[s,f]=standen[i++%standen.length];stand(s,f);mode(tvwChalPack13);const a=tvwFundAsiaSetup('XAU/USD',at,px,lang);mode(tvwPlusPack);const c=tvwFundAsiaSetup('XAU/USD',at,px,lang,tvwPlusAzie);u.azie++;vergelijk(a,c,.8,s,f)}
   mode(tvwChalPack13);const kort=XH.slice(-125).map(([t,o,h,l,c])=>({t,o,h,l,c}));u.uit=tvwFundTrendSetup({H1:kort},'XAU/USD',kort.at(-1).t+H+1,1e9,tvwPlusGoud).state;
   [tvwPortfolio,tvwLearning,tvwLive.session,tvwFundedProfile,tvwShadowFactor,tvwSnelRondes,tvwTerminal]=bewaar;return u;
  },[rij(MK.XAU),rij(MK.BTC5)]);
  console.log(JSON.stringify(z));A.deepEqual([z.mis,z.gewicht,z.uit],[0,0,'NIET']);A.ok(z.uren>5000&&z.nu>2000&&z.azie>150);ok(z.uren+' momenten: zelfde signaal, stop en doel als 1.3, en '+z.nu+' keer het risico 1,25 × gewicht × rem × filter, hoogstens 0,90%');
 }

 if(DEEL==='handel'){
  await klaar();await foto('p1-live');const c=await p.evaluate(()=>{const d=tvwLiveTactics(tvwLive.config).length;return {s:tvwLive.config.strategies.length,d,plus:tvwFundPlus,snel:tvwFundSnel,filter:tvwFundFilter,mode:tvwFundMode,i:tvwLive.config.interval,loop:tvwLive.config.doorlopend}});A.deepEqual(c,{s:1,d:3,plus:true,snel:false,filter:true,mode:'challenge',i:60,loop:true});A.match(await tegel(),/nog geen ronde op deze rekening/);ok('de kaart 1.3 Plus zet alles goed');
  await start();let r=await tot(ronde,'ronde');A.deepEqual([r.soort,r.status,r.poging,r.fase,r.start],['plus','loopt',1,1,1e5]);A.ok(await staat(/Tactiek: 1\.3 Plus/));const mt=await tot(()=>p.evaluate(()=>tvwBridge('meter').then(m=>m.tactiek==='plus'&&m)),'meter');A.deepEqual([mt.doel,mt.laatste,mt.instelling.saldo,mt.instelling.fase],[110,90,1e5,1]);ok('start: fase 1 met het saldo van de demo, en de demo-meter gaat vanzelf mee');
  await minuut();const f=await filter();A.ok([.5,1].includes(f));console.log('filter',f);await koop('XAUUSD',.875*f);await koop('BTCUSD',.625*f);ok('eerste orders: goud '+.875*f+'% en BTC '+.625*f+'% (filter ×'+f+')');
  await p.click('[data-key=live]');await W(400);console.log((await tegel()).replace(/\n+/g,' | ').slice(0,600));A.match(await tegel(),/Rem\s+uit/);A.doesNotMatch(await tegel(),/undefined|NaN|Infinity|van 90|Challenge/);await foto('p2-loopt');
  // goud op zijn stop: het gesloten saldo zakt en de rem gaat aan
  const g=rek().positions.find(x=>x.market==='XAUUSD'),val=1500;prijs.XAUUSD=+(g.entry-val/(g.volume*100)).toFixed(2);stuur({prijs});await tot(()=>!rek().positions.some(x=>x.market==='XAUUSD'),'stop geraakt',10);await vooruit(2*U);await minuut();const saldo=rek().bal,rem=saldo<=98000?.4:.7;A.ok(saldo<99500);
  await p.click('[data-key=live]');await W(400);A.match(await tegel(),new RegExp('Rem\\s+×0,'+(rem*10)+'0, saldo [\\d,]+% onder de start'));const v=await koop('XAUUSD',.875*await filter()*rem);A.ok(v.kreeg<.7);A.ok(await staat(/XAU\/USD/));ok('na verlies tot '+saldo+' vraagt goud nog '+v.wens.toFixed(3)+'%: de rem staat op ×'+rem);
  // herladen, doel van fase 1, wachten, fase 2 met hetzelfde basisrisico
  const voor=logEA('ORDER').length,stand=await ronde();await p.reload();await p.waitForFunction(()=>typeof tvwRunLive==='function');await haak();await W(3000);await tot(()=>staat(/De sessie loopt weer/),'loopt weer');await W(1500);A.equal(logEA('ORDER').length,voor);const na=await ronde();A.deepEqual([na.soort,na.begin,na.start,na.fase],['plus',stand.begin,stand.start,stand.fase]);ok('herladen: de ronde gaat door waar hij was, zonder dubbele order');
  stuur({prijs,saldo:111500});await tot(()=>rek().eq>=110000,'vermogen boven het doel',10);
  await minuut('alles dicht',()=>rek().positions.length===0);A.ok(await staat(/1\.3 Plus · Doel van fase 1 gehaald/));await minuut('wachten',async()=>(await ronde()).status==='wacht');r=await ronde();A.deepEqual(r.straks,{poging:1,fase:2});await p.click('[data-key=live]');await W(400);A.match(await tegel(),/Fase 2 begint/);ok('doel fase 1: alles dicht met saldo '+rek().bal+', fase 2 begint '+dagNL(r.tot));
  stuur({saldo:111500});await vooruit(r.tot-nu()-9e4);A.equal((await ronde()).status,'wacht');await vooruit(U);await minuut('fase 2',async()=>(await ronde()).status==='loopt');r=await ronde();A.deepEqual([r.fase,r.soort,r.start],[2,'plus',rek().bal]);A.deepEqual(await p.evaluate(()=>tvwBridge('meter').then(m=>[m.instelling.fase,m.doel,m.tactiek])),[2,105,'plus']);
  if(!rek().positions.length){for(const k in prijs)delete prijs[k];const o=await koop('BTCUSD',.625*await filter(),r.start);A.ok(o.kreeg>.2)}ok('fase 2 begint met saldo '+r.start+', met hetzelfde basisrisico als fase 1');
 }

 if(DEEL==='verlies'){
  await klaar();await start();let r=await tot(ronde,'ronde');await minuut();const x=await niveau('XAUUSD'),y=await niveau('BTCUSD'),pr={XAUUSD:+(x.px+.05*x.atr).toFixed(2),BTCUSD:+(y.px+.05*y.atr).toFixed(2)};stuur({prijs:pr});await W(1500);await minuut('twee orders',()=>logEA('ORDER').length>=2,25);await W(1500);
  const g=rek().positions.find(q=>q.market==='XAUUSD');pr.XAUUSD=+(g.entry-10500/(g.volume*100)).toFixed(2);stuur({prijs:pr});await tot(()=>rek().eq<=9e4,'vermogen onder de grens',10);await minuut('alles dicht',()=>rek().positions.length===0,30);await minuut('klaar',async()=>(await ronde()).status==='kwijt');
  A.ok(await staat(/1\.3 Plus · De challenge is verloren: vermogen .* 10% onder de start/));await p.click('[data-key=live]');await W(400);const t=await tegel();console.log(t.replace(/\n+/g,' | ').slice(0,400));A.match(t,/De challenge is verloren\. De ronde is klaar\./);await foto('p3-verloren');const v=logEA('ORDER').length;stuur({});await vooruit(26*U);await minuut();A.equal(logEA('ORDER').length,v);A.ok(await staat(/1\.3 Plus · geen nieuwe orders: De challenge is verloren/));ok('10% verlies: alles dicht, geen tweede challenge en geen orders meer');
  // Eruit gezet: Opnieuw beginnen sluit de ronde af, daarna start de sessie gewoon weer
  await p.click('button:has-text("Stop sessie")');await W(1000);const u=await p.evaluate(s=>tvwHerstart.begin({account:'5550001',start:s,alles:false}),rek().bal);console.log(JSON.stringify(u));A.equal(u.niet.length,0);A.ok(u.klaar.some(z=>/ronde is afgesloten/.test(z)));A.equal(await ronde(),null);await klaar();A.match(await tegel(),/Eerdere rondes: .* 1\.3 Plus challenge verloren/);
  await start();r=await tot(ronde,'nieuwe ronde');A.deepEqual([r.status,r.fase,r.start,r.soort],['loopt',1,rek().bal,'plus']);ok('na Opnieuw beginnen start fase 1 weer, met saldo '+r.start);
 }

 if(DEEL==='slot'){
  const melding=(strategies,live=true)=>p.evaluate(async([s,l])=>{Object.assign(tvwLive.config,structuredClone(tvwGoedPlus),{strategies:s.map(x=>({pak:tvwPlusPack,goud:tvwPlusGoud,dertien:tvwChalPack13,rust:tvwRustPack,snel:tvwSnelPack})[x])});const t=await tvwReadTerminal();return tvwStartLive(false,l,t.binding).then(()=>'gestart',e=>e.message)},[strategies,live]);
  for(const x of ['dertien','rust','snel'])A.match(await melding(['pak',x]),/Vink alleen (1\.3 Plus|de snelle versie|de rustige trend) aan/);ok('samen met een andere tactiek start hij niet');
  stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);for(const x of ['pak','goud'])A.match(await melding([x]),/1\.3 Plus werkt alleen op een demorekening/);A.equal(await ronde(),null);
  const brug=await p.evaluate(async()=>{const t=await tvwReadTerminal(),nu=Date.now(),q=t.quotes.XAUUSD,uit={demo:t.demo};uit.sessie=await tvwBridge('session-start',{...tvwGoedPlus,id:crypto.randomUUID().replaceAll('-',''),account:t.account,binding:t.binding,end:nu+36e5}).then(()=>'gestart',e=>e.message);
   const order=strategy=>({id:crypto.randomUUID().replaceAll('-',''),at:nu,expires:nu+3e5,market:'XAU/USD',side:'LONG',entry:q.ask,sl:q.ask-50,tp:q.ask+500,risk:.5,mode:'market',source:'handmatig',account:t.account,binding:t.binding,reference:q.time,reason:'proef',strategy,trigger:'proef',audit:{mode:'rules',decidedAt:nu,quoteAt:q.time,quoteSource:'MT5',direction:'LONG',market:'XAU/USD',conditions:['a','b','c','d']}});
   uit.order=[];for(const s of tvwPlusParts)uit.order.push(await tvwBridge('order',order(s)).then(()=>'geplaatst',e=>e.message));return uit});
  console.log(JSON.stringify(brug));A.equal(brug.demo,false);A.match(brug.sessie,/1\.3 Plus werkt alleen op een demorekening/);for(const x of brug.order)A.match(x,/1\.3 Plus werkt alleen op een demorekening/);A.equal(logEA('ORDER').length,0);A.match(await melding(['dertien'],false),/bevestiging voor een live-account/);ok('echt geld: de pagina en de brug weigeren de sessie en elke order; 1.3 vraagt nog steeds een bevestiging');
  // een ronde van de snelle versie op dezelfde demo: eerst afsluiten
  stuur({});await W(2500);await p.evaluate(async()=>{tvwSnelRondes={5550001:{ronde:tvwSnel.begin({account:'5550001',nu:Date.now()-9e6,saldo:1e5}),eerder:[]}};await tvwDoc('snelle-ronde',tvwSnelRondes)});A.match(await melding(['pak'],false),/nog een ronde van de snelle versie.*Nieuwe ronde beginnen/);
  await p.evaluate(async()=>{await tvwSnel.sluitAf('5550001')});A.equal(await melding(['pak'],false),'gestart');A.equal((await ronde()).soort,'plus');ok('een ronde van een andere tactiek gaat voor; na afsluiten start 1.3 Plus wel');
  await p.evaluate(()=>{tvwSnelRondes['5550001'].ronde.poging=2});await minuut();A.ok(await staat(/De stand van de ronde ontbreekt/));ok('een beschadigde stand: geen nieuwe orders, met uitleg');
 }

 if(DEEL==='meter'){
  const meter=()=>p.evaluate(()=>tvwBridge('meter')),hulp=()=>p.evaluate(()=>document.querySelector('[data-nav=hulp]').click());
  const rij=async()=>{await p.click('[data-deel=controle] button');await p.waitForFunction(()=>!document.querySelector('[data-deel=controle] button').disabled&&document.querySelector('[data-deel=controle] table'),null,{timeout:40000});return p.$$eval('[data-deel=controle] tr',r=>r.map(x=>x.innerText.replace(/\s+/g,' ')))},heeft=(c,re)=>A.ok(c.some(x=>re.test(x)),re+'\n'+c.join('\n'));
  await klaar();await hulp();await W(500);let c=await rij();console.log(c.join('\n'));heeft(c,/Goed Tactiek 1\.3 Plus is aangevinkt/);heeft(c,/Goed Ronde Nog niet begonnen/);heeft(c,/Goed Filter van 1\.3 Plus/);A.ok(!c.some(x=>/undefined|NaN|null|Fase en startsaldo/.test(x)));ok('Controle kent 1.3 Plus voor de start, met het filter');
  await p.click('[data-nav=overview]');await W(300);await p.click('[data-key=live]');await W(300);await start();await tot(ronde,'ronde');await tot(async()=>(await meter()).tactiek==='plus','meter');await hulp();await tot(async()=>/dag 90/.test(await p.innerText('[data-deel=meter]')),'meter op het scherm');
  const t=await p.innerText('[data-deel=meter]');console.log(t.replace(/\n+/g,' | ').slice(0,1200));A.match(t,/Demo-meter voor 1\.3 Plus/);A.doesNotMatch(t,/ROOD|undefined|NaN|null|niet aangevinkt|tweede/);await foto('p4-meter');ok('meter vergelijkt met 1.3 Plus tot dag 90');
  c=await rij();console.log(c.join('\n'));heeft(c,/Goed Ronde Fase 1, dag 1, startsaldo/);heeft(c,/Goed Markten voor 1\.3 Plus/i);heeft(c,/Goed Kleinste lot/);A.ok(!c.some(x=>/undefined|NaN|null|Infinity/.test(x)));ok('Controle laat de ronde zien');
  stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);c=await rij();heeft(c,/Fout Tactiek 1\.3 Plus is aangevinkt, maar dit is een rekening met echt geld/);ok('Controle ziet een rekening met echt geld');
 }

 // ---- Opnieuw beginnen ----
 const open=async(page='funded')=>{await p.evaluate(k=>document.querySelector('[data-nav='+k+']').click(),page);await W(300);await p.click('#fullview button:has-text("Opnieuw beginnen"), #consolebody button:has-text("Opnieuw beginnen")');await W(500)},toast=()=>p.innerText('#toast');
 // Een rekening met geschiedenis: een gewonnen en een verloren trade van gisteren, plus 40 oude trades waar het kantoor van leerde.
 const verleden=()=>p.evaluate(async()=>{const nu=Date.now(),D=864e5;tvwLearning=[...Array(40)].map((_,i)=>({id:(i+1).toString(16).padStart(32,'0'),market:'XAU/USD',strategy:tvwFundTrend,account:'5550001',at:nu-(i+2)*D,closedAt:nu-(i+2)*D+36e5,side:'LONG',risk:.5,entry:4000,sl:3990,tp:4050,pnl:i%3?-500:900,r:i%3?-1:1.8,equity:1e5,position:String(8000+i),checked:true,final:true}));await tvwDoc('brug-orders',tvwLearning);
  tvwFundedProfile={...tvwFundedDefault,program:'ftmo-2',stage:'phase2',currency:'USD',start:105000,highBalance:107000,dayBalance:106000,measuredAt:nu,boundAccountKey:null};await tvwDoc('funded-profiel',tvwFundedProfile);localStorage.setItem('tvw-high-balance.5550001','107000')});
 const leer=()=>p.evaluate(()=>tvwLearnRows('5550001').length);

 if(DEEL==='opnieuw'){
  // eerst twee echte gesloten trades in de MT5-historie
  await klaar();await start();await tot(ronde,'ronde');await minuut();const x=await niveau('XAUUSD'),y=await niveau('BTCUSD'),pr={XAUUSD:+(x.px+.05*x.atr).toFixed(2),BTCUSD:+(y.px+.05*y.atr).toFixed(2)};stuur({prijs:pr});await W(1500);await minuut('twee orders',()=>rek().positions.length>=2,25);await W(1500);
  for(const q of rek().positions)pr[q.market]=+(q.sl-1).toFixed(2);stuur({prijs:pr});await tot(()=>rek().positions.length===0,'gesloten',10);await minuut();await p.click('button:has-text("Stop sessie")');await W(1000);stuur({});await verleden();await W(1500);
  A.equal((await p.evaluate(()=>tvwRequest('/tvw/portfolio'))).closed.length,2);const oud=await leer();A.ok(oud>=40);const saldo=rek().bal;
  const trades=async()=>{await p.evaluate(()=>document.querySelector('[data-nav=portfolio]').click());await W(1800);return p.innerText('#tvw-closed-positions')},result=async()=>{await p.evaluate(()=>document.querySelector('[data-nav=results]').click());await W(1200);return p.innerText('.tvw-review')};
  const t0=await trades(),r0=await result();A.doesNotMatch(t0,/sinds je opnieuw begon/);A.doesNotMatch(r0,/Oude geschiedenis terughalen/);
  // 1. alleen Funded
  await open();const s0=await p.innerText('#dialogbody');console.log(s0.replace(/\n+/g,' | ').slice(0,1200));A.match(s0,/Rekening 5550001 · demo · saldo/);A.match(s0,/Het wordt FTMO 2-Step, Challenge\./);A.equal(await p.inputValue('#opnieuw input[type=number]'),String(saldo));A.doesNotMatch(s0,/undefined|NaN|null/);await foto('p5-opnieuw');
  await p.fill('#opnieuw input[type=number]','100000');await p.click('#opnieuw button.primary');await tot(async()=>/Klaar\. Je begint opnieuw/.test(await p.innerText('#dialogbody')),'klaar');const k1=await p.innerText('#dialogbody');console.log(k1.replace(/\n+/g,' | '));A.match(k1,/startsaldo .*100\.000,00/);A.match(k1,/oude ronde is afgesloten/);A.match(k1,/demo-meter begint vandaag opnieuw/);A.doesNotMatch(k1,/geschiedenis begint/);await foto('p6-klaar');
  const na=await p.evaluate(()=>({f:tvwFundedProfile,h:localStorage.getItem('tvw-high-balance.5550001'),o:tvwOpnieuw}));A.deepEqual([na.f.program,na.f.stage,na.f.start,na.f.highBalance,na.f.currency,na.o.vanaf,na.o.eerder.length],['ftmo-2','phase1',1e5,null,'USD',0,1]);A.ok([null,String(saldo)].includes(na.h),'hoogste saldo '+na.h);A.deepEqual([na.o.eerder[0].start,na.o.eerder[0].eind,na.o.eerder[0].alles],[105000,saldo,false]);
  const m=await p.evaluate(()=>tvwBridge('meter'));A.deepEqual([m.instelling.start,m.instelling.saldo,m.instelling.fase,m.tactiek],[m.vandaag,1e5,1,'plus']);A.equal(await ronde(),null);A.equal(await leer(),oud);ok('Alleen Funded: fase 1 met startsaldo 100.000, metingen leeg, ronde afgesloten, meter opnieuw en de geschiedenis blijft');
  await p.click('#opnieuw button:has-text("Sluiten")');A.equal(await trades(),t0);
  // 2. Funded en geschiedenis, vanaf Resultaten
  await open('results');await p.check('#opnieuw input[value=alles]');await p.click('#opnieuw button.primary');await tot(async()=>/geschiedenis begint vanaf nu/.test(await p.innerText('#dialogbody')),'klaar');await p.click('#opnieuw button:has-text("Sluiten")');A.equal(await leer(),0);
  const t2=await trades(),r2=await result();console.log(t2.slice(0,200),'|',r2.replace(/\n+/g,' | ').slice(0,500));A.match(t2,/Nog geen gesloten trades sinds je opnieuw begon/);A.match(r2,/Je geschiedenis begint op/);A.doesNotMatch(r2+t2+k1,/undefined|NaN|null/);await foto('p7-resultaten');A.equal(await p.evaluate(()=>tvwLearning.length>=40&&tvwLive.session===null),true);ok('Funded en geschiedenis: Trades, Resultaten en leren beginnen leeg, en er is niets gewist');
  // blijft zo na herladen, en zit in de back-up
  await p.reload();await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await haak();await W(600);A.equal(await leer(),0);A.match(await trades(),/sinds je opnieuw begon/);const st=await p.evaluate(()=>tvwOpnieuw);A.equal(st.eerder.length,2);
  const [dl]=await Promise.all([p.waitForEvent('download'),p.evaluate(()=>tvwBackup())]),bk=JSON.parse(fs.readFileSync(await dl.path(),'utf8'));A.deepEqual(bk.documents.opnieuw,st);ok('na herladen blijft het zo en het zit in de back-up');
  // een nieuwe trade telt wel mee
  await klaar();await start();await tot(ronde,'ronde');const z=await niveau('XAUUSD');stuur({prijs:{XAUUSD:+(z.px+.05*z.atr).toFixed(2)}});await W(1500);await minuut('order',()=>rek().positions.length>0,25);await W(1200);const q=rek().positions[0];stuur({prijs:{[q.market]:+(q.sl-1).toFixed(2)}});await tot(()=>!rek().positions.length,'gesloten',10);await minuut();
  A.doesNotMatch(await trades(),/Nog geen gesloten trades/);await tot(async()=>await leer()>0,'leren',10);A.equal(await leer(),1);ok('een trade van daarna telt gewoon mee');
  // terughalen
  await result();await p.click('button:has-text("Oude geschiedenis terughalen")');await tot(async()=>await leer()>oud,'terug',10);A.doesNotMatch(await result(),/Oude geschiedenis terughalen/);A.equal((await p.evaluate(()=>storeIO.read('opnieuw'))).vanaf,0);ok('Oude geschiedenis terughalen: alles telt weer mee');
  await p.click('[data-nav=overview]');await W(300);await p.click('[data-key=live]');await W(300);await p.click('button:has-text("Stop sessie")');await W(1200);
  await Promise.all([p.waitForNavigation(),p.evaluate(t=>{tvwRestore(new File([t],'b.json')).catch(()=>{})},JSON.stringify(bk))]);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(500);A.deepEqual(await p.evaluate(()=>tvwOpnieuw),st);ok('terugzetten van de back-up herstelt de stand');
 }

 if(DEEL==='weigeren'){
  const kan=()=>p.evaluate(()=>tvwHerstart.open().then(()=>'open',e=>e.message)),doe=o=>p.evaluate(o=>tvwHerstart.begin(o).then(x=>x,e=>e.message),o);
  await klaar();await start();await tot(ronde,'ronde');A.match(await kan(),/Stop eerst de sessie/);await open();A.match(await toast(),/Stop eerst de sessie/);await p.click('[data-nav=overview]');await W(300);await p.click('[data-key=live]');await W(300);await p.click('button:has-text("Stop sessie")');await W(1200);ok('met een lopende sessie kan het niet, met uitleg');
  await p.evaluate(async()=>{const t=await tvwReadTerminal(),q=t.quotes.XAUUSD,nu=Date.now();await tvwBridge('order',{id:crypto.randomUUID().replaceAll('-',''),at:nu,expires:nu+3e5,market:'XAU/USD',side:'LONG',entry:q.ask,sl:q.ask-50,tp:q.ask+500,risk:.5,mode:'market',source:'handmatig',account:t.account,binding:t.binding,reference:q.time,reason:'proef',strategy:tvwFundTrend,trigger:'proef',audit:{mode:'rules',decidedAt:nu,quoteAt:q.time,quoteSource:'MT5',direction:'LONG',market:'XAU/USD',conditions:['a','b','c','d']}})});
  await tot(()=>rek().positions.length===1,'trade',10);await W(1500);const voor=await p.evaluate(()=>JSON.stringify([tvwFundedProfile,tvwOpnieuw,tvwSnelRondes]));A.match(await kan(),/nog open trades of orders/);A.match(await doe({account:'5550001',start:1e5,alles:true}),/nog open trades of orders/);ok('met een open trade kan het niet');
  stuur({prijs:{XAUUSD:+(rek().positions[0].sl-1).toFixed(2)}});await tot(()=>!rek().positions.length,'dicht',10);await W(1500);A.match(await doe({account:'777',start:1e5,alles:true}),/andere rekening open/);for(const s of [0,-5,NaN,2e9,'x'])A.match(await doe({account:'5550001',start:s,alles:true}),/Vul het startsaldo in/);A.equal(await p.evaluate(()=>JSON.stringify([tvwFundedProfile,tvwOpnieuw,tvwSnelRondes])),voor);ok('andere rekening of ongeldig saldo: er verandert niets');
  // de Funded-bewaking staat aan: die gaat uit, met melding
  const aan=await p.evaluate(async()=>{const s=await tvwBridge('funded-guard');const s2=(await tvwRequest('/tvw/portfolio')).balance;return tvwBridge('funded-guard',{enabled:true,accountKey:s.key,program:'ftmo-2',capital:1e5,dayBalance:s2,dailyFloor:s2-5000,totalFloor:9e4,resetAmsterdam:true,followBalance:false,expiresAt:Date.now()+36e5}).then(()=>'aan',e=>e.message)});A.equal(aan,'aan');await open();A.match(await p.innerText('#dialogbody'),/Funded-bewaking gaat uit/);await p.click('#opnieuw button.primary');await tot(async()=>/Klaar/.test(await p.innerText('#dialogbody')),'klaar');A.match(await p.innerText('#dialogbody'),/Funded-bewaking staat uit/);A.equal((await p.evaluate(()=>tvwBridge('funded-guard'))).enabled,false);await p.evaluate(()=>closeModal());ok('de Funded-bewaking gaat uit, met melding');
  // eigen programma blijft een eigen programma, een ander programma gaat naar zijn eerste fase
  const na=async f=>{await p.evaluate(async f=>{tvwFundedProfile={...tvwFundedDefault,currency:'USD',...f};await tvwDoc('funded-profiel',tvwFundedProfile)},f);await doe({account:'5550001',start:5e4,alles:false});return p.evaluate(()=>tvwFundedProfile)};
  const e1=await na({program:'custom',firm:'Eigen',phase:'Proef',daily:4,total:8,target:6,start:9e4});A.deepEqual([e1.program,e1.firm,e1.daily,e1.total,e1.target,e1.start],['custom','Eigen',4,8,6,5e4]);const e2=await na({});A.deepEqual([e2.program,e2.stage],['ftmo-2','phase1']);
  for(const id of await p.evaluate(()=>Object.keys(tvwFundedPrograms).filter(k=>tvwFundedPrograms[k].stages))){const [l,f]=await p.evaluate(id=>[tvwFundedPrograms[id].stages.at(-1)[0],tvwFundedPrograms[id].stages[0][0]],id),z=await na({program:id,stage:l,start:9e4});A.deepEqual([z.program,z.stage,z.start],[id,f,5e4])}ok('elk programma begint weer bij zijn eerste fase, eigen regels blijven staan');
  stuur({uit:true});await p.waitForFunction(()=>tvwTerminal&&!tvwTerminal.connected,null,{timeout:40000}).catch(()=>{});await W(12000);A.match(await kan(),/Log eerst in MetaTrader in/);ok('zonder verbonden MetaTrader kan het niet');
 }
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
