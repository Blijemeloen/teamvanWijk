// Ketentest V27.53: de twee hoofdkeuzes Challenge halen en Funded houden in het echte kantoor. DEEL=regels|gelijk|halen|zestig|funded|instap|swing|slot|scherm (instap en swing: V27.54). Vanuit de map onderzoek:
// TACTIEK=plus KLOK=1793779230000 DEEL=halen TVW_PROG="$PWD/../kantoor/Programma" bash checks/fund-run.sh checks/hoofd-e2e.cjs [map voor schermfoto's]
// Zelfde nagebootste MT5 als plus-e2e.cjs. Regels legt de sluitingstijden naast de functies uit TVW-Plus.mq5 (g++ nodig).
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),os=require('os'),{execFileSync}=require('child_process'),A=require('assert/strict');
const URL='http://127.0.0.1:18764/',W=ms=>new Promise(r=>setTimeout(r,ms)),DEEL=process.env.DEEL||'regels',FOTO=process.argv[2],U=36e5,D=864e5;
const MAP=path.join(__dirname,'../run34/app/MetaQuotes/Terminal/Common/Files/TvW'),EA=path.join(__dirname,'mock/mock-ea-fund.log'),PROG=process.env.TVW_PROG||path.join(__dirname,'../../kantoor/Programma');
let n=0,sprong=0;const ok=t=>{n++;console.log('OK',t)};
const nu=()=>+process.env.TVW_FAKE_NOW+Date.now()-+process.env.START_REAL+sprong,logEA=soort=>fs.readFileSync(EA,'utf8').split('\n').filter(r=>r.includes(' '+soort+' ')).map(r=>r.split(' '+soort+' ')[1]);
const leg=(f,x)=>{fs.writeFileSync(f+'.t',x);fs.renameSync(f+'.t',f)},stuur=o=>leg(MAP+'/stuur.json',JSON.stringify(o)),rek=()=>JSON.parse(fs.readFileSync(MAP+'/rekening.json','utf8'));
const tot=async(f,wat,s=30)=>{for(let i=0;i<s*4;i++){const x=await f();if(x)return x;await W(250)}throw Error('niet gelukt binnen '+s+' s: '+wat)};

