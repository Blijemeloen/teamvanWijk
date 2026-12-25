// Ketentest V27.49: de snelle versie in het echte kantoor. DEEL=regels|gelijk|handel|fase2|verlies|slot|meter. Gebruik vanuit de map onderzoek:
// TACTIEK=snel KLOK=1793779230000 DEEL=handel TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/snel-e2e.cjs [map voor schermfoto's]
// De nagebootste MT5 heeft bij TACTIEK=snel een eigen rekening: orders worden posities, stops gaan af en het saldo telt mee.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),A=require('assert/strict');
const URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms)),DEEL=process.env.DEEL||'regels',FOTO=process.argv[2],U=36e5,D=864e5;
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW'),EA=path.join(__dirname,'mock/mock-ea-fund.log'),PROG=process.env.TVW_PROG||path.join(__dirname,'../../kantoor/Programma');
let n=0,sprong=0;const ok=t=>{n++;console.log('OK',t)};
const nu=()=>+process.env.TVW_FAKE_NOW+Date.now()-+process.env.START_REAL+sprong,logEA=soort=>fs.readFileSync(EA,'utf8').split('\n').filter(r=>r.includes(' '+soort+' ')).map(r=>r.split(' '+soort+' ')[1]);
const leg=(f,x)=>{fs.writeFileSync(f+'.t',x);fs.renameSync(f+'.t',f)},stuur=o=>leg(MAP+'/stuur.json',JSON.stringify(o)),rek=()=>JSON.parse(fs.readFileSync(MAP+'/rekening.json','utf8'));
const tot=async(f,wat,s=30)=>{for(let i=0;i<s*4;i++){const x=await f();if(x)return x;await W(250)}throw Error('niet gelukt binnen '+s+' s: '+wat)};
const dagNL=t=>new Date(t).toLocaleDateString('sv-SE',{timeZone:'Europe/Amsterdam'}),som=(q,f)=>q.reduce((s,x)=>s+f(x),0);

