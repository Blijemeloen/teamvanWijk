// Ketentest V27.48: de rustige trend in het echte kantoor. DEEL=gelijk|handel|slot|meter. Gebruik vanuit de map onderzoek:
// TACTIEK=rustig DEEL=handel TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/rustig-e2e.cjs [map voor schermfoto's]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict');
const URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms)),DEEL=process.env.DEEL||'gelijk',FOTO=process.argv[2];
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW'),EA=path.join(__dirname,'mock/mock-ea-fund.log');
const nu=()=>+process.env.TVW_FAKE_NOW+Date.now()-+process.env.START_REAL,logEA=soort=>fs.readFileSync(EA,'utf8').split('\n').filter(r=>r.includes(' '+soort+' '));
const stuur=o=>fs.writeFileSync(MAP+'/stuur.json',JSON.stringify(o));
let n=0;const ok=t=>{n++;console.log('OK',t)};
const tot=async(f,wat,s=30)=>{for(let i=0;i<s*4;i++){const x=await f();if(x)return x;await W(250)}throw Error('niet gelukt binnen '+s+' s: '+wat)};
(async()=>{
 const b=await chromium.launch(),ctx=await b.newContext({viewport:{width:1440,height:1000}}),errs=[];await ctx.clock.install({time:nu()-1000});
 const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto(URL);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(400);
 const foto=async naam=>{if(FOTO)await p.screenshot({path:FOTO+'/'+naam+'.png',fullPage:true})},logt=()=>p.evaluate(()=>(tvwLive.session?.log||[]).map(x=>x.line));
 const fonds=()=>p.evaluate(async()=>{tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:100000};await tvwDoc('funded-profiel',tvwFundedProfile)});
 const klaar=async()=>{await p.click('[data-key=live]');await W(300);if(!await p.isVisible('[data-tactiek="rustig"]'))await p.click('details.andere > summary');await p.click('[data-tactiek="rustig"]');await W(300)};

 if(DEEL==='gelijk'){
  // Elk uur van de hele testperiode: geeft het kantoor hetzelfde instapniveau, dezelfde stop en dezelfde opschuifstop als de testmotor? Ook voor de trends van 1.0 t/m 1.3.
  const O=path.join(__dirname,'../o2')+'/',{MK}=require(O+'mkt.cjs'),{prep,phase}=require(O+'engP.cjs'),{ruim}=require(O+'p110.cjs'),{donH}=require(O+'stratH.cjs'),{wrap}=require(O+'cand2.cjs');
  const log={T:[],B:[],T3:[],B3:[]},luister=S=>({...S,orders(B,i,c,a){const r=S.orders.call(this,B,i,c,a)||[];if(i>200)log[S.tag].push([i,a.pos.map(x=>x.ent),r[0]?.px??null,r[0]?.sl??null,c.xl[i]]);return r}});
  const XH=MK.XAU.H(),BH=MK.BTC5.H(),speel=(g,k,r)=>phase(prep([{name:'XAU',H:XH,M:MK.XAU.M(),cfg:MK.XAU,S:wrap(luister(g),.7),w:1},{name:'BTC5',H:BH,M:MK.BTC5.M(),cfg:MK.BTC5,S:luister(k),w:.5}]),0,Infinity,1e9,{r,cost:'high',noLimit:true,eqCap:4.5});
  speel(ruim({N:48,X:24,U:4,step:1,smin:2,tag:'T'}),ruim({N:144,X:36,U:3,step:1,smin:2,tag:'B'}),1.28);
  speel(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T3'}),donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false,tag:'B3'}),1);
  const naamVan={T:'tvwRustGoud',B:'tvwRustBtc',T3:'tvwFundTrend',B3:'tvwFundBtc'},wVan={T:.896,B:.64,T3:.7,B3:.5};
  for(const [tag,H,markt] of [['T',XH,'XAU/USD'],['B',BH,'BTC/USD'],['T3',XH,'XAU/USD'],['B3',BH,'BTC/USD']]){
   const r=await p.evaluate(({H,L,tag,markt})=>{
    const B=H.map(([t,o,h,l,c])=>({t,o,h,l,c})),naam={T:tvwRustGoud,B:tvwRustBtc,T3:tvwFundTrend,B3:tvwFundBtc}[tag],rust=tag.length===1,key=tvwKey(markt),pf=tvwPortfolio,le=tvwLearning,lang=tvwBtcLong,uit={uren:0,mis:0,vol:0,laag:0,stops:0,stopMis:0,gewicht:0,kort:0,eerst:[]};
    tvwLearning=[];tvwFundRust=rust;tvwFundFilter=true;tvwFundMode='challenge';tvwFundPhaseRisk=!rust;tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:1e5};tvwShadowInfo={ok:true,rust};tvwShadowFactor=1;
    for(const [i,ents,px,sl,xl] of L){
     const kort=B.slice(i-123,i+1),at=B[i].t+36e5+3e4;tvwPortfolio={positions:ents.map((e,k)=>({id:String(k),market:key,strategy:naam,side:'LONG',entry:e}))};
     const bars={H1:tag==='B'?tvwLongerH1(kort,B.slice(Math.max(0,i-2999),i+1)):kort},doe=prijs=>tvwFundTrendSetup(bars,markt,at,prijs,naam);
     uit.uren++;
     if(px===null){if(doe(1e9).state==='NU')uit.mis++;else uit.vol++;continue}
     const x=doe(px*(1+1e-12)),y=doe(px*(1-1e-7));
     if(x.state!=='NU'||Math.abs(x.fund.level-px)>px*1e-9||Math.abs(x.stop-sl)>px*1e-9||x.baseRisk!==1){uit.mis++;if(uit.eerst.length<3)uit.eerst.push([i,px,sl,x.state,x.reason,x.fund?.level,x.stop])}
     if(y.state!=='KLAARZETTEN')uit.laag++;
     uit.gewicht=x.weight;
     if(tag==='B'&&tvwFundTrendSetup({H1:kort},markt,at,px,naam).state==='GEEN DATA')uit.kort++;
     if(ents.length){const plan=tvwFundPlanFor({id:'1',strategy:naam,market:key,side:'LONG',entry:ents[0],price:1e9,sl:0,opened:B[i-3].t},{H1:kort},at);uit.stops++;if(plan?.action!=='stop'||Math.abs(plan.sl-xl)>xl*1e-9)uit.stopMis++}
    }
    tvwPortfolio=pf;tvwLearning=le;tvwBtcLong=lang;return uit;
   },{H:H.map(b=>[b.t,b.o,b.h,b.l,b.c]),L:log[tag],tag,markt});
   console.log(markt,JSON.stringify(r));
   A.equal(r.mis,0);A.equal(r.laag,0);A.equal(r.stopMis,0);A.ok(r.uren>5000&&r.stops>1000);A.equal(r.gewicht,wVan[tag]);if(tag==='B')A.equal(r.kort,r.uren-r.vol);
   ok(naamVan[tag]+': '+r.uren+' uren gelijk aan de testmotor (instapniveau, stop en aantal eenheden), '+r.stops+' keer de opschuifstop gelijk');
  }
  // de lange historie telt alleen als hij doorloopt tot in de verse candles, en de onderdelen doen niets als de tactiek niet gekozen is
  const s=await p.evaluate(()=>{const u=36e5,C=(a,z)=>Array.from({length:z-a},(_,i)=>({t:(a+i)*u,o:1,h:1+(a+i)/1e4,l:.9,c:1})),vers=C(876,1000);
   const L=(a,z)=>tvwLongerH1(vers,C(a,z)).length;const uit={goed:L(0,1000),raakt:L(0,877),gat:L(0,875),leeg:tvwLongerH1(vers,null).length,niets:tvwLongerH1(undefined,C(0,9)).length};
   tvwFundRust=false;uit.uit=tvwFundTrendSetup({H1:vers},'XAU/USD',1000*u+1,9,tvwRustGoud).state;tvwShadowInfo={ok:true,rust:true};tvwShadowFactor=1;uit.vreemd=tvwShadowNow();tvwFundRust=true;uit.eigen=tvwShadowNow();tvwShadowInfo={ok:true};uit.andersom=tvwShadowNow();tvwFundRust=false;uit.gewoon=tvwShadowNow();return uit});
  A.deepEqual(s,{goed:184,raakt:184,gat:124,leeg:124,niets:0,uit:'NIET',vreemd:.5,eigen:1,andersom:.5,gewoon:1});ok('gat in de BTC-historie: geen instap; filter van de ene tactiek telt niet voor de andere');
 }

 if(DEEL==='handel'){
  await fonds();const m=JSON.parse(fs.readFileSync(path.join(__dirname,'mock/mock-ea-fund.json'),'utf8'));await klaar();
  const c=await p.evaluate(()=>({...tvwLive.config,delen:tvwLiveTactics(tvwLive.config),rust:tvwFundRust,filter:tvwFundFilter,mode:tvwFundMode,fase:tvwFundPhaseRisk}));
  A.deepEqual([c.strategies.length,c.delen.length,c.rust,c.filter,c.mode,c.fase,c.interval,c.doorlopend],[1,2,true,true,'challenge',false,60,true]);await foto('1-live');ok('knop zet alles goed voor de rustige trend');
  await p.click('button:has-text("Start sessie")');await tot(()=>logEA('ORDER').length>=2,'twee orders');await tot(()=>logEA('MODIFY').length>=2,'twee stops');await W(1500);
  const f=await p.evaluate(()=>({ok:tvwShadowInfo.ok,rust:tvwShadowInfo.rust,factor:tvwShadowNow(),sent:tvwLearning.map(x=>({m:x.market,s:x.strategy,risk:x.risk,entry:x.entry,stop:x.stop})),gt:tvwResults['XAU/USD']}));
  console.log((await logt()).join('\n'));console.log(JSON.stringify(f.sent),'filter',f.ok,f.factor,JSON.stringify(m));
  A.equal(f.rust,true);const o=logEA('ORDER').map(r=>r.split(' ORDER ')[1].split(';'));A.deepEqual(o.map(x=>x[4]).sort(),['BTCUSD','XAUUSD']);
  for(const x of o){// dichtstbijzijnde lot plus de kleine marge voor de EA (tvwLotRisk)
   const goud=x[4]==='XAUUSD',wens=(goud?.896:.64)*f.factor,een=.01*(goud?100:1)*(+x[7]-+x[8])/1e5*100,k=Math.floor(wens/een+.5),vraag=Math.min(.9,Math.ceil((k+Math.min(.5,.05*k))*een*1000)/1000);A.equal(x[5],'LONG');A.ok(Math.abs(+x[10]-vraag)<.0021,x[4]+' risico '+x[10]+' tegen '+vraag);A.ok(+x[8]<=(goud?m.low24:m.b36)+.01,'stop op of onder het laagste punt')}
  ok('order voor goud en BTC met het juiste risico en de ruime stop');
  const mod=Object.fromEntries(logEA('MODIFY').map(r=>r.split(' MODIFY ')[1].split(';')).map(x=>[x[4],+x[8]]));A.ok(Math.abs(mod['91001']-m.low24)<.02&&Math.abs(mod['91002']-m.b36)<.02,JSON.stringify(mod));ok('stop schuift bij goud naar het laagste punt van 24 uur en bij BTC van 36 uur');
  A.ok((await logt()).some(x=>/Filter rustige trend/.test(x))&&!(await logt()).some(x=>/Filter 1\.2/.test(x)));await foto('2-loopt');
  await p.reload();await W(3000);await tot(async()=>(await logt()).some(x=>/De sessie loopt weer/.test(x)),'loopt weer');A.equal(logEA('ORDER').length,2);ok('na herladen loopt de sessie door, zonder dubbele order');
 }

 if(DEEL==='slot'){
  await fonds();const melding=(strategies,live=true)=>p.evaluate(async([s,l])=>{Object.assign(tvwLive.config,structuredClone(tvwGoedRust),{strategies:s.map(x=>({pak:tvwRustPack,goud:tvwRustGoud,dertien:tvwChalPack13})[x])});const t=await tvwReadTerminal();return tvwStartLive(false,l,t.binding).then(()=>'gestart',e=>e.message)},[strategies,live]);
  A.match(await melding(['pak','dertien']),/Vink alleen de rustige trend aan/);ok('samen met een andere tactiek start hij niet');
  stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);
  A.match(await melding(['pak']),/alleen op een demorekening/);A.match(await melding(['goud']),/alleen op een demorekening/);
  const brug=await p.evaluate(async()=>{const t=await tvwReadTerminal(),cfg=strategies=>({...tvwGoedRust,strategies,id:crypto.randomUUID().replaceAll('-',''),account:t.account,binding:t.binding,end:Date.now()+36e5}),uit={demo:t.demo};
   uit.sessie=await tvwBridge('session-start',cfg([tvwRustPack])).then(()=>'gestart',e=>e.message);
   const q=t.quotes.XAUUSD,nu=Date.now(),order=strategy=>({id:crypto.randomUUID().replaceAll('-',''),at:nu,expires:nu+3e5,market:'XAU/USD',side:'LONG',entry:q.ask,sl:q.ask-50,tp:q.ask+500,risk:.5,mode:'market',source:'handmatig',account:t.account,binding:t.binding,reference:q.time,reason:'proef',strategy,trigger:'proef',
    audit:{mode:'rules',decidedAt:nu,quoteAt:q.time,quoteSource:'MT5',direction:'LONG',market:'XAU/USD',conditions:['a','b','c','d']}});
   uit.order=await tvwBridge('order',order(tvwRustGoud)).then(()=>'geplaatst',e=>e.message);return uit});
  console.log(JSON.stringify(brug));A.equal(brug.demo,false);A.match(brug.sessie,/alleen op een demorekening/);A.match(brug.order,/alleen op een demorekening/);A.equal(logEA('ORDER').length,0);ok('echt geld: de pagina en de brug weigeren de sessie en elke order');
  const dertien=await melding(['dertien'],false);A.match(dertien,/bevestiging voor een live-account/);ok('1.3 op echt geld werkt nog als eerst: vraagt een bevestiging');
  stuur({});await W(2500);A.equal(await melding(['pak'],false),'gestart');ok('terug op demo start hij wel');
 }

 if(DEEL==='meter'){
  const post=body=>p.evaluate(b=>tvwBridge('meter-instellen',b).catch(e=>({fout:e.message})),body),meter=()=>p.evaluate(()=>tvwBridge('meter'));
  const basis={account:'5550001',start:'2026-10-19',saldo:101000,fase:1};A.match((await post({...basis,tactiek:'1.2'})).fout,/Kies de tactiek/);
  await post(basis);let m=await meter();A.deepEqual([m.tactiek,m.laatste,m.lijn.length,m.buiten],['1.3',90,30,false]);ok('meter zonder keuze is 1.3, zoals eerst');
  const oud=fs.readdirSync(MAP+'/kantoor-hulp').find(x=>x.startsWith('meter-')),d=JSON.parse(fs.readFileSync(MAP+'/kantoor-hulp/'+oud,'utf8'));delete d.instelling.tactiek;fs.writeFileSync(MAP+'/kantoor-hulp/'+oud,JSON.stringify(d));A.equal((await meter()).tactiek,'1.3');ok('instelling van een oudere versie blijft 1.3');
  await post({...basis,tactiek:'rustig'});m=await meter();A.deepEqual([m.tactiek,m.laatste,m.lijn.length,m.doel],['rustig',180,45,110]);
  await post({...basis,tactiek:'rustig',fase:2});m=await meter();A.deepEqual([m.doel,m.lijn[9][2]],[105,97]);await post({...basis,tactiek:'rustig'});
  await fonds();await klaar();await p.evaluate(()=>document.querySelector('[data-nav=hulp]').click());await tot(async()=>/rustige trend/.test(await p.innerText('[data-deel=meter]')),'meter');
  const t=await p.innerText('[data-deel=meter]');console.log(t.replace(/\n+/g,' | ').slice(0,900));A.match(t,/Demo-meter voor de rustige trend/);A.match(t,/dag 180/);A.doesNotMatch(t,/niet aangevinkt|undefined|NaN|null/);await foto('3-meter');ok('meter vergelijkt met de rustige trend tot dag 180');
  const rij=async()=>{await p.click('[data-deel=controle] button');await p.waitForFunction(()=>!document.querySelector('[data-deel=controle] button').disabled&&document.querySelector('[data-deel=controle] table'),null,{timeout:40000});return p.$$eval('[data-deel=controle] tr',r=>r.map(x=>x.innerText.replace(/\s+/g,' ')))};
  let c=await rij();console.log(c.join('\n'));await foto('4-controle');
  A.ok(c.some(x=>/Goed Tactiek De rustige trend is aangevinkt/.test(x))&&c.some(x=>/Goed Markten voor de rustige trend/.test(x))&&c.some(x=>/Goed Instellingen van de sessie/.test(x))&&c.some(x=>/Goed Filter van de rustige trend/.test(x))&&c.some(x=>/Goed Kleinste lot .*bij een gewone stop/.test(x)));A.ok(!c.some(x=>/undefined|NaN|null|Azië/.test(x)));ok('Controle kent de rustige trend');
  stuur({equity:10000});await W(2500);c=await rij();A.ok(c.some(x=>/Let op Kleinste lot .*demo met een hoger saldo/.test(x)),c.find(x=>/Kleinste/.test(x)));ok('Controle waarschuwt dat 10.000 te klein is');
  stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);c=await rij();A.ok(c.some(x=>/Fout Tactiek De rustige trend is aangevinkt, maar dit is een rekening met echt geld/.test(x)));ok('Controle ziet een rekening met echt geld');
 }
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