function regels(){
 const S=require(PROG+'/snel.js'),t0=Date.UTC(2026,10,10,9),m=o=>({nu:t0,saldo:1e4,vermogen:1e4,dag:0,open:0,posities:[],gesloten:[],...o}),stap=(r,o)=>S.stap(r,m(o)).ronde,nieuw=o=>S.begin({account:'7',nu:t0,saldo:1e4,...o});
 const r=nieuw({soort:'halen'}),r2=nieuw({soort:'halen',fase:2}),f=nieuw({soort:'funded'}),plus=nieuw({soort:'plus'});for(const x of [r,r2,f,plus])A.equal(S.geldig(x),true);A.throws(()=>nieuw({soort:'halen',fase:3}));
 A.deepEqual([S.metRem(r),S.metRem(r2),S.metRem(f),S.metRem(plus),S.metRem({...plus,fase:2}),S.metRem(nieuw())],[true,false,true,true,true,false]);A.deepEqual([S.doelVan(r),S.doelVan(r2),S.doelVan(f)],[11000,10500,Infinity]);ok('alleen Challenge halen in fase 2 heeft geen rem; 1.3 Plus houdt hem in beide fases; funded heeft geen doel');
 let k=stap(stap({...r,dagen:['1','2','3','4']},{open:1,vermogen:11001}),{saldo:11001,vermogen:11001});A.equal(k.status,'gehaald');A.match(S.waarom(k),/^Fase 1 is gehaald\. Krijg je van FTMO de rekening voor fase 2/);
 k=stap(stap({...r2,dagen:['1','2']},{open:1,vermogen:10501}),{saldo:10501,vermogen:10501});A.equal(k.status,'gehaald');A.match(S.waarom(k),/je hebt er 2\. Open op 2 andere dagen .*De challenge is binnen.*Funded houden/);A.equal(stap(k,{nu:t0+30*D,saldo:10501,vermogen:10501}).status,'gehaald');ok('na elke fase stopt hij en zegt hij wat je doet; te weinig handelsdagen staat erbij');
 k=stap(f,{saldo:15000,vermogen:15000});A.equal(k.status,'loopt');k=stap(f,{saldo:8999,vermogen:8999});A.deepEqual([k.status,k.sluit],['kwijt','kwijt']);k=stap(f,{vermogen:9400,open:1,dag:-501});A.deepEqual([k.status,k.sluit],['sluit','kwijt']);ok('funded loopt door bij winst en stopt bij 10% verlies of 5% op een dag');
 A.deepEqual([S.tijdVoorNieuw(r,9999,t0+59*D),S.tijdVoorNieuw(r,9999,t0+60*D),S.tijdVoorNieuw(r,10001,t0+60*D),S.tijdVoorNieuw(r2,9000,t0+99*D),S.tijdVoorNieuw(plus,9000,t0+99*D)],[false,true,false,false,false]);A.deepEqual([9300,10400,10650,100100,7777].map(S.maatVan),[10000,10000,10000,100000,7777]);ok('na 60 dagen onder de start: tijd voor een nieuwe challenge, alleen in fase 1');
 // sluitingstijden: elke minuut van 2018 tot en met 2027 naast de robot
 const mq=fs.readFileSync(path.join(PROG,'../TVW-Plus.mq5'),'latin1'),stuk=(a,b)=>{const i=mq.indexOf(a),j=mq.indexOf(b,i);A.ok(i>0&&j>i,a);return mq.slice(i,j)},map=fs.mkdtempSync(path.join(os.tmpdir(),'rust-'));
 fs.writeFileSync(map+'/r.cpp','#include <cstdio>\n#include <string>\n#include <cmath>\nusing std::string;int StringFind(const string&a,const char*b){return (int)a.find(b);}int StringFind(const string&a,const string&b){return (int)a.find(b);}\n'+stuk('int Teken(','// Dagen van FTMO').replace(/\bArr</g,'')+
  '\nint main(){long a=Dagen(2018,1,1)*86400,b=Dagen(2028,1,1)*86400;for(long t=a;t<b;t+=60){long d=t/86400,s=t%86400;int w=Weekdag(t);int g=s>=60*GoudTot(d)?2:Nieuwstijd(t)?1:0,c=(w==0||w==6||(w==5&&s>=84600))?1:0;int e=(GoudTot(d)<1440&&s>=60*GoudTot(d)-6000)||Nieuwstijd(t);putchar(48+g*2+c+e*8);}for(long u=a;u<b;u+=1800)printf(" %ld",Server(u)-u);}');
 execFileSync('g++',['-O1','-w','-std=c++17',map+'/r.cpp','-o',map+'/r']);const uit=execFileSync(map+'/r',{maxBuffer:1e9,encoding:'latin1'}),[reeks,...ver]=uit.split(' ');fs.rmSync(map,{recursive:true});
 const a=Date.UTC(2018,0,1);let uren=0,mis=0,dichtbij=0,per={};for(let i=0;i<ver.length;i++){uren++;if(S.server(a+i*18e5)-(a+i*18e5)!==+ver[i]*1000)mis++}A.equal(mis,0);
 // elke 5 minuten via de echte functie dicht(), op echte tijd
 for(let i=0;i<ver.length;i++)for(let q=0;q<30;q+=5){const t=a+i*18e5+q*6e4,st=t+ +ver[i]*1000,x=reeks.charCodeAt((st-a)/6e4)-48;if(!(x>=0))continue;const g=S.dicht('XAUUSD',t),b=S.dicht('BTCUSD',t),wil=x>>1&3,e=S.geenInstap('XAUUSD',t);if(!!e!==!!(x&8)||S.geenInstap('BTCUSD',t))mis++;if(e&&!g)dichtbij++;if((g?/nieuws/.test(g)?1:2:0)!==wil||!!b!==!!(x&1))mis++;per[g||'open']=(per[g||'open']||0)+1}
 console.log(uren,'halve uren, in stappen van 5 minuten:',JSON.stringify(per));A.equal(mis,0);A.ok(dichtbij>9000,String(dichtbij));ok('weekend, feestdagen en nieuwstijden van 2018 tot en met 2027 gelijk aan de robot; geen nieuwe goudtrade vanaf twee uur voor de sluiting en rond nieuws gelijk aan de test van ronde 154');
 const vr=(u,m)=>S.geenInstap('XAUUSD',Date.UTC(2026,10,6,u,m),{at:Date.UTC(2026,10,6,u,m),events:[]});A.deepEqual([vr(19,49),!!vr(19,50),!!vr(21,40)],['',true,true]);A.match(S.geenInstap('XAUUSD',t0,{at:t0,events:[{time:t0+2e5,title:'CPI m/m',country:'USD'}]}),/^er groot dollarnieuws \(CPI m\/m\) is$/);
 const sw=nieuw({soort:'funded',swing:true});A.deepEqual([sw.swing,S.geldig(sw),f.swing,nieuw({soort:'halen',swing:true}).swing],[true,true,undefined,undefined]);ok('vrijdag vanaf 14.50 uur New York; Swing hoort alleen bij Funded houden');
 const t=Date.UTC(2026,10,10,13,30),ev=(title,country='USD')=>({at:t,events:[{time:t,title,country}]}),d=(e,min)=>S.dicht('XAUUSD',t+min*6e4,e);
 for(const x of ['Non-Farm Employment Change','Unemployment Rate','Average Hourly Earnings m/m','CPI y/y','Core CPI m/m','Advance GDP q/q','Final GDP q/q','Federal Funds Rate','FOMC Statement','FOMC Meeting Minutes'])A.match(d(ev(x),-4),/groot dollarnieuws/,x);
 for(const x of ['ADP Non-Farm Employment Change','Retail Sales m/m','ISM Manufacturing PMI','Unemployment Claims'])A.equal(d(ev(x),0),'',x);A.equal(d(ev('CPI y/y','EUR'),0),'');A.deepEqual([-6,-5,0,2,3].map(x=>!!d(ev('CPI m/m'),x)),[false,true,true,true,false]);A.equal(S.dicht('BTCUSD',t,ev('CPI m/m')),'');
 A.match(S.dicht('XAUUSD',t,{at:t-9*D,events:[{time:t-9*D,title:'CPI m/m',country:'USD'}]}),/mogelijk/);ok('goud dicht van 5 minuten voor tot 3 minuten na groot dollarnieuws; een oude kalender telt niet en dan gelden vaste tijden');
}