function regels(){
 const S=require(PROG+'/snel.js'),t0=Date.UTC(2026,10,10,9),m=o=>({nu:t0,saldo:1e5,vermogen:1e5,dag:0,open:0,posities:[],gesloten:[],...o});
 const pos=(id,o)=>({id,market:'XAUUSD',side:'LONG',opened:t0,sl:4000,slMoney:-875,swap:0,...o}),dicht=(id,o)=>({id,market:'XAUUSD',side:'LONG',opened:t0,closed:t0+U,pnl:-900,...o});
 const nieuw=(o={})=>S.begin({account:'5550001',nu:t0,saldo:1e5,...o}),stap=(r,o)=>S.stap(r,m(o)).ronde,G='XAUUSD:LONG',maat=(r,nu,wil=.875)=>S.maat(r,G,nu,1e5,wil);
 let r=nieuw();A.deepEqual(maat(r,t0),{ruimte:2,risico:.875});
 r=stap(r,{open:1,posities:[pos('1')]});A.deepEqual(maat(r,t0),{ruimte:1.125,risico:.875});
 const twee=stap(r,{open:2,posities:[pos('1'),pos('2')]});A.deepEqual(maat(twee,t0),{ruimte:.25,risico:.25});A.equal(S.maat(twee,'XAUUSD:SHORT',t0,1e5,.9).risico,.9);A.equal(S.maat(twee,'BTCUSD:LONG',t0,1e5,.625).risico,.625);
 A.equal(maat(stap(r,{open:2,posities:[pos('1'),pos('2',{swap:-40})]}),t0).risico,0);A.equal(maat(stap(r,{open:2,posities:[pos('1',{slMoney:300}),pos('2')]}),t0).ruimte,1.425);
 ok('ruimte per idee: 2% van de start min wat alles in die richting op zijn stop verliest, rente telt mee, minder dan een kwart is geen trade');
 for(const p of [pos('1',{sl:0,slMoney:null}),pos('1',{slMoney:null})])A.equal(maat(stap(nieuw(),{open:1,posities:[p]}),t0).risico,0);ok('een trade zonder stop laat geen ruimte over');
 let w=stap(r,{nu:t0+U});A.equal(maat(w,t0+U).ruimte,1.125);w=stap(w,{nu:t0+U+6e4,gesloten:[dicht('1')]});A.ok(Math.abs(maat(w,t0+U+6e4).ruimte-1.1)<1e-9);
 w=stap(w,{nu:t0+1.9*U,open:1,posities:[pos('3',{opened:t0+1.9*U})],gesloten:[dicht('1')]});A.ok(Math.abs(maat(w,t0+1.9*U).ruimte-.225)<1e-9);A.equal(maat(stap(stap(r,{nu:t0+U}),{nu:t0+2*U,gesloten:[dicht('1')]}),t0+2*U).ruimte,2);
 ok('een net gesloten trade telt voor zijn stop tot MT5 de uitslag heeft; na een uur zonder trade begint het idee opnieuw');
 A.equal(maat(stap(nieuw(),{nu:t0+U/2,gesloten:[dicht('9',{opened:t0-2*U,closed:t0+U/4})]}),t0+U/2).ruimte,2);ok('trades van voor de start tellen niet mee');
 const doel=stap(r,{vermogen:110000,open:1,posities:[pos('1')]});A.deepEqual([doel.status,doel.sluit],['sluit','doel']);A.equal(S.stap(r,m({vermogen:110000,open:1,posities:[pos('1')]})).dicht,true);A.equal(stap(r,{vermogen:109999,open:1,posities:[pos('1')]}).status,'loopt');
 A.equal(stap(doel,{saldo:109990,vermogen:109990}).status,'loopt');w=stap(doel,{saldo:110010,vermogen:110010});A.deepEqual([w.status,w.straks,dagNL(w.tot)],['wacht',{poging:1,fase:2},'2026-11-17']);A.equal(w.tot,Date.UTC(2026,10,16,23));
 const vier={...doel,dagen:['a','b','c']};A.equal(stap(vier,{saldo:110010,vermogen:110010,gesloten:[dicht('1')]}).tot,Date.UTC(2026,10,12,23));
 ok('doel: eerst alles dicht, bij een saldo net eronder loopt de fase door, daarna 2 hele dagen en 1,4 dag per ontbrekende handelsdag');
 A.equal(stap(w,{nu:w.tot-1,saldo:110010}).status,'wacht');let f=stap(w,{nu:w.tot+6e4,saldo:110010,vermogen:110010});A.deepEqual([f.status,f.fase,f.start,f.dagen.length,Object.keys(f.idee).length],['loopt',2,110010,0,0]);
 f=stap(f,{nu:w.tot+U,saldo:110010,vermogen:115510.5,open:1,posities:[pos('5',{opened:w.tot+U})]});A.equal(f.sluit,'doel');f=stap(f,{nu:w.tot+2*U,saldo:115511,vermogen:115511});A.equal(f.status,'gehaald');A.equal(S.stap(f,m({nu:w.tot+3*U,vermogen:5e4,open:0})).regels.length,0);ok('fase 2 begint met het saldo van dat moment; na 5% is de ronde klaar en verandert er niets meer');
 for(const [o,uit] of [[{vermogen:90000.01,dag:-4999},'loopt'],[{vermogen:90000,dag:-10},'sluit'],[{vermogen:95000,dag:-5000},'sluit'],[{vermogen:95001,dag:-4999},'loopt']])A.equal(stap(r,{...o,open:1,posities:[pos('1')]}).status,uit);
 const start=nieuw({dag:-3000});A.equal(stap(start,{dag:-7999,open:1,posities:[pos('1')],vermogen:95001}).status,'loopt');A.equal(stap(start,{dag:-8000,open:1,posities:[pos('1')],vermogen:95000}).status,'sluit');A.equal(stap(start,{nu:t0+D,dag:-5000,open:1,posities:[pos('1')],vermogen:95000}).status,'sluit');
 ok('verloren bij 10% onder de start of 5% op een dag; wat er bij de start al op de dag stond telt alleen die dag niet mee');
 A.equal(stap(doel,{vermogen:89000,open:1,posities:[pos('1')]}).sluit,'kwijt');
 let k=stap(r,{saldo:89000,vermogen:89000,dag:-6000});A.deepEqual([k.status,k.straks,k.tot],['wacht',{poging:2,fase:1},Date.UTC(2026,10,10,23)]);
 A.equal(stap(k,{nu:k.tot+U,saldo:89000,vermogen:89000,dag:-6000}).status,'wacht');A.deepEqual(stap(k,{nu:k.tot+2*U,saldo:89000,vermogen:89000,dag:-6000}).basis,{dag:'2026-11-11',geld:-6000});A.equal(stap(k,{nu:k.tot+U,saldo:89000,open:1}).status,'wacht');
 k=stap(k,{nu:k.tot+1e4,saldo:89000,vermogen:89000,dag:0});A.deepEqual([k.status,k.poging,k.fase,k.start],['loopt',2,1,89000]);k=stap(k,{nu:t0+2*D,saldo:80000,vermogen:80000,dag:-9000});A.equal(k.status,'kwijt');
 A.equal(stap(r,{nu:t0+89.7*D,saldo:89000,vermogen:89000,dag:-6000}).status,'tijd');A.equal(stap(r,{nu:t0+88*D,saldo:89000,vermogen:89000,dag:-6000}).status,'wacht');ok('verloren: volgende dag challenge 2, na twee is het klaar, en na 90 dagen komt er geen nieuwe');
 for(const x of [null,{},{...r,poging:3},{...r,status:'x'},{...r,start:0},{...w,tot:null}])A.equal(!!S.geldig(x),false);A.equal(S.geldig(JSON.parse(JSON.stringify(w))),true);A.throws(()=>S.stap(r,m({dag:NaN})));A.throws(()=>S.begin({account:'x',nu:t0,saldo:1}));ok('een beschadigde stand of ontbrekend saldo wordt geweigerd');
 for(const [t,k,uit] of [['2026-10-24T12:00Z',1,'2026-10-24T22:00Z'],['2026-10-25T12:00Z',1,'2026-10-25T23:00Z'],['2026-03-28T12:00Z',1,'2026-03-28T23:00Z'],['2026-03-29T12:00Z',1,'2026-03-29T22:00Z'],['2026-07-01T21:59Z',1,'2026-07-01T22:00Z'],['2026-07-01T22:00Z',1,'2026-07-02T22:00Z']])A.equal(S.nederland.middernacht(Date.parse(t),k),Date.parse(uit));ok('middernacht in Nederland klopt ook rond zomer- en wintertijd');
}

