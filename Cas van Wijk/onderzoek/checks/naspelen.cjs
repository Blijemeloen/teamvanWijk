// Naspelen (V27.49, V27.51): echte koersen door de complete kantoorpagina (tvwRunLive en alles daaronder) met een nagebootst MT5 en FTMO-kosten, daarna elke trade naast die van de testmotor.
// Vanuit onderzoek:  TVW_FLOW=<map met BTC_M5.csv> [TVW_NIEUWS=nieuws.json] node checks/naspelen.cjs <snel|plus|halen|funded|13|rust> <jaar> <starts per jaar> <welke starts, bv 0,2> [html-bestand]
// halen en funded (V27.53): FASE=1 of 2 is de fase waarmee halen begint. De test ernaast is die van plus: gelijk aan halen tot het doel van fase 1. Voor funded is er geen test, kijk dan met CONTROLE=1 of alles klopt met de regels.
// Bestanden: zie info/ronde106-praktijk.txt. Per start 10 tot 100 seconden. Begin 2023 (goud) en voor maart 2024 (BTC, 1.3, plus en rust) is de historie te kort: dan rekent het kantoor voorzichtig met half risico.
// ACC = saldo (100000), SCHUIF = seconden na het 5-minutenslot waarop het kantoor kijkt (-10), TOON=n verschillen, MATEN=1 andere groottes, ALLES=n alle trades, LOG=1 logboek, UURORDER=1 test met orders die een uur blijven staan.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const [,,TAC,JAAR,NST,WELK,HTML]=process.argv,O=process.cwd()+'/o2/',PROG=(process.env.TVW_PROG||process.cwd()+'/../kantoor/Programma')+'/',NIEUWS=process.env.TVW_NIEUWS;
const RONDE=['snel','plus','halen','funded'].includes(TAC); // tactieken met een eigen ronde in snel.js
const HR=36e5,DAY=864e5,MIN=6e4,ACC=+(process.env.ACC||100000);
const kosten=['1.45','.14','.5','6.5','hoog','1.7','8.3'];
const prak={...(NIEUWS?{nieuws:NIEUWS,half:false}:{}),dstop:3,eqb:true,lot:ACC,rond:.5,min:.25,poll:5};
const inst=TAC==='snel'?{r:1,r2:1,cap:4.5,ef:60,eg:.5,shCap:4.5/.7,wacht:2,idee:{max:2,strak:true},poging:{K:2,b:1.25}}:['plus','halen','funded'].includes(TAC)?{r:1.25,r2:1.25,cap:4.5,ef:60,eg:.5,shCap:4.5/.7,wacht:2,idee:{max:2,strak:true}}:TAC==='rust'?{r:1.28,shCap:8.23,aw:0,ef:60,eg:.5,wacht:2,ruim:{T:[{N:48,X:24,U:4,w:.7}],B:[{N:144,X:36,U:3,w:.5}]}}:{r:1,r2:.8,cap:4.5,ef:60,eg:.5,shCap:4.5/.7,wacht:2};
// 1. De test
const uit=execFileSync('node',['mini/firma.cjs',JSON.stringify({...inst,kijk:!process.env.UURORDER,starts:+NST,years:[+JAAR],trace:true,prak}),...kosten],{encoding:'utf8',maxBuffer:1e9,env:process.env});
const T=uit.split('\n').filter(l=>l.startsWith('{"t0"')).map(l=>JSON.parse(l));
// 2. Dezelfde koersen in UTC, met dezelfde kosten
process.argv=[process.argv[0],'x','{}'];
const {MK}=require(O+'mkt.cjs'),{U}=require(O+'stratG.cjs'),{usDST}=require(O+'praktijk.cjs');
const K=1.6,cost={XAUUSD:{sp:1.45e-4,com:.14e-4,sw:1.7e-4},BTCUSD:{sp:.5e-4,com:6.5e-4,sw:8.3e-4}};
const XH=MK.XAU.H(),XM=MK.XAU.M(),BH=MK.BTC5.H(),BM=MK.BTC5.M(),X5=new Map(require(O+'mt5.cjs').load('M5').map(b=>[b.t,b.c]));
const B5=new Map(fs.readFileSync(process.env.TVW_FLOW+'/BTC_M5.csv','latin1').trim().split('\n').map(l=>{const x=l.split(','),u=+x[0];return [u+(usDST(u+2*HR)?3:2)*HR,+x[4]]}));
const nws=NIEUWS?JSON.parse(fs.readFileSync(NIEUWS,'utf8')):[],laatst=nws.at(-1),nieuws=(a,b)=>{const L=[];if(!NIEUWS)return L;for(let s=a;s<b;s+=DAY){let v=s;while(v>laatst-DAY)v-=364*DAY;for(const n of nws)if(n>=v&&n<v+DAY)L.push(n-v+s)}return L};
const kort=(B,a,b)=>{const i=B.findIndex(x=>x.t>=a);let j=B.findIndex(x=>x.t>=b);if(j<0)j=B.length;return B.slice(Math.max(0,i),j)};
(async()=>{
 const html=fs.readFileSync(HTML||PROG+'Team-van-Wijk.html','utf8'),b=await chromium.launch(),tot=[];
 await Promise.all(WELK.split(',').map(async wi=>{
  const S=T[+wi],t0=S.t0,eind=t0+91*DAY,ctx=await b.newContext(),p=await ctx.newPage(),fout=[];p.on('pageerror',e=>fout.push(e.message));
  await ctx.route('**/*',r=>{const u=new URL(r.request().url());if(u.pathname==='/')return r.fulfill({contentType:'text/html; charset=utf-8',body:html});const f=PROG+path.basename(u.pathname);if(u.hostname==='127.0.0.1'&&/\.js$/.test(u.pathname)&&fs.existsSync(f))return r.fulfill({contentType:'text/javascript; charset=utf-8',body:fs.readFileSync(f)});return r.fulfill({status:500,contentType:'application/json',body:'{"error":"naspelen"}'})});
  await p.goto('http://127.0.0.1:18764/');await p.waitForFunction(()=>typeof tvwLive==='object'&&!!window.tvwSnel,null,{timeout:20000});await p.waitForTimeout(800);
  const rij=(B,m)=>B.map(x=>[U(x.t),x.o,x.h,x.l,x.c,Math.round(cost[m].sp*x.c*100)]);
  const D={fase:+(process.env.FASE||1),schuif:+(process.env.SCHUIF||-10)*1000,tac:TAC,ronde:RONDE,acc:ACC,cost,t0:U(t0),eind:U(eind),xh:rij(kort(XH,t0-420*DAY,eind),'XAUUSD'),xm:rij(kort(XM,t0-420*DAY,eind),'XAUUSD'),bh:rij(kort(BH,t0-140*DAY,eind),'BTCUSD'),bm:rij(kort(BM,t0-140*DAY,eind),'BTCUSD'),nieuws:nieuws(t0-DAY,eind+DAY).map(U),serv:[...Array(93)].map((_,i)=>[U(t0+i*DAY),Math.floor(t0/DAY)+i])};
  const vijf=(M,V)=>kort(M,t0,eind).map(m=>{const e=V.get(m.t+10*MIN);return [U(m.t),...[0,5,10].map(q=>{let x=V.get(m.t+q*MIN);if(x==null)x=q===10?m.c:null;else if(e)x*=m.c/e;return x}),m.o,m.h,m.l,m.c]});
  D.x5=vijf(XM,X5);D.b5=vijf(BM,B5);
  const R=await p.evaluate(async D=>{
   const HR=36e5,DAY=864e5,MIN=6e4,obj=B=>B.map(([t,o,h,l,c,sp])=>({t,o,h,l,c,sp})),XH=obj(D.xh),XM=obj(D.xm),BH=obj(D.bh),BM=obj(D.bm);
   let nu=D.t0+HR+2e4;Date.now=()=>nu;
   const W={bal:D.acc,pos:[],dicht:[],id:1000,uit:[],px:{},dag:'',dagGeld:0},bind='218-1-2-3-4',ct=m=>m==='XAUUSD'?100:1,cs=D.cost;
   const nl=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Amsterdam'}),spr=m=>W.px[m]*cs[m].sp,bied=p=>p.side==='LONG'?W.px[p.market]:W.px[p.market]+spr(p.market),winst=(p,x)=>(x-p.entry)*(p.side==='LONG'?1:-1)*p.volume*ct(p.market);
   const eq=()=>W.bal+W.pos.reduce((s,p)=>s+winst(p,bied(p))+p.swap,0),boek=g=>{W.bal+=g;W.dagGeld+=g};
   const naamTag=n=>/Azi/.test(n)?'A':/BTC/.test(n)?'B':'T',meld=(soort,p,x)=>W.uit.push([nu,soort,naamTag(p.strategy),x,p.volume*ct(p.market)/D.acc*100]);
   const sluit=(p,x,r)=>{const g=winst(p,x)+p.swap;boek(g);W.pos.splice(W.pos.indexOf(p),1);W.dicht.unshift({...p,exit:x,pnl:+(g-p.com).toFixed(2),closed:Math.floor(nu/1000)*1000,exitReason:r});W.dicht.length=Math.min(25,W.dicht.length);meld(r,p,x)};
   const tot=(B,tf,n)=>{let lo=0,hi=B.length;while(lo<hi){const m=(lo+hi)>>1;if(B[m].t+tf<=nu)lo=m+1;else hi=m}return B.slice(Math.max(0,lo-n),lo)};
   let kc={k:-1};const bars=()=>{const k=Math.floor(nu/9e5);if(kc.k!==k)kc={k,x:{H1:tot(XH,HR,125),M15:tot(XM,9e5,150)},b:{H1:tot(BH,HR,125),M15:tot(BM,9e5,150)}};return kc};
   const term=()=>{const e=eq(),k=bars(),q=(m,b)=>({bid:W.px[m],ask:W.px[m]+spr(m),time:nu,digits:2,contract:ct(m),bars:b});
    return {version:'2.0',at:nu,ready:true,reason:'',binding:bind,account:'5550001',accountServer:'FTMO-Demo',demo:true,connected:true,algo:true,allowLive:false,equity:e,currency:'USD',broker:'FTMO',open:W.pos.length,pending:0,positions:W.pos.map(p=>p.market),openIds:W.pos.map(p=>p.id),closed:W.dicht.map(x=>({position:x.id,pnl:x.pnl})),dayPnl:W.dagGeld+e-W.bal,dayStart:W.bal-W.dagGeld,maxRisk:2,dayLossLimitPct:3,hasDayLossSetting:true,quotes:{XAUUSD:q('XAUUSD',k.x),BTCUSD:q('BTCUSD',k.b)}}};
   const port=()=>({account:'5550001',currency:'USD',balance:W.bal,equity:eq(),at:nu,live:true,canClose:true,mode:'demo',binding:bind,liveBars:{},historyAt:nu,closed:W.dicht.map(x=>({...x})),positions:W.pos.map(p=>({...p,price:bied(p),pnl:winst(p,bied(p)),slMoney:winst(p,p.sl)}))});
   const orders=new Map(),teller={};const tel=k=>teller[k]=(teller[k]||0)+1;
   tvwRefresh=()=>{};tvwNext=()=>{};persist=async()=>true;tvwTakeSlot=async()=>true;
   tvwReadTerminal=async()=>{tvwTerminal=term();await tvwLearnClosed(tvwTerminal);return tvwTerminal};
   let gl=null,btcL=null;const sdag=()=>{let i=0;while(D.serv[i+1]&&nu>=D.serv[i+1][0])i++;return i};const echtS=tvwShadowCompute;let sc={};tvwShadowCompute=(g,b,t,rust)=>{let i=0;while(D.serv[i+1]&&t>=D.serv[i+1][0])i++;if(sc.i!==i||sc.r.ok===null)sc={i,r:echtS(g,b,t,rust)};return sc.r};tvwRequest=async url=>{
    if(url.startsWith('/tvw/portfolio'))return port();
    if(url.startsWith('/tvw/gold-history')){const m=nu%DAY/MIN;if(!gl||m>=115&&m<=140||D.tac!=='snel'&&gl.dag!==sdag())gl={dag:sdag(),...{H1:tot(XH,HR,7000),M15:tot(XM,9e5,28000),version:'2.23'}};return gl}
    if(url.startsWith('/tvw/btc-history')){if(D.tac==='snel')return {H1:[],M15:[]};const d=sdag();if(!btcL||btcL.d!==d)btcL={d,H1:tot(BH,HR,3000),M15:tot(BM,9e5,12000)};return btcL}
    if(url.startsWith('/tvw/calendar'))return D.nieuws.filter(t=>t>nu-DAY&&t<nu+7*DAY).map(t=>({title:'CPI m/m',country:'USD',impact:'High',date:new Date(t).toISOString()})).concat([{title:'Klein',country:'USD',impact:'Low',date:new Date(nu+DAY).toISOString()}]);
    throw Error('niet nagespeeld '+url)};
   tvwBridge=async(route,o)=>{
    if(route.startsWith('result/')||route.startsWith('modify-result/')||route.startsWith('close-result/'))return orders.get(route.split('/')[1])||{state:'unknown'};
    if(route==='session-start'||route==='session-stop'||route==='meter-instellen')return {};
    if(route==='session-verleng')return {stand:'loopt',end:nu+DAY};
    if(route==='order'){const t=term(),m=o.market.replace('/','');if(t.dayPnl-t.equity*o.risk/100<-t.dayStart*.03){tel('dagverlies');throw Error('Dagverlieslimiet')}
     if(!(o.side==='LONG'?o.sl<o.entry&&o.entry<o.tp:o.tp<o.entry&&o.entry<o.sl))throw Error('Stop en doel zijn ongeldig.');if(D.nieuws.some(n=>n>=nu-9e5&&n<=nu+18e5))throw Error('Nieuwsvenster');
     const L=o.side==='LONG',px=L?W.px[m]+spr(m):W.px[m],een=.01*ct(m)*Math.abs(px+(L?.1:-.1)-o.sl),lot=Math.floor(t.equity*o.risk/100/een+1e-9)/100;
     if(lot<.01){tel('te klein');orders.set(o.id,{state:'rejected',detail:'Kleinste lot is te groot'});return {id:o.id,state:'queued'}}
     const id=String(++W.id),e=px*(1+(L?2e-5:-2e-5)),com=lot*ct(m)*e*cs[m].com,p={id,ticket:id,market:m,side:o.side,volume:lot,opened:Math.floor(nu/1000)*1000,entry:e,sl:o.sl,tp:o.tp,swap:0,com,comment:'',strategy:o.strategy,origin:'live'};
     boek(-com);W.pos.push(p);orders.set(o.id,{state:'accepted',detail:'',position:id});W.uit.push([nu,'in',naamTag(p.strategy),e,p.volume*ct(m)/D.acc*100,'saldo '+W.bal.toFixed(0)+' vermogen '+eq().toFixed(0)+' risico '+o.risk+(D.tac==='snel'?'':' filter '+tvwShadowFactor)+' '+(o.audit?.conditions||[]).filter(c=>/Lotgrootte|Rem actief/.test(c)).join(' | ')]);return {id:o.id,state:'queued'}}
    if(route==='modify-stop'){const p=W.pos.find(p=>p.id===o.id),d=p?.side==='SHORT'?-1:1;if(!p||!(d*(o.sl-p.sl)>0)||!(d*(bied(p)-o.sl)>0)){tel('stop geweigerd');throw Error('De nieuwe stop ligt voorbij de huidige koers.')}p.sl=o.sl;const id='m'+Math.random();orders.set(id,{state:'done',detail:''});return {id,state:'queued'}}
    if(route==='close-position'){const p=W.pos.find(p=>p.id===o.id);if(!p)throw Error('weg');sluit(p,bied(p),'dicht');const id='c'+Math.random();orders.set(id,{state:'closed',detail:''});return {id,state:'queued'}}
    throw Error('niet nagespeeld '+route)};
   // start zoals een gebruiker: alles goed zetten en starten
   const X5=new Map(D.x5.map(r=>[r[0],r])),B5=new Map(D.b5.map(r=>[r[0],r]));
   const voor=(M,B)=>{const l=B.filter(b=>b.t<nu).at(-1);W.px[M]=l.c};voor('XAUUSD',XM.filter(b=>b.t+9e5<=nu));voor('BTCUSD',BM.filter(b=>b.t+9e5<=nu));
   Object.assign(tvwLive,{config:structuredClone(D.tac==='halen'?tvwGoedHaal:D.tac==='funded'?tvwGoedHoud:D.tac==='snel'?tvwGoedSnel:D.tac==='plus'?tvwGoedPlus:D.tac==='rust'?tvwGoedRust:tvwGoed13),session:null});W.dag=nl.format(nu);tvwLearning=[];tvwPortfolio=null;tvwCalendar={at:0,events:[]};tvwGoldLong=null;tvwManaged.clear();
   if(['halen','funded'].includes(D.tac))tvwLive.config.rekening={account:'5550001',fase:D.fase,start:D.acc};
   if(!D.ronde){tvwFundedProfile={...tvwFundedProfile,program:'ftmo-2',stage:'phase1',start:D.acc}}
   const echt=tvwRunLive;tvwRunLive=async()=>{};await tvwStartLive(false,false,bind);tvwRunLive=echt;const s=tvwLive.session;if(!s)throw Error('niet gestart');
   let sd=0,n=0;const F={fase:1,log:[],uit:'tijd'};const t1=performance.now(),log=[];
   for(let T=D.t0+HR+(D.tac==='snel'?0:0);T<D.eind;T+=5*MIN){
    // nieuwe serverdag: rente
    while(D.serv[sd+1]&&T-5*MIN>=D.serv[sd+1][0]){const c=D.serv[sd][1],nd=[1,1,3,1,1,0,0][(c+3)%7];sd++;for(const p of W.pos)p.swap-=p.volume*ct(p.market)*W.px[p.market]*(p.side==='LONG'?cs[p.market].sw:.00005)*(p.market==='XAUUSD'?nd:1)}
    if(nl.format(T)!==W.dag){W.dag=nl.format(T);W.dagGeld=0}
    const kw=Math.floor((T-1)/9e5)*9e5,q=Math.round((T-kw)/(5*MIN))-1;let iets=false;nu=T%DAY===2*HR?T+2e4:T+D.schuif;
    for(const [m,V] of [['XAUUSD',X5],['BTCUSD',B5]]){const r=V.get(kw);if(!r)continue;const [,a,bb,c,o,h,l]=r,x=[a,bb,c][q];if(x==null)continue;iets=true;W.px[m]=x;const sp=x*cs[m].sp;
     for(const p of W.pos.filter(p=>p.market===m)){const L=p.side==='LONG',lo=q===2?l:x,hi=q===2?h:x;
      if(L?lo<=p.sl:hi+sp>=p.sl)sluit(p,L?Math.min(p.sl,o)*(1-6e-5):Math.max(p.sl,o+sp)*(1+6e-5),'stop');else if(q===2&&p.opened<kw&&(L?h>p.tp:l+sp<p.tp))sluit(p,p.tp,'tp')}}
    if(!iets)continue;n++;
    await tvwRunLive(s);if(!s.active){log.push('sessie gestopt: '+s.log[0].line);break}
    const r=tvwSnelRondes?.['5550001']?.ronde;if(D.ronde&&['gehaald','kwijt','tijd'].includes(r?.status))break;if(!D.ronde){const st=tvwFundedProfile.start,e=eq();if(F.fase===1&&tvwFundGoalHit&&!W.pos.length&&!F.tot){F.klaar=nu;F.tot=D.serv.find(x=>x[0]>nu)[0]+2*DAY+HR;F.log.push([nu,'Doel fase 1, vermogen '+e.toFixed(2)])}
     if(F.tot&&F.fase===1&&nu>=F.tot){F.fase=2;tvwFundedProfile={...tvwFundedProfile,stage:'phase2',start:W.bal};F.log.push([nu,'Fase 2 begint met '+W.bal.toFixed(2)])}
     else if(F.fase===2&&tvwFundGoalHit&&!W.pos.length&&nu>F.tot+HR){F.log.push([nu,'Doel fase 2, vermogen '+e.toFixed(2)]);F.uit='gehaald';break}
     if(e<=.9*st||W.dagGeld+e-W.bal<=-.05*(W.bal-W.dagGeld)){F.log.push([nu,'Rekening kwijt, vermogen '+e.toFixed(2)]);F.uit='kwijt';break}}
   }
   const r=tvwSnelRondes?.['5550001']?.ronde;
   const stil=[];if(D.tac==='funded'){const open=new Map();for(const [t,soort,tag,px] of W.uit){const m=tag==='B'?'BTCUSD':'XAUUSD',nee=tvwSnel.dicht(m,t,{at:t,events:D.nieuws.map(time=>({time,country:'USD',title:'CPI m/m'}))});if(nee&&soort!=='dicht')stil.push([new Date(t).toISOString().slice(0,16),soort,tag,nee])}}
   return {stil,risico:W.uit.filter(x=>x[1]==='in').map(x=>[x[2],x[5]]),ms:Math.round(performance.now()-t1),n,uit:W.uit,teller,log,ronde:D.ronde?r.log.map(x=>[x.at,x.tekst]).reverse():F.log,status:D.ronde?(r.status==='loopt'||r.status==='wacht'||r.status==='sluit'?'tijd':r.status):F.uit,fase1:D.ronde?r.log.map(x=>x).reverse().find(x=>/Doel van fase 1|verloren/.test(x.tekst))?.at:F.log[0]?.[0],eq:eq(),regels:s.log.filter(x=>!/geen bevestigde setup|Wacht/.test(x.line)).slice(0,60).map(x=>new Date(x.at).toISOString().slice(0,16)+' '+(x.n||1)+'x '+x.line)};
  },D);
  tot.push({wi,t0,test:S,R,fout});await ctx.close();
 }));
 await b.close();const SOM=[];
 for(const {wi,t0,test,R,fout} of tot.sort((a,b)=>a.wi-b.wi)){
  // tijden van de test staan in servertijd, begin van de kwartierkaars
  const E=test.events.map(e=>({f:e[0],t:U(e[1]),s:e[2],tag:e[3],px:e[4],u:e[5]})),A=E.filter(e=>e.s==='in'),P=R.uit.map(e=>({t:e[0],s:e[1],tag:e[2],px:e[3],u:e[4],x:e[5]})),B=P.filter(e=>e.s==='in').map(x=>({...x}));
  const wissel=E.find((e,i)=>i&&e.f!==E[i-1].f)||null,eindT=wissel?E.filter(e=>e.t<wissel.t).at(-1).t:/max|dag/.test(test.why||'')&&TAC!=='snel'?E.at(-1).t:test.ok?E.at(-1).t:9e15,tot2=Math.min(eindT,R.fase1||9e15);
  const maten=[];let zelfde=0,dp=0,du=0,anders=[];const Ak=A.filter(a=>a.t<tot2),Bk=B.filter(x=>x.t<tot2+15*MIN);for(const a of A){const i=B.findIndex(x=>!x.m&&x.tag===a.tag&&x.t>a.t&&x.t<=a.t+15*MIN+3e4+(a.tag==='A'?5*MIN:0));if(i<0){anders.push(['alleen test',new Date(a.t).toISOString().slice(0,16),a.tag,+a.px.toFixed(2),+(a.u).toFixed(4)]);continue}const x=B[i];x.m=1;if(a.t>=tot2)continue;zelfde++;dp=Math.max(dp,Math.abs(x.px/a.px-1)*1e4);if(Math.abs(x.u/a.u-1)>.12){du++;maten.push([new Date(x.t).toISOString().slice(0,16),x.tag,'kantoor',x.u.toFixed(4),'test',a.u.toFixed(4),'verhouding',(x.u/a.u).toFixed(2),x.x||''].join(' '))}}
  for(const x of B)if(!x.m)anders.push(['alleen kantoor',new Date(x.t).toISOString().slice(0,16),x.tag,+x.px.toFixed(2),+x.u.toFixed(4)]);
  SOM.push([TAC,JAAR,new Date(t0).toISOString().slice(0,10),test.ok?'gehaald':test.why,R.status,Ak.length,Bk.length,zelfde,du]);console.log('\nstart',new Date(t0).toISOString().slice(0,10),'| test',test.ok?'gehaald':test.why,'| kantoor',R.status||'','| tot de eerste fasewissel ('+Math.round((Math.min(tot2,U(t0)+90*DAY)-U(t0))/DAY)+' dagen): trades test',Ak.length,'kantoor',Bk.length,'zelfde',zelfde,'| grootste prijsverschil',dp.toFixed(2),'bp | andere grootte',du,'|',(R.ms/1000).toFixed(0)+'s',R.n,'stappen',JSON.stringify(R.teller),fout.slice(0,2),R.log);
  for(const [at,x] of R.ronde)console.log('  ',new Date(at).toISOString().slice(0,16),x);
  const ph=[];let vorig=null;for(const e of E){if(vorig&&e.f!==vorig.f)ph.push('van doel '+vorig.f+' naar '+e.f+' op '+new Date(e.t).toISOString().slice(0,16));vorig=e}console.log('   test:',ph.join(' · '),'· laatste',new Date(E.at(-1).t).toISOString().slice(0,16));
  if(process.env.ALLES){const L=[...E.filter(e=>e.s!=='cap').map(e=>[e.t,'test   ',e.s,e.tag,e.px.toFixed(2),e.u?.toFixed(4)||'']),...P.map(e=>[e.t,'kantoor',e.s,e.tag,e.px.toFixed(2),e.u?.toFixed(4)||'',(e.x||'').slice(0,60)])].sort((a,b)=>a[0]-b[0]);for(const x of L.slice(0,+process.env.ALLES))console.log('    ',new Date(x[0]).toISOString().slice(5,16),x.slice(1).join(' '))}
  if(process.env.MATEN)for(const m of maten)console.log('     maat',m);
  anders.sort((a,b)=>a[1]<b[1]?-1:1);for(const x of anders.slice(0,+(process.env.TOON||0)))console.log('    ',x.join(' '));if(process.env.LOG)console.log(R.regels.join('\n'));
 }
 if(process.env.CONTROLE)for(const {wi,R} of tot){const w={T:.875,A:1,B:.625},rem=s=>{const d=(1-s/ACC)*100;return d>6?.1:d>4?.25:d>2?.4:d>.5?.7:1},k=TAC==='funded'?.48:1;let mis=0,n=0,met=0;
  for(const [tag,x] of R.risico){const [,s,f]=x.match(/^saldo (\d+) .*filter ([\d.]+)/),wil=Math.min(.9,k*w[tag]*f*(TAC==='halen'&&process.env.FASE==='2'?1:rem(+s))),v=+(x.match(/de tactiek wilde ([\d,]+)%/)||[])[1]?.replace(',','.');n++;if(rem(+s)<1)met++;if(!(v<=wil+.0051))mis++;else if(Math.abs(v-wil)>.0051)R.minder=(R.minder||0)+1}
  console.log('CONTROLE start',wi,TAC,'fase',process.env.FASE||1,'| orders',n,'| onder de start',met,'| te groot',mis,'| kleiner door de grens per idee',R.minder||0,'| in verboden tijd',R.stil.length,JSON.stringify(R.stil.slice(0,4)),'| vermogen',Math.round(R.eq))}
 for(const x of SOM)console.log('SOM',x.join(' '));
})().catch(e=>{console.error(e);process.exit(1)});