(async()=>{
 if(DEEL==='regels'){regels();console.log(n+' controles goed');return}
 const b=await chromium.launch(),ctx=await b.newContext({viewport:{width:1440,height:1000}}),errs=[];await ctx.clock.install({time:nu()-1000});
 const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));p.on('dialog',d=>d.accept());await p.goto(URL);await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});await W(400);
 const foto=async naam=>{if(FOTO)await p.screenshot({path:FOTO+'/'+naam+'.png',fullPage:true})},staat=async re=>(await p.evaluate(()=>(tvwLive.session?.log||[]).map(x=>x.line))).some(x=>re.test(x));
 const ronde=(a='5550001')=>p.evaluate(a=>tvwSnelRondes[a]?.ronde||null,a),bord=()=>p.innerText('.tvw-board'),live=async()=>{await p.click('[data-nav=overview]');await W(200);await p.click('[data-key=live]');await W(300)};
 const kies=async id=>{await live();await p.click('[data-tactiek="'+id+'"]');await W(400)},start=()=>p.click('button:has-text("Start sessie")'),toast=()=>p.innerText('#toast');
 const haak=()=>p.evaluate(()=>{if(tvwRunLive.haak)return;const echt=tvwRunLive;window.tvwBezig=0;tvwRunLive=async s=>{window.tvwBezig++;try{return await echt(s)}finally{window.tvwBezig--}};tvwRunLive.haak=true}),rust=()=>tot(()=>p.evaluate(()=>!window.tvwBezig),'ronde klaar');await haak();
 const vooruit=async ms=>{while(ms>0){await rust();const s=Math.min(ms,2*D);ms-=s;sprong+=s;leg(path.join(__dirname,'../run34/sprong'),String(sprong));await tot(()=>rek().at>nu()-4000,'MT5 op de nieuwe tijd');await W(400);await p.clock.fastForward(s);await W(900);await rust()}};
 const rondes=()=>p.evaluate(()=>tvwLive.session?.rounds||0),minuut=async(wat,f,s=20)=>{const x=await rondes();await vooruit(6e4);await tot(async()=>await rondes()>x,'nieuwe ronde');return f?tot(f,wat,s):0},filter=()=>p.evaluate(()=>tvwShadowFactor);
 const niveau=m=>p.evaluate(m=>{const naam=tvwLiveTactics(tvwLive.config).find(x=>tvwFundPlan[x]?.market===(m==='XAUUSD'?'XAU/USD':'BTC/USD')),pl=tvwFundPlan[naam],h=tvwTerminal.quotes[m].bars.H1.filter(b=>b.t+36e5<=Date.now()),atr=tvwH1Atr(h),eigen=(tvwPortfolio?.positions||[]).filter(x=>x.market===m&&x.strategy===naam);return {px:eigen.length?Math.max(...eigen.map(x=>x.entry))+atr:Math.max(...h.slice(-pl.n).map(b=>b.h)),atr}},m);
 // Koop en controleer dat het gevraagde risico het dichtstbijzijnde lot bij de wens is.
 const prijs={},koop=async(m,wens)=>{const a=await niveau(m);prijs[m]=+(a.px+.05*a.atr).toFixed(2);stuur({...extra,prijs});await W(1500);const voor=logEA('ORDER').length,r0=rek();await minuut('order '+m,()=>logEA('ORDER').length>voor);await W(1300);const x=logEA('ORDER').at(-1).split(';'),een=.01*(m==='XAUUSD'?100:1)*Math.abs(+x[7]-+x[8])/r0.eq*100,k=Math.floor(wens/een+.5),vraag=Math.min(.9,Math.ceil((k+Math.min(.5,.05*k))*een*1000)/1000);
  console.log(m,'wens',wens.toFixed(3),'vraag',vraag,'kreeg',x[10]);A.equal(x[4],m);A.ok(Math.abs(+x[10]-vraag)<.0021,'risico '+x[10]+' tegen '+vraag)};let extra={};

 if(DEEL==='gelijk'){
  // Zelfde signaal, stop en doel als 1.3 Plus, met alleen een ander risico: halen fase 1 gelijk, halen fase 2 zonder rem, funded 0,48 keer.
  const {MK}=require(path.join(__dirname,'../o2/mkt.cjs')),rij=X=>X.H().filter((_,i,q)=>i>q.length-6500).map(b=>[b.t,b.o,b.h,b.l,b.c]);
  const z=await p.evaluate(async([XH,BH])=>{
   const u={uren:0,nu:0,mis:0,gewicht:0,azie:0,minder:0,eerst:[]},H=36e5,DG=864e5,acc='5550001';tvwLearning=[];tvwLive.session={active:true,account:acc,config:{auto:true,strategies:[]},orders:[]};tvwCalendar={at:Date.now(),events:[]};
   const rem=s=>{const d=(1-s/1e5)*100;return d>6?.1:d>4?.25:d>2?.4:d>.5?.7:1},standen=[[1e5,1],[1e5,.5],[99400,1],[97500,1],[97500,.5],[95500,1],[93500,.5],[104000,1]];
   const soorten=[['halen',1,tvwHaalPack,tvwHaalGoud,tvwHaalAzie,tvwHaalBtc,(w,s,f)=>Math.min(.9,w*rem(s)*f)],['halen',2,tvwHaalPack,tvwHaalGoud,tvwHaalAzie,tvwHaalBtc,(w,s,f)=>Math.min(.9,w*f)],['funded',1,tvwHoudPack,tvwHoudGoud,tvwHoudAzie,tvwHoudBtc,(w,s,f)=>.48*w*rem(s)*f]];let i=0;
   const zet=(soort,fase,pak,s,f)=>{tvwShadowFactor=f;tvwPortfolio={live:true,account:acc,balance:s,equity:s,positions:[]};tvwTerminal={...tvwTerminal,account:acc,equity:s};tvwSnelRondes={[acc]:{ronde:tvwSnel.begin({account:acc,nu:Date.now(),saldo:1e5,soort,fase})}};tvwLive.session.config.strategies=[pak];tvwLiveTactics({strategies:[pak]})};
   const kijk=(a,c,wil)=>{u.uren++;if(a.state!==c.state||a.sign!==c.sign||a.stop!==c.stop||a.target!==c.target||a.fund?.level!==c.fund?.level){u.mis++;if(u.eerst.length<4)u.eerst.push([a.state,c.state,c.reason])}if(c.state!=='NU')return;u.nu++;const k=tvwFundRiskNow()*c.weight;if(Math.abs(k-wil)>1e-9){u.gewicht++;if(u.eerst.length<4)u.eerst.push(['risico',wil,k])}};
   const echt=Date.now;Date.now=()=>Date.UTC(2026,10,10,18);tvwCalendar.at=Date.now();
   for(const [B0,markt,g,w,n] of [[XH,'XAU/USD',3,.875,48],[BH,'BTC/USD',5,.625,96]]){const B=B0.map(([t,o,h,l,c])=>({t,o,h,l,c}));for(let j=130;j<B.length;j+=2){const kort=B.slice(j-123,j+1),at=B[j].t+H+3e4,px=j%4?Math.max(...kort.slice(-n).map(b=>b.h))*1.0001:B[j].c,[s,f]=standen[i++%8],S=soorten[i%3];
     zet('plus',1,tvwPlusPack,s,f);const a=tvwFundTrendSetup({H1:kort},markt,at,px,g===3?tvwPlusGoud:tvwPlusBtc);zet(S[0],S[1],S[2],s,f);kijk(a,tvwFundTrendSetup({H1:kort},markt,at,px,S[g]),S[6](w,s,f))}}
   const l=await tvwLoadGoldLong(true),open=new Map(l.M15.map(b=>[b.t,b.o])),uur=new Map(l.H1.map((b,k)=>[b.t,k]));
   for(const r of l.rows){const at=r.d*DG+2*H+3e4,k=uur.get(r.d*DG+H),px=open.get(r.d*DG+2*H);if(!(k>1500)||!px)continue;const lang={...l,H1:l.H1.slice(0,k+1)},[s,f]=standen[i++%8],S=soorten[i%3];u.azie++;zet('plus',1,tvwPlusPack,s,f);const a=tvwFundAsiaSetup('XAU/USD',at,px,lang,tvwPlusAzie);zet(S[0],S[1],S[2],s,f);kijk(a,tvwFundAsiaSetup('XAU/USD',at,px,lang,S[4]),S[6](1,s,f))}
   // plafond: funded met de rem, halen zonder
   const pos=[{id:'1',strategy:tvwHoudGoud,sl:4000,slMoney:-4000,pnl:1000,price:4100,side:'LONG'}];zet('funded',1,tvwHoudPack,97000,1);u.capF=tvwFundCapStops(pos,97000,97000,tvwSnel.startsaldo()).cap;zet('halen',2,tvwHaalPack,97000,1);u.capH=tvwFundCapStops(pos,97000,97000,tvwSnel.startsaldo()).cap;
   zet('plus',1,tvwPlusPack,1e5,1);const kort=XH.slice(-125).map(([t,o,h,l,c])=>({t,o,h,l,c}));u.uit=[tvwHaalGoud,tvwHoudGoud].map(x=>tvwFundTrendSetup({H1:kort},'XAU/USD',kort.at(-1).t+H+1,1e9,x).state);Date.now=echt;return u;
  },[rij(MK.XAU),rij(MK.BTC5)]);
  console.log(JSON.stringify(z));A.deepEqual([z.mis,z.gewicht,z.uit],[0,0,['NIET','NIET']]);A.ok(z.uren>5000&&z.nu>2000&&z.azie>150);A.deepEqual([z.capF,z.capH].map(Math.round),[1746,4365]);ok(z.uren+' momenten: zelfde signaal, stop en doel als 1.3 Plus; '+z.nu+' keer het juiste risico; plafond funded × rem');
 }

 if(DEEL==='halen'){
  await live();await foto('h1-keuze');A.deepEqual(await p.evaluate(()=>[...document.querySelectorAll('[data-tactiek]')].filter(x=>x.checkVisibility()).map(x=>x.dataset.tactiek)),['halen','funded']);await kies('halen');await foto('h2-halen');A.match(await bord(),/Welke fase is rekening 5550001\?/);A.equal(await p.inputValue('[data-vragen] input'),'100000');
  await start();await W(600);A.match(await toast(),/Kies eerst of deze rekening voor fase 1 of fase 2 is/);A.equal(await ronde(),null);ok('twee knoppen in beeld; zonder fase start hij niet');
  await p.selectOption('[data-vragen] select','1');await p.fill('[data-vragen] input','200000');await p.keyboard.press('Tab');await start();await W(600);A.match(await toast(),/10% of meer onder het startsaldo/);await p.fill('[data-vragen] input','100000');await p.keyboard.press('Tab');
  await start();let r=await tot(ronde,'ronde');A.deepEqual([r.soort,r.fase,r.start,r.status],['halen',1,1e5,'loopt']);await minuut();const f=await filter();await koop('XAUUSD',Math.min(.9,.875*f));ok('fase 1 loopt en goud vraagt '+.875*f+'%');
  await live();const t=await bord();console.log(t.replace(/\n+/g,' | ').slice(0,900));A.match(t,/Challenge halen · fase 1/);A.match(t,/Rem\s+uit/);A.doesNotMatch(t,/undefined|NaN|Infinity/);await foto('h3-loopt');
  stuur({prijs,saldo:111500});await tot(()=>rek().eq>=110000,'doel',10);await minuut('alles dicht',()=>rek().positions.length===0);await minuut('klaar',async()=>(await ronde()).status==='gehaald');await live();A.match(await bord(),/Fase 1 is gehaald\..*FTMO vraagt 4 handelsdagen en je hebt er 1.*kies hier Fase 2/);await foto('h4-gehaald');const v=logEA('ORDER').length;await vooruit(3*D);await minuut();A.equal(logEA('ORDER').length,v);ok('doel gehaald: alles dicht, uitleg in beeld, en ook dagen later geen orders meer');
  await p.click('button:has-text("Stop sessie")');await W(800);await start();await W(600);A.match(await toast(),/Fase 1 is gehaald/);
  // nieuwe rekening van FTMO voor fase 2
  extra={acc:'5550002',bind:'218-7-7-7-7',saldo:100000};delete prijs.XAUUSD;stuur({...extra,prijs});await tot(()=>p.evaluate(()=>String(tvwTerminal?.account)==='5550002'),'andere rekening',30);await W(2500);await live();A.match(await bord(),/Welke fase is rekening 5550002\?/);A.equal(await p.inputValue('[data-vragen] select'),'0');await start();await W(600);A.match(await toast(),/Kies eerst/);
  await p.selectOption('[data-vragen] select','2');await start();r=await tot(()=>ronde('5550002'),'fase 2');A.deepEqual([r.fase,r.start],[2,1e5]);ok('op de nieuwe rekening vraagt hij de fase opnieuw en begint fase 2');
  extra.saldo=95500;stuur({...extra,prijs});await tot(()=>rek().bal===95500,'saldo');await W(1500);await minuut();const f2=await filter();await koop('BTCUSD',.625*f2);await live();A.match(await bord(),/Rem\s+uit in fase 2/);await foto('h5-fase2');ok('fase 2, saldo 4,5% onder de start: geen rem, bitcoin vraagt gewoon '+.625*f2+'%');
  await p.reload();await p.waitForFunction(()=>typeof tvwRunLive==='function');await haak();await tot(()=>staat(/De sessie loopt weer/),'loopt weer');A.deepEqual([(await ronde('5550002')).fase,(await ronde('5550002')).start],[2,1e5]);ok('na herladen loopt fase 2 door');
 }

 if(DEEL==='zestig'){
  await kies('halen');await p.selectOption('[data-vragen] select','1');await start();await tot(ronde,'ronde');stuur({saldo:99000});await tot(()=>rek().bal===99000,'saldo');await minuut();await live();A.doesNotMatch(await bord(),/Tijd voor een nieuwe/);
  await p.evaluate(async()=>{tvwSnelRondes['5550001'].ronde.begin-=61*864e5;tvwSnelRondes['5550001'].ronde.vanaf-=61*864e5;await tvwDoc('snelle-ronde',tvwSnelRondes)});await minuut('melding',()=>staat(/Tijd voor een nieuwe challenge: fase 1 loopt 62 dagen/));await live();A.match(await bord(),/Tijd voor een nieuwe challenge.*Is dit al je derde\?/);await foto('h6-zestig');ok('na 60 dagen onder de start staat het in de tegel en het logboek; er sluit niets vanzelf');A.equal((await ronde()).status,'loopt');
  await p.click('button:has-text("Stop sessie")');await W(800);await p.click('button:has-text("Nieuwe ronde beginnen")');await W(800);A.equal(await ronde(),null);await live();A.equal(await p.inputValue('[data-vragen] select'),'0');A.match(await bord(),/Challenge halen zelf gestopt bij fase 1/);ok('Nieuwe ronde beginnen: de fase kies je opnieuw');
 }

 if(DEEL==='funded'){
  await kies('funded');await foto('g1-funded');A.equal(await p.inputValue('[data-vragen] select'),'standard');A.doesNotMatch(await bord(),/Funded: fase/);await start();let r=await tot(ronde,'ronde');A.deepEqual([r.soort,r.start],['funded',1e5]);await minuut();const f=await filter();await koop('XAUUSD',.42*f);await koop('BTCUSD',.3*f);ok('funded: goud '+(.42*f).toFixed(2)+'% en bitcoin '+(.3*f).toFixed(2)+'%');
  await live();const t=await bord();console.log(t.replace(/\n+/g,' | ').slice(0,700));A.match(t,/Funded houden · rekening 5550001/);A.match(t,/Uitbetalen\s+nog niet/);A.doesNotMatch(t,/undefined|NaN|Infinity|Doel\s/);await foto('g2-loopt');
  // groot nieuws over 4 minuten: goud dicht, bitcoin niet
  await p.evaluate(()=>{tvwCalendar={at:Date.now(),events:[{time:Date.now()+5*6e4,title:'CPI m/m',country:'USD',impact:'High'}]}});await minuut('goud dicht',()=>!rek().positions.some(x=>x.market==='XAUUSD'));A.ok(rek().positions.some(x=>x.market==='BTCUSD'));A.ok(await staat(/sluiten: dicht door groot dollarnieuws \(CPI m\/m\)/));ok('5 minuten voor groot dollarnieuws gaat goud dicht en bitcoin niet');
  // vrijdag 6 november 2026, 16:30 New York = 21:30 UTC
  await p.evaluate(()=>{tvwCalendar={at:Date.now(),events:[]}});await vooruit(Date.UTC(2026,10,6,21,26)-nu());if(!rek().positions.length){for(const k in prijs)delete prijs[k];await koop('BTCUSD',.3*await filter())}A.ok(rek().positions.length>0);await vooruit(Date.UTC(2026,10,6,21,30,20)-nu());await minuut('alles dicht',()=>rek().positions.length===0);A.ok(await staat(/sluiten: dicht door het weekend/));
  const v=logEA('ORDER').length,a=await niveau('BTCUSD');stuur({prijs:{BTCUSD:+(a.px+.05*a.atr).toFixed(2)}});await minuut();await vooruit(20*U);const c=await niveau('BTCUSD');stuur({prijs:{BTCUSD:+(c.px+.05*c.atr).toFixed(2)}});await W(1500);await minuut();A.equal(logEA('ORDER').length,v);A.ok(await staat(/BTC\/USD blijft dicht door het weekend/));await live();A.match(await bord(),/Nu dicht\s+Goud door het weekend, Bitcoin door het weekend/);await foto('g3-weekend');ok('vrijdag 16:30 New York alles dicht, ook bitcoin, en in het weekend geen orders');
  stuur({saldo:104000});await tot(()=>rek().bal===104000,'saldo');await W(2500);await live();A.match(await bord(),/Uitbetalen\s+1\.000 USD kan eruit/);A.equal((await ronde()).status,'loopt');ok('uitbetalen: alles boven de start plus 3%');
 }

 const duw=async m=>{const a=await niveau(m);prijs[m]=+(a.px+.05*a.atr).toFixed(2);stuur({...extra,prijs});await W(1500);const v=logEA('ORDER').length;await minuut();await W(1500);return logEA('ORDER').slice(v).map(x=>x.split(';')[4])};
 const nieuws=min=>p.evaluate(m=>{tvwCalendar={at:Date.now(),events:m===null?[]:[{time:Date.now()+m*6e4,title:'CPI m/m',country:'USD',impact:'High'}]}},min);

 if(DEEL==='instap'){
  await kies('halen');await p.selectOption('[data-vragen] select','1');await start();await tot(ronde,'ronde');await minuut();const f=await filter();await koop('XAUUSD',.875*f);
  await nieuws(5);await minuut();A.deepEqual(await duw('XAUUSD'),[]);A.ok(await staat(/XAU\/USD · (Nora: CPI|.*omdat er groot dollarnieuws)/));A.equal(rek().positions.length,1);ok('rond groot dollarnieuws geen nieuwe goudtrade, de open trade blijft staan');
  await nieuws(null);await vooruit(Date.UTC(2026,10,6,19,52)-nu());await nieuws(null);const open=rek().positions.length;A.ok(!(await duw('XAUUSD')).includes('XAUUSD'));A.ok(await staat(/omdat goud binnen twee uur dichtgaat/));A.equal(rek().positions.filter(x=>x.market==='XAUUSD').length,open);await live();A.match(await bord(),/Goud\s+nu geen nieuwe trade, omdat goud binnen twee uur dichtgaat/);await foto('i1-instap');
  const v=logEA('ORDER').length;await koop('BTCUSD',.625*await filter());A.ok(logEA('ORDER').length>v);ok('vrijdag 14.52 uur New York: geen nieuwe goudtrade, bitcoin mag nog wel');
  await vooruit(Date.UTC(2026,10,6,21,32)-nu());await minuut();A.ok(rek().positions.some(x=>x.market==='BTCUSD'));A.ok(!await staat(/sluiten: dicht door/));ok('in de challenge gaat er niets dicht voor het weekend');
 }

 if(DEEL==='swing'){
  await kies('funded');await p.selectOption('[data-vragen] select','swing');await W(300);await live();A.equal(await p.inputValue('[data-vragen] select'),'swing');await foto('w1-keuze');await start();const r=await tot(ronde,'ronde');A.deepEqual([r.soort,r.swing],['funded',true]);await minuut();
  const f=await filter();await koop('XAUUSD',.42*f);await koop('BTCUSD',.3*f);ok('Swing: zelfde risico als Standard');
  await nieuws(5);await minuut();A.deepEqual(await duw('XAUUSD'),[]);A.equal(rek().positions.length,2);ok('rond groot dollarnieuws blijft alles open en komt er geen goud bij');
  await nieuws(null);await vooruit(Date.UTC(2026,10,6,21,26)-nu());if(!rek().positions.some(x=>x.market==='BTCUSD')){delete prijs.BTCUSD;await koop('BTCUSD',.3*await filter())}const n0=rek().positions.length;await vooruit(Date.UTC(2026,10,6,21,33)-nu());await minuut();await W(1500);A.equal(rek().positions.length,n0);A.ok(!await staat(/sluiten: dicht door/));await live();const t=await bord();A.match(t,/Rekeningtype\s+Swing/);A.doesNotMatch(t,/Nu dicht/);await foto('w2-weekend');ok('vrijdag 16.30 uur New York blijft alles open');
  await p.reload();await p.waitForFunction(()=>typeof tvwRunLive==='function');await haak();await tot(()=>staat(/De sessie loopt weer/),'loopt weer');A.equal((await ronde()).swing,true);ok('na herladen is het nog steeds Swing');
 }

 if(DEEL==='slot'){
  const melding=(s,live=true)=>p.evaluate(async([s,l])=>{Object.assign(tvwLive.config,structuredClone(tvwGoedHaal),{rekening:{account:'5550001',fase:1,start:1e5},strategies:s.map(x=>({halen:tvwHaalPack,funded:tvwHoudPack,goud:tvwHaalGoud,plus:tvwPlusPack,dertien:tvwChalPack13})[x])});const t=await tvwReadTerminal();return tvwStartLive(false,l,t.binding).then(()=>'gestart',e=>e.message)},[s,live]);
  for(const x of [['halen','funded'],['halen','plus'],['funded','dertien']])A.match(await melding(x),/Vink alleen (Challenge halen|Funded houden|1\.3 Plus) aan/);ok('samen met een andere tactiek start hij niet');
  stuur({mode:'live',bind:'218-6-6-6-6'});await W(2500);for(const x of ['halen','funded','goud'])A.match(await melding([x]),/werkt alleen op een FTMO-rekening of een demo/);A.equal(await ronde(),null);
  const brug=await p.evaluate(async()=>{const t=await tvwReadTerminal(),nu=Date.now(),q=t.quotes.XAUUSD,uit=[];for(const g of [tvwGoedHaal,tvwGoedHoud])uit.push(await tvwBridge('session-start',{...g,id:crypto.randomUUID().replaceAll('-',''),account:t.account,binding:t.binding,end:nu+36e5}).then(()=>'gestart',e=>e.message));
   for(const strategy of [...tvwHaalParts,...tvwHoudParts])uit.push(await tvwBridge('order',{id:crypto.randomUUID().replaceAll('-',''),at:nu,expires:nu+3e5,market:'XAU/USD',side:'LONG',entry:q.ask,sl:q.ask-50,tp:q.ask+500,risk:.5,mode:'market',source:'handmatig',account:t.account,binding:t.binding,reference:q.time,reason:'proef',strategy,trigger:'proef',audit:{mode:'rules',decidedAt:nu,quoteAt:q.time,quoteSource:'MT5',direction:'LONG',market:'XAU/USD',conditions:['a','b','c','d']}}).then(()=>'geplaatst',e=>e.message));return uit});
  A.equal(brug.length,8);for(const x of brug)A.match(x,/(Challenge halen|Funded houden) werkt alleen op een demorekening/);A.equal(logEA('ORDER').length,0);ok('echt geld: pagina en brug weigeren de sessie en elke order');
  stuur({});await W(2500);A.equal(await melding(['funded'],false),'gestart');A.equal((await ronde()).soort,'funded');await p.click('[data-nav=overview]');await W(200);await p.click('[data-key=live]');await W(300);await p.click('button:has-text("Stop sessie")');await W(800);A.match(await melding(['halen'],false),/nog een ronde van Funded houden/);ok('een ronde van de andere keuze gaat voor');
  await p.evaluate(()=>document.querySelector('[data-nav=hulp]').click());await W(500);await p.click('[data-deel=controle] button');await p.waitForFunction(()=>!document.querySelector('[data-deel=controle] button').disabled&&document.querySelector('[data-deel=controle] table'),null,{timeout:40000});const c=(await p.$$eval('[data-deel=controle] tr',r=>r.map(x=>x.innerText.replace(/\s+/g,' ')))).join('\n');console.log(c);A.match(c,/Goed Tactiek Challenge halen is aangevinkt/);A.match(c,/Goed Ronde Funded, dag 1/);A.doesNotMatch(c,/undefined|NaN|null|Infinity/);ok('Controle kent de nieuwe tactieken');
 }

 if(DEEL==='scherm'){
  await live();await p.click('details.andere > summary');A.deepEqual(await p.evaluate(()=>[...document.querySelectorAll('[data-tactiek]')].filter(x=>x.checkVisibility()).map(x=>x.dataset.tactiek)),['halen','funded','1.3','plus','snel','rustig']);await p.click('[data-tactiek=rustig]');await W(400);A.ok(await p.isVisible('[data-tactiek=rustig]'));ok('onder Andere tactieken staan ze alle vier nog');
  await kies('halen');await p.reload();await p.waitForFunction(()=>typeof tvwLive==='object'&&!!tvwTerminal,null,{timeout:20000});A.deepEqual(await p.evaluate(()=>tvwLive.config.strategies),[await p.evaluate(()=>tvwHaalPack)]);await p.setViewportSize({width:390,height:844});await live();A.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await foto('s1-telefoon');ok('de keuze blijft bewaard en het past op een telefoon');
 }
 A.deepEqual(errs,[]);console.log(n+' controles goed');await b.close();
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