(async()=>{
 if(DEEL==='regels'){regels();console.log(n+' controles goed');return}
 const b=await chromium.launch(),ctx=await b.newContext({viewport:{width:1440,height:1000},acceptDownloads:true}),errs=[];await ctx.clock.install({time:nu()-1000});
 const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));p.on('dialog',d=>d.accept());await p.goto(URL);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(400);
 const foto=async naam=>{if(FOTO)await p.screenshot({path:FOTO+'/'+naam+'.png',fullPage:true})},logt=()=>p.evaluate(()=>(tvwLive.session?.log||[]).map(x=>x.line)),staat=async re=>(await logt()).some(x=>re.test(x));
 const ronde=()=>p.evaluate(()=>tvwSnelRondes['5550001']?.ronde||null),tegel=()=>p.evaluate(()=>[...document.querySelectorAll('section.tvw-tile')].map(x=>x.innerText).find(x=>/Snelle versie ·/.test(x))||'');
 const klaar=async()=>{await p.click('[data-key=live]');await W(300);if(!await p.isVisible('[data-tactiek="snel"]'))await p.click('details.andere > summary');await p.click('[data-tactiek="snel"]');await W(300)};
 // Eerst MT5 en de brug op de nieuwe tijd, dan de pagina. Langer dan 3 dagen stil stopt de sessie, dus grote sprongen gaan in stukken.
 // Nooit springen midden in een ronde: dan lijkt MT5 heel even weg, en de ronde erna komt pas een minuut later.
 const haak=()=>p.evaluate(()=>{if(tvwRunLive.haak)return;const echt=tvwRunLive;window.tvwBezig=0;tvwRunLive=async s=>{window.tvwBezig++;try{return await echt(s)}finally{window.tvwBezig--}};tvwRunLive.haak=true}),rust=async()=>{await haak();await tot(()=>p.evaluate(()=>!window.tvwBezig),'ronde klaar')};await haak();
 const vooruit=async ms=>{while(ms>0){await rust();const s=Math.min(ms,2*D);ms-=s;sprong+=s;leg(path.join(__dirname,'../run34/sprong'),String(sprong));await tot(()=>rek().at>nu()-4000,'MT5 op de nieuwe tijd');await W(400);await p.clock.fastForward(s);await W(900);await rust()}};
 // Het eerstvolgende niveau van een trend: het hoogste punt, of de laatste instap plus 1 ATR.
 const niveau=m=>p.evaluate(m=>{const naam=m==='XAUUSD'?tvwSnelGoud:tvwSnelBtc,pl=tvwFundPlan[naam],h=tvwTerminal.quotes[m].bars.H1.filter(b=>b.t+36e5<=Date.now()),atr=tvwH1Atr(h),eigen=(tvwPortfolio?.positions||[]).filter(x=>x.market===m&&x.strategy===naam);return {px:eigen.length?Math.max(...eigen.map(x=>x.entry))+atr:Math.max(...h.slice(-pl.n).map(b=>b.h)),atr}},m);
 const rondes=()=>p.evaluate(()=>tvwLive.session?.rounds||0),minuut=async(wat,f,s=20)=>{const x=await rondes();await vooruit(6e4);await tot(async()=>await rondes()>x,'nieuwe ronde');return f?tot(f,wat,s):0};
 // Wat er bij dit idee nog bij mag, uit de nagebootste rekening. Daaruit het risico dat het kantoor hoort te vragen: dichtstbijzijnde lot, hoogstens 0,90% en hoogstens die ruimte, plus de kleine marge voor de EA.
 const vrijNu=(r,m,side,start)=>(start*.02+som([...r.positions,...r.dicht.filter(q=>q.closed*1000+U>r.at)].filter(q=>q.market===m&&q.side===side),q=>q.pnl??(q.sl-q.entry)*(q.side==='LONG'?1:-1)*q.volume*(m==='XAUUSD'?100:1)))/r.eq*100;
 const verwacht=(o,r,start,wens)=>{const x=o.split(';'),een=.01*(x[4]==='XAUUSD'?100:1)*Math.abs(+x[7]-+x[8])/r.eq*100,vrij=vrijNu(r,x[4],x[5],start),wil=Math.min(wens,vrij),k=Math.min(Math.floor(wil/een+.5),Math.floor(Math.min(.9,vrij)/een+1e-9));
  return {vrij,k,vraag:Math.min(.9,vrij,Math.ceil((k+Math.min(.5,.05*k))*een*1000)/1000),kreeg:+x[10],lots:+o.match(/lots=([\d.]+)/)[1]}};

 if(DEEL==='gelijk'){
  // Elk uur van de hele testperiode: zelfde instapniveau, stop, eenheden en opschuifstop als de testmotor, en de Azië-trade gelijk aan die van 1.3.
  const O=path.join(__dirname,'../o2')+'/',{MK}=require(O+'mkt.cjs'),{prep,phase}=require(O+'engP.cjs'),{donH}=require(O+'stratH.cjs'),{wrap}=require(O+'cand2.cjs');
  const log={T:[],B:[]},luister=S=>({...S,orders(B,i,c,a){const r=S.orders.call(this,B,i,c,a)||[];if(i>200)log[S.tag].push([i,a.pos.map(x=>x.ent),r[0]?.px??null,r[0]?.sl??null,c.xl[i]]);return r}});
  const XH=MK.XAU.H(),BH=MK.BTC5.H();
  phase(prep([{name:'XAU',H:XH,M:MK.XAU.M(),cfg:MK.XAU,S:wrap(luister(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'})),.7),w:1},{name:'BTC5',H:BH,M:MK.BTC5.M(),cfg:MK.BTC5,S:luister(donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false,tag:'B'})),w:.5}]),0,Infinity,1e9,{r:1.25,cost:'high',noLimit:true,eqCap:4.5});
  for(const [tag,H,markt] of [['T',XH,'XAU/USD'],['B',BH,'BTC/USD']]){
   const r=await p.evaluate(({H,L,tag,markt})=>{
    const B=H.map(([t,o,h,l,c])=>({t,o,h,l,c})),naam=tag==='T'?tvwSnelGoud:tvwSnelBtc,key=tvwKey(markt),bewaar=[tvwPortfolio,tvwLearning,tvwLive.session],uit={uren:0,mis:0,vol:0,laag:0,stops:0,stopMis:0,gewicht:0,rem:0,eerst:[]};
    tvwLearning=[];tvwFundRust=false;tvwFundSnel=true;tvwFundMode='challenge';tvwFundPhaseRisk=true;tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase2',start:1e5};tvwLive.session={active:true,config:{auto:false},orders:[]};
    for(const [i,ents,px,sl,xl] of L){
     const kort=B.slice(i-123,i+1),at=B[i].t+36e5+3e4;tvwPortfolio={positions:ents.map((e,k)=>({id:String(k),market:key,strategy:naam,side:'LONG',entry:e}))};
     const doe=prijs=>tvwFundTrendSetup({H1:kort},markt,at,prijs,naam);uit.uren++;
     if(px===null){if(doe(1e9).state==='NU')uit.mis++;else uit.vol++;continue}
     const x=doe(px*(1+1e-12)),y=doe(px*(1-1e-7));
     if(x.state!=='NU'||Math.abs(x.fund.level-px)>px*1e-9||Math.abs(x.stop-sl)>px*1e-9||x.baseRisk!==1){uit.mis++;if(uit.eerst.length<3)uit.eerst.push([i,px,sl,x.state,x.reason,x.fund?.level,x.stop])}
     if(y.state!=='KLAARZETTEN')uit.laag++;if(x.brake||x.brakeSteps)uit.rem++;uit.gewicht=x.weight;
     if(ents.length){const plan=tvwFundPlanFor({id:'1',strategy:naam,market:key,side:'LONG',entry:ents[0],price:1e9,sl:0,opened:B[i-3].t},{H1:kort},at);uit.stops++;if(plan?.action!=='stop'||Math.abs(plan.sl-xl)>xl*1e-9)uit.stopMis++}
    }
    tvwFundSnel=false;uit.uit=tvwFundTrendSetup({H1:B.slice(0,200)},markt,B[199].t+36e5+1,1e9,naam).state;[tvwPortfolio,tvwLearning,tvwLive.session]=bewaar;return uit;
   },{H:H.map(b=>[b.t,b.o,b.h,b.l,b.c]),L:log[tag],tag,markt});
   console.log(markt,JSON.stringify(r));A.deepEqual([r.mis,r.laag,r.stopMis,r.rem,r.uit],[0,0,0,0,'NIET']);A.ok(r.uren>5000&&r.stops>1000);A.equal(r.gewicht,tag==='T'?.875:.625);
   ok(markt+': '+r.uren+' uren gelijk aan de testmotor (instapniveau, stop en eenheden), '+r.stops+' keer de opschuifstop gelijk, zonder rem, ook in fase 2');
  }
  const z=await p.evaluate(async()=>{const l=await tvwLoadGoldLong(true),H=36e5,D=864e5,prijs=new Map(l.M15.map(b=>[b.t,b.o])),uur=new Map(l.H1.map((b,i)=>[b.t,i])),bewaar=[tvwPortfolio,tvwLearning,tvwLive.session],uit={dagen:0,trades:0,koop:0,mis:0,rem:0,g:[]};
   tvwPortfolio={positions:[]};tvwLearning=[];tvwFundMode='challenge';tvwFundSnel=true;tvwLive.session={active:true,config:{auto:false},orders:[]};
   for(const r of l.rows){const at=r.d*D+2*H+3e4,i=uur.get(r.d*D+H),px=prijs.get(r.d*D+2*H);if(!(i>1500)||!px)continue;const lang={...l,H1:l.H1.slice(0,i+1)},a=tvwFundAsiaSetup('XAU/USD',at,px,lang),s=tvwFundAsiaSetup('XAU/USD',at,px,lang,tvwSnelAzie);uit.dagen++;
    if(a.state!==s.state||a.sign!==s.sign||a.stop!==s.stop||a.target!==s.target||a.signalAt!==s.signalAt)uit.mis++;if(s.state==='NU'){uit.trades++;if(s.sign>0)uit.koop++;if(s.brake)uit.rem++;uit.g=[a.weight,s.weight]}}
   const pos={id:'1',market:'XAUUSD',side:'LONG',entry:4000,sl:3990,price:4030,opened:l.H1.at(-6).t,strategy:tvwFundAsia},doe=x=>JSON.stringify(tvwFundPlanFor({...pos,strategy:x},{H1:l.H1.slice(-125)},l.H1.at(-1).t+H+1));uit.beheer=doe(tvwFundAsia)===doe(tvwSnelAzie);[tvwPortfolio,tvwLearning,tvwLive.session]=bewaar;tvwFundSnel=false;return uit});
  console.log('Azië',JSON.stringify(z));A.deepEqual([z.mis,z.rem,z.beheer],[0,0,true]);A.ok(z.dagen>150&&z.trades>50&&z.koop>5&&z.koop<z.trades);A.deepEqual(z.g,[.8,.9]);ok('Azië-trade: '+z.dagen+' dagen en '+z.trades+' trades gelijk aan 1.3 (richting, stop, doel en beheer), met risico 0,90%');
 }

 if(DEEL==='handel'){
  await klaar();await foto('1-live');const c=await p.evaluate(()=>({s:tvwLive.config.strategies.length,d:tvwLiveTactics(tvwLive.config).length,snel:tvwFundSnel,filter:tvwFundFilter,mode:tvwFundMode,i:tvwLive.config.interval,loop:tvwLive.config.doorlopend}));A.deepEqual(c,{s:1,d:3,snel:true,filter:false,mode:'challenge',i:60,loop:true});
  A.match(await tegel(),/nog geen ronde op deze rekening/);ok('knop zet alles goed voor de snelle versie');
  await p.click('button:has-text("Start sessie")');let r=await tot(ronde,'ronde');A.deepEqual([r.status,r.poging,r.fase,r.start],['loopt',1,1,1e5]);A.ok(await staat(/Tactiek: Snelle versie/));const mt=await tot(()=>p.evaluate(()=>tvwBridge('meter').then(m=>m.tactiek==='snel'&&m)),'meter');A.deepEqual([mt.doel,mt.laatste,mt.instelling.saldo,mt.instelling.fase],[110,90,1e5,1]);ok('start: challenge 1, fase 1 met het saldo van de demo, en de demo-meter gaat vanzelf mee');
  // goud: elke eenheid een stap hoger. De koers wordt zo gezet dat het volgende niveau net geraakt is.
  const prijs={};const koop=async(m,wens)=>{const a=await niveau(m);prijs[m]=+(a.px+.05*a.atr).toFixed(2);stuur({prijs});await W(1500);const voor=logEA('ORDER').length,r0=rek(),over=vrijNu(r0,m,'LONG',1e5);
   if(over<wens*.25){await minuut('melding over de grens',()=>staat(/Grens van 2% per idee: voor XAU\/USD koop is nog 0,\d+% ruimte/));await W(800);A.equal(logEA('ORDER').length,voor);console.log(m,'geen order, ruimte',over.toFixed(3));return {vrij:over,k:0}}
   await minuut('order '+m,()=>logEA('ORDER').length>voor);await W(1300);const o=logEA('ORDER').at(-1),v=verwacht(o,r0,1e5,wens);console.log(m,JSON.stringify(v));
   A.equal(o.split(';')[4],m);A.ok(Math.abs(v.kreeg-v.vraag)<.0021,'risico '+v.kreeg+' tegen '+v.vraag);A.equal(v.lots,Math.round(v.k)/100);return v};
  const v1=await koop('XAUUSD',.875);A.ok(v1.vrij>1.999);const v2=await koop('BTCUSD',.625);A.ok(v2.vrij>1.99);ok('eerste orders: goud 0,875% en BTC 0,625%, op het dichtstbijzijnde lot');
  const minder=[];for(let i=0;i<2;i++){await vooruit(U);minder.push(await koop('XAUUSD',.875))}
  const idee=som(rek().positions.filter(x=>x.market==='XAUUSD'),x=>Math.min(0,(x.sl-x.entry)*x.volume*100));A.ok(idee>=-2000,'verlies per idee '+idee);await p.click('[data-key=live]');await W(500);console.log((await tegel()).replace(/\n+/g,' | ').slice(0,700));A.match(await tegel(),/Goud koop[\s\S]*ruimte \(grens 2%\)/);await foto('2-loopt');const aantal=rek().positions.filter(x=>x.market==='XAUUSD').length;A.ok(aantal>=2);ok('goud bijgekocht tot '+aantal+' trades; alles samen verliest op zijn stop hoogstens 2%: '+idee.toFixed(0)+' van 100.000'+(minder.at(-1).k?'':'; daarna geen order meer, met uitleg'));
  // een dag later ligt het laagste punt van 24 uur boven de eerste stop: alle stops moeten daar staan, en de ruimte per idee wordt groter
  const ruimte=r=>+/Goud koop\s+nog ([\d,]+)%/.exec(r)[1].replace(',','.'),eerst=ruimte(await tegel()),oud=new Set(rek().positions.map(x=>x.id));await vooruit(27*U);await minuut('stops',()=>logEA('MODIFY').length>=oud.size);await W(1500);
  const laag=await p.evaluate(()=>Object.fromEntries(['XAUUSD','BTCUSD'].map(m=>[m,Math.min(...tvwTerminal.quotes[m].bars.H1.filter(b=>b.t+36e5<=Date.now()).slice(-24).map(b=>b.l))])));for(const x of rek().positions)if(oud.has(x.id))A.ok(Math.abs(x.sl-laag[x.market])<.02,x.market+' stop '+x.sl+' tegen '+laag[x.market]);
  await minuut();await W(800);const later=ruimte(await tegel());A.ok(later>eerst+.5,eerst+' > '+later);ok('stops van alle '+oud.size+' trades staan op het laagste punt van 24 uur; ruimte voor goud van '+eerst+'% naar '+later+'%');
  // herladen: zelfde stand, geen dubbele orders
  const voor=logEA('ORDER').length,stand=await ronde();await p.reload();await p.waitForFunction(()=>typeof tvwRunLive==='function');await haak();await W(3000);await tot(()=>staat(/De sessie loopt weer/),'loopt weer');await W(1500);A.equal(logEA('ORDER').length,voor);const na=await ronde();A.deepEqual([na.begin,na.start,na.poging,na.fase],[stand.begin,stand.start,stand.poging,stand.fase]);ok('herladen: de ronde gaat door waar hij was, zonder dubbele order');
  // doel van fase 1
  prijs.XAUUSD=+(prijs.XAUUSD+Math.ceil((111500-rek().eq)/som(rek().positions.filter(x=>x.market==='XAUUSD'),x=>x.volume*100))).toFixed(2);stuur({prijs});await tot(()=>rek().eq>=110000,'vermogen boven het doel',10);
  const open=rek().positions.length;await minuut('alles dicht',()=>rek().positions.length===0);A.ok(await staat(/Snelle versie · Doel van fase 1 gehaald/));await minuut('wachten',async()=>(await ronde()).status==='wacht');r=await ronde();const saldo=rek().bal,mist=4-r.dagen.length;A.ok(saldo>=110000);A.equal(r.dagen.length,1);
  A.equal(dagNL(r.tot),dagNL(nu()+(3+mist*1.4)*D));A.equal(rek().dicht.length,open);A.ok(rek().dicht.every(x=>x.reden==='Via kantoor'));await p.click('[data-key=live]');await W(400);A.match(await tegel(),/Fase 2 begint/);await foto('3-doel');ok('doel fase 1: alle '+open+' trades dicht, saldo '+saldo+', fase 2 begint '+dagNL(r.tot));
  delete prijs.XAUUSD;delete prijs.BTCUSD;const stil=logEA('ORDER').length;stuur({prijs:{XAUUSD:(await niveau('XAUUSD')).px+1}});await minuut();await minuut();A.equal(logEA('ORDER').length,stil);A.ok(await staat(/geen nieuwe orders: Fase 2 begint/));ok('tijdens het wachten komt er geen order, ook niet bij een signaal');stuur({});
 }

 if(DEEL==='fase2'){
  // Een ronde die op fase 2 wacht: gemaakt met de regels zelf, met het saldo dat MT5 nu heeft.
  const saldo=111528.01;stuur({saldo});await tot(()=>rek().bal===saldo,'saldo');await W(1500);
  await p.evaluate(async s=>{const nu=Date.now(),D=864e5,m=o=>({nu:nu-3*D,saldo:s,vermogen:s,dag:0,open:0,posities:[],gesloten:[],...o});let r=tvwSnel.begin({account:'5550001',nu:nu-9*D,saldo:1e5});r.dagen=['1','2','3','4'];
   r=tvwSnel.stap(tvwSnel.stap(r,m({open:1,posities:[]})).ronde,m({})).ronde;r.tot=nu+3*36e5;tvwSnelRondes={5550001:{ronde:r,eerder:[]}};await tvwDoc('snelle-ronde',tvwSnelRondes)},saldo);
  await klaar();let r=await ronde();A.deepEqual([r.status,r.straks],['wacht',{poging:1,fase:2}]);await p.click('button:has-text("Start sessie")');await tot(rondes,'sessie');A.equal((await ronde()).begin,r.begin);A.match(await tegel(),/Fase 2 begint/);ok('sessie begint midden in een ronde: de stand blijft staan');
  await vooruit(r.tot-nu()-9e4);A.equal((await ronde()).status,'wacht');await vooruit(U);await minuut('fase 2',async()=>(await ronde()).status==='loopt');r=await ronde();A.deepEqual([r.poging,r.fase,r.start,r.dagen.length],[1,2,saldo,rek().positions.length?1:0]);
  A.deepEqual(await p.evaluate(()=>tvwBridge('meter').then(m=>[m.instelling.fase,m.instelling.saldo,m.doel,m.tactiek])),[2,saldo,105,'snel']);ok('fase 2 begint met saldo '+saldo+' en de demo-meter gaat mee');
  if(!rek().positions.length){const a=await niveau('BTCUSD');stuur({prijs:{BTCUSD:+(a.px+.05*a.atr).toFixed(2)}});await W(1500);await minuut('order fase 2',()=>rek().positions.length>0)}await W(1200);
  const q=rek(),x=q.positions[0],goud=x.market==='XAUUSD';A.equal(x.side,'LONG');stuur({prijs:{[x.market]:+(q.koers[x.market]+(saldo*1.052-q.eq)/som(q.positions.filter(y=>y.market===x.market),y=>y.volume*(goud?100:1))).toFixed(2)}});await tot(()=>rek().eq>=saldo*1.05,'doel fase 2',10);
  await minuut('dicht',()=>rek().positions.length===0);await minuut('klaar',async()=>(await ronde()).status==='gehaald');await p.click('[data-key=live]');await W(400);const t=await tegel();console.log(t.replace(/\n+/g,' | ').slice(0,500));A.match(t,/Beide fases zijn gehaald/);await foto('4-gehaald');ok('fase 2 gehaald: alles dicht en de ronde is klaar');
  const einde=logEA('ORDER').length;stuur({});await vooruit(U);await minuut();A.equal(logEA('ORDER').length,einde);A.ok(await staat(/geen nieuwe orders: Beide fases zijn gehaald/));ok('daarna komt er geen order meer');
  await p.click('button:has-text("Stop sessie")');await W(800);A.match(await p.evaluate(async()=>{const t=await tvwReadTerminal();return tvwStartLive(false,false,t.binding).then(()=>'gestart',e=>e.message)}),/Beide fases zijn gehaald.*Nieuwe ronde beginnen/);
  // back-up en terugzetten bewaren de ronde
  const [dl]=await Promise.all([p.waitForEvent('download'),p.evaluate(()=>tvwBackup())]),bk=JSON.parse(fs.readFileSync(await dl.path(),'utf8'));A.equal(bk.documents['snelle-ronde']['5550001'].ronde.status,'gehaald');
  await p.click('button:has-text("Nieuwe ronde beginnen")');await tot(async()=>/nog geen ronde/.test(await tegel()),'nieuwe ronde');A.match(await tegel(),/Eerdere rondes: .* beide fases gehaald/);ok('Nieuwe ronde beginnen: de uitslag blijft staan');
  await Promise.all([p.waitForNavigation(),p.evaluate(t=>{tvwRestore(new File([t],'b.json')).catch(()=>{})},JSON.stringify(bk))]);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(500);A.equal((await ronde()).status,'gehaald');ok('back-up en terugzetten bewaren de ronde');
 }

 if(DEEL==='verlies'){
  await klaar();stuur({saldo:98000});await tot(()=>rek().bal===98000,'saldo');await W(1500);await p.click('button:has-text("Start sessie")');let r=await tot(ronde,'ronde');A.equal(r.start,98000);
  const zet=async(m,naam)=>p.evaluate(([m,n])=>{const pl=tvwFundPlan[n==='g'?tvwSnelGoud:tvwSnelBtc],h=tvwTerminal.quotes[m].bars.H1.filter(b=>b.t+36e5<=Date.now());return Math.max(...h.slice(-pl.n).map(b=>b.h))+.05*tvwH1Atr(h)},[m,naam]);
  const beide=async()=>{const prijs={XAUUSD:+(await zet('XAUUSD','g')).toFixed(2),BTCUSD:+(await zet('BTCUSD','b')).toFixed(2)},v=logEA('ORDER').length;stuur({prijs});await W(1500);await minuut('twee orders',()=>logEA('ORDER').length>=v+2,25);await W(1500);return prijs};
  let prijs=await beide(),q=rek();A.equal(q.positions.length,2);
  // goud valt met een gat door zijn stop: meer dan 10% onder de start. BTC staat nog open en moet dicht. MT5 weigert dat eerst.
  const g=q.positions.find(x=>x.market==='XAUUSD');prijs.XAUUSD=+(g.entry-10100/(g.volume*100)).toFixed(2);stuur({prijs,weigerSluit:true});await tot(()=>rek().eq<=88200,'vermogen onder de grens',10);
  await minuut('sluitverzoek',()=>logEA('CLOSE').length>0);await tot(()=>staat(/Snelle versie · Challenge 1 verloren: vermogen .* 10% onder de start/),'melding');A.equal(rek().positions.length,1);r=await ronde();A.deepEqual([r.status,r.sluit],['sluit','kwijt']);await minuut();A.ok(await staat(/geen nieuwe orders: Challenge 1 is verloren/));await foto('5-verloren');ok('10% onder de start: meteen sluiten en geen nieuwe orders, ook als MT5 het sluiten weigert');
  stuur({prijs});await vooruit(6e5);await minuut('alsnog dicht',()=>rek().positions.length===0,30);await minuut('challenge 2 gepland',async()=>(await ronde()).status==='wacht');r=await ronde();A.deepEqual(r.straks,{poging:2,fase:1});A.equal(dagNL(r.tot),dagNL(nu()+D));ok('na 10 minuten opnieuw gevraagd en dicht; challenge 2 begint de volgende dag');
  const saldo=rek().bal;stuur({});await vooruit(r.tot-nu()-9e4);A.equal((await ronde()).status,'wacht');await vooruit(18e4);await minuut('challenge 2',async()=>(await ronde()).status==='loopt');r=await ronde();A.deepEqual([r.poging,r.fase,r.start,r.idee],[2,1,saldo,{}]);A.ok(Math.abs(r.basis.geld)<1);ok('challenge 2 begint na middernacht met saldo '+saldo+' en een schone dag');
  // dagverlies van 5% terwijl de rekening nog ruim boven de 10% staat
  await vooruit(8*U);prijs=await beide();q=rek();const g2=q.positions.filter(x=>x.market==='XAUUSD');A.ok(g2.length>0);const v=som(g2,x=>x.volume*100);prijs.XAUUSD=+(q.koers.XAUUSD-(q.eq-saldo*.945)/v).toFixed(2);stuur({prijs});await tot(()=>rek().dag<=-saldo*.05,'dagverlies',10);A.ok(rek().eq>saldo*.9);
  await minuut('dicht',()=>rek().positions.length===0);await minuut('klaar',async()=>(await ronde()).status==='kwijt');A.ok(await staat(/Challenge 2 verloren: het verlies van vandaag is 5% van de start/));const n2=logEA('ORDER').length;stuur({});await vooruit(26*U);await minuut();A.equal(logEA('ORDER').length,n2);
  await p.click('[data-key=live]');await W(400);const t=await tegel();console.log(t.replace(/\n+/g,' | ').slice(0,700));A.match(t,/Beide challenges zijn verloren/);await foto('6-kwijt');ok('5% verlies op een dag: challenge 2 verloren, de ronde is klaar en er komt niets meer');
 }

 if(DEEL==='slot'){
  const melding=(strategies,live=true)=>p.evaluate(async([s,l])=>{Object.assign(tvwLive.config,structuredClone(tvwGoedSnel),{strategies:s.map(x=>({pak:tvwSnelPack,goud:tvwSnelGoud,dertien:tvwChalPack13,rust:tvwRustPack})[x])});const t=await tvwReadTerminal();return tvwStartLive(false,l,t.binding).then(()=>'gestart',e=>e.message)},[strategies,live]);
  for(const x of ['dertien','rust'])A.match(await melding(['pak',x]),/Vink alleen de (snelle versie|rustige trend) aan/);ok('samen met een andere tactiek start hij niet');
  stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);A.match(await melding(['pak']),/alleen op een demorekening/);A.match(await melding(['goud']),/alleen op een demorekening/);A.equal(await ronde(),null);
  const brug=await p.evaluate(async()=>{const t=await tvwReadTerminal(),cfg=strategies=>({...tvwGoedSnel,strategies,id:crypto.randomUUID().replaceAll('-',''),account:t.account,binding:t.binding,end:Date.now()+36e5}),uit={demo:t.demo};uit.sessie=await tvwBridge('session-start',cfg([tvwSnelPack])).then(()=>'gestart',e=>e.message);
   const q=t.quotes.XAUUSD,nu=Date.now(),order=strategy=>({id:crypto.randomUUID().replaceAll('-',''),at:nu,expires:nu+3e5,market:'XAU/USD',side:'LONG',entry:q.ask,sl:q.ask-50,tp:q.ask+500,risk:.5,mode:'market',source:'handmatig',account:t.account,binding:t.binding,reference:q.time,reason:'proef',strategy,trigger:'proef',audit:{mode:'rules',decidedAt:nu,quoteAt:q.time,quoteSource:'MT5',direction:'LONG',market:'XAU/USD',conditions:['a','b','c','d']}});
   uit.order=[];for(const s of tvwSnelParts)uit.order.push(await tvwBridge('order',order(s)).then(()=>'geplaatst',e=>e.message));return uit});
  console.log(JSON.stringify(brug));A.equal(brug.demo,false);A.match(brug.sessie,/alleen op een demorekening/);for(const x of brug.order)A.match(x,/alleen op een demorekening/);A.equal(logEA('ORDER').length,0);ok('echt geld: de pagina en de brug weigeren de sessie en elke order');
  A.match(await melding(['dertien'],false),/bevestiging voor een live-account/);ok('1.3 op echt geld werkt nog als eerst: vraagt een bevestiging');
  // trade van een ander op dezelfde demo: weigeren
  stuur({});await W(2500);await p.evaluate(async()=>{const t=await tvwReadTerminal(),q=t.quotes.XAUUSD,nu=Date.now();await tvwBridge('order',{id:crypto.randomUUID().replaceAll('-',''),at:nu,expires:nu+3e5,market:'XAU/USD',side:'LONG',entry:q.ask,sl:q.ask-50,tp:q.ask+500,risk:.5,mode:'market',source:'handmatig',account:t.account,binding:t.binding,reference:q.time,reason:'proef',strategy:tvwFundTrend,trigger:'proef',audit:{mode:'rules',decidedAt:nu,quoteAt:q.time,quoteSource:'MT5',direction:'LONG',market:'XAU/USD',conditions:['a','b','c','d']}})});
  await tot(()=>rek().positions.length===1,'trade van 1.3',10);await W(1500);A.match(await melding(['pak'],false),/nog een trade of order van een andere tactiek/);A.equal(await ronde(),null);ok('met een trade van een andere tactiek op dezelfde demo start hij niet');
  stuur({prijs:{XAUUSD:+(rek().positions[0].sl-1).toFixed(2)}});await tot(()=>!rek().positions.length,'dicht',10);stuur({});await W(2500);A.equal(await melding(['pak'],false),'gestart');A.equal((await ronde()).status,'loopt');ok('op een schone demo start hij wel');
  // een kapotte stand stopt nieuwe orders en vraagt om een nieuwe ronde
  await p.evaluate(()=>{tvwSnelRondes['5550001'].ronde.fase=7});await minuut();A.ok(await staat(/De stand van de ronde ontbreekt/));ok('een beschadigde stand: geen nieuwe orders, met uitleg');
 }

 if(DEEL==='meter'){
  const meter=()=>p.evaluate(()=>tvwBridge('meter')),hulp=()=>p.evaluate(()=>document.querySelector('[data-nav=hulp]').click());
  const rij=async()=>{await p.click('[data-deel=controle] button');await p.waitForFunction(()=>!document.querySelector('[data-deel=controle] button').disabled&&document.querySelector('[data-deel=controle] table'),null,{timeout:40000});return p.$$eval('[data-deel=controle] tr',r=>r.map(x=>x.innerText.replace(/\s+/g,' ')))},heeft=(c,re)=>A.ok(c.some(x=>re.test(x)),re+'\n'+c.join('\n'));
  await klaar();await hulp();await W(500);let c=await rij();console.log(c.join('\n'));heeft(c,/Goed Tactiek De snelle versie is aangevinkt/);heeft(c,/Goed Ronde Nog niet begonnen/);A.ok(!c.some(x=>/undefined|NaN|null|Fase en startsaldo|Filter van/.test(x)));ok('Controle kent de snelle versie voor de start');
  await p.click('[data-nav=overview]');await W(300);await p.click('[data-key=live]');await W(300);await p.click('button:has-text("Start sessie")');await tot(ronde,'ronde');await tot(async()=>(await meter()).tactiek==='snel','meter');await hulp();await tot(async()=>/dag 90/.test(await p.innerText('[data-deel=meter]')),'meter op het scherm');
  const t=await p.innerText('[data-deel=meter]');console.log(t.replace(/\n+/g,' | ').slice(0,1200));A.match(t,/dag 90/);A.doesNotMatch(t,/ROOD|undefined|NaN|null|niet aangevinkt/);await foto('7-meter');ok('meter vergelijkt met de snelle versie tot dag 90');
  c=await rij();console.log(c.join('\n'));await foto('8-controle');heeft(c,/Goed Ronde Challenge 1 van 2, fase 1, dag 1 van 90/);heeft(c,/Goed Markten voor de snelle versie/i);heeft(c,/Goed Kleinste lot/);A.ok(!c.some(x=>/undefined|NaN|null/.test(x)));ok('Controle laat de ronde zien');
  stuur({saldo:5000});await tot(()=>rek().bal===5000,'saldo');await W(2500);c=await rij();heeft(c,/Fout Kleinste lot .*te klein/);ok('Controle waarschuwt dat 5.000 te klein is');
  const m=await meter();A.ok(m.lijn.some(x=>x.at(-1)===null));A.deepEqual([m.lijn.length,m.lijn.at(-1)[0]],[30,90]);stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);c=await rij();heeft(c,/Fout Tactiek De snelle versie is aangevinkt, maar dit is een rekening met echt geld/);ok('Controle ziet een rekening met echt geld');
 }
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
