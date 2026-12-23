// Nagebootste TeamVanWijk 2.21 voor de funded-portefeuille (V27.34): XAUUSD + BTCUSD met echte MT5-koersen,
// verschoven met hele weken zodat weekdag en uur gelijk blijven. Schrijft ook candles\XAUUSD-lang.txt.
'use strict';
const fs=require('fs'),path=require('path');
const O2=require('path').join(__dirname,'..','..','o2')+'/';
const {load}=require(O2+'mt5.cjs'),{U}=require(O2+'stratG.cjs'),{MK}=require(O2+'mkt.cjs');
const root=path.join(process.argv[2],'MetaQuotes','Terminal','Common','Files','TvW');
const HR=36e5,WK=7*864e5,ACC='5550001',BIND='218-1-2-3-4',NOW0=Math.floor(Date.now()/HR)*HR;
const log=(...a)=>fs.appendFileSync(path.join(__dirname,'mock-ea-fund.log'),new Date().toISOString()+' '+a.join(' ')+'\n');fs.writeFileSync(path.join(__dirname,'mock-ea-fund.log'),'');
const TREND='Funded goud-trend: 48-uurs uitbraak (long)',BTCN='Funded BTC-trend: 96-uurs uitbraak (long)';
const AT=+process.env.TVW_FAKE_NOW,NOWH=Math.floor(AT/HR)*HR; // geen verschuiving: de klok staat op een echte historische werkdag
const XH=load('H1').map(b=>({...b,t:U(b.t)})),XM=load('M15').map(b=>({...b,t:U(b.t)}));
const xh=XH.filter(b=>b.t+HR<=NOWH),xm=XM.filter(b=>b.t+9e5<=Math.floor(AT/9e5)*9e5);
const bh=MK.BTC5.H().filter(b=>b.t>Date.UTC(2023,0,1)&&b.t+HR<=NOWH);
const hi48=Math.max(...xh.slice(-48).map(b=>b.h)),xPrice=XM.find(b=>b.t>=NOWH).o,bPrice=+(bh.at(-1).c).toFixed(2);
const low24=Math.min(...xh.slice(-24).map(b=>b.l));
// Open trend-eenheid goud met een stop ruim onder het 24-uurs laagste punt -> stopverzoek verwacht.
const RUST=process.env.TACTIEK==='rustig',b36=Math.min(...bh.slice(-36).map(b=>b.l)),atrB=bh.slice(-48).reduce((s,b)=>s+b.h-b.l,0)/48;
// TACTIEK=snel of plus: een rekening die echt meedoet. Een order wordt een positie, een stop gaat af op de koers, het saldo telt mee en gesloten trades komen in trade-history.txt.
// De koers volgt de M15-koers van de testklok, of prijs in stuur.json. Springt de klok (TVW_SPRONG), dan komen de candles van dat moment.
const SNEL=['snel','plus'].includes(process.env.TACTIEK),rek={bal:100000,id:93000,dicht:[],kwart:0};
const positions=SNEL?[]:RUST?[{id:'91001',ticket:'91001',market:'XAUUSD',side:'LONG',volume:.1,opened:Math.floor((NOWH-30*HR)/1000),entry:+(xPrice-30).toFixed(2),sl:+(low24-40).toFixed(2),tp:+(hi48+500).toFixed(2),pref:'c1d2e3f4a5b6',strategy:'Rustige trend goud: 48-uurs uitbraak met ruime stop (long)'},
 {id:'91002',ticket:'91002',market:'BTCUSD',side:'LONG',volume:.1,opened:Math.floor((NOWH-40*HR)/1000),entry:+(bPrice-1.5*atrB).toFixed(2),sl:+(b36-900).toFixed(2),tp:+(bPrice+60*atrB).toFixed(2),pref:'d1e2f3a4b5c6',strategy:'Rustige trend BTC: 144-uurs uitbraak met ruime stop (long)'}]:
 [{id:'91001',ticket:'91001',market:'XAUUSD',side:'LONG',volume:1,opened:Math.floor((NOWH-30*HR)/1000),entry:+(xPrice-30).toFixed(2),sl:+(low24-40).toFixed(2),tp:+(hi48+500).toFixed(2),pref:'c1d2e3f4a5b6',strategy:TREND}];
fs.writeFileSync(path.join(__dirname,'mock-ea-fund.json'),JSON.stringify({hi48,xPrice,low24,bPrice,b36,atrB,xLast:new Date(xh.at(-1).t).toISOString(),xm:new Date(xm.at(-1).t).toISOString(),positions},null,1));
const W=(rel,text)=>{const f=path.join(root,rel);fs.mkdirSync(path.dirname(f),{recursive:true});const tmp=f+'.tmp'+process.pid;fs.writeFileSync(tmp,text);fs.renameSync(tmp,f)};
for(const p of positions)W(path.join('trade-reasons',ACC+'-'+p.pref+'.json'),JSON.stringify({reason:'test',strategy:p.strategy,trigger:'test',plan:null,audit:null,origin:'live',at:p.opened*1000}));
const row=(f,b)=>[f,b.t/1000,b.o,b.h,b.l,b.c,100].join(';');
W('candles/XAUUSD.txt',[...xm.slice(-150).map(b=>row('M15',b)),...xh.slice(-125).map(b=>row('H1',b))].join('\r\n')+'\r\n');
W('candles/BTCUSD.txt',bh.slice(-125).map(b=>row('H1',b)).join('\r\n')+'\r\n');
W('candles/XAUUSD-lang.txt',['L;2.23;7200;ny7',...xh.slice(-7000).map(b=>[ 'H1',b.t/1000,b.o,b.h,b.l,b.c,b.sp].join(';')),...xm.slice(-28000).map(b=>['M15',b.t/1000,b.o,b.h,b.l,b.c,b.sp].join(';'))].join('\r\n')+'\r\n');
// EA 2.23: lange BTC-historie in UTC met spread (voor de 1.2-filter).
const BHU=MK.BTC5.H().filter(b=>b.t>Date.UTC(2023,0,1)).map(b=>({...b,t:U(b.t)})).filter(b=>b.t+HR<=NOWH),BMU=MK.BTC5.M().map(b=>({...b,t:U(b.t)})).filter(b=>b.t+9e5<=Math.floor(AT/9e5)*9e5);
W('candles/BTCUSD-lang.txt',['L;2.23;7200;ny7',...BHU.slice(-3000).map(b=>['H1',b.t/1000,b.o,b.h,b.l,b.c,b.sp].join(';')),...BMU.slice(-12000).map(b=>['M15',b.t/1000,b.o,b.h,b.l,b.c,b.sp].join(';'))].join('\r\n')+'\r\n');
// Alle candlebestanden van dit moment, met de tijden in UTC zoals de EA ze schrijft.
const XU={H1:XH,M15:XM},BU=SNEL&&{H1:MK.BTC5.H().filter(b=>b.t>Date.UTC(2023,0,1)).map(b=>({...b,t:U(b.t)})),M15:MK.BTC5.M().map(b=>({...b,t:U(b.t)}))};
function candles(now){
  const tot=(B,tf)=>B.filter(b=>b.t+(tf==='H1'?HR:9e5)<=now),lang=(tf,b)=>[tf,b.t/1000,b.o,b.h,b.l,b.c,b.sp].join(';');
  for(const [m,B] of [['XAUUSD',XU],['BTCUSD',BU]]){const h=tot(B.H1,'H1'),q=tot(B.M15,'M15');
   W('candles/'+m+'.txt',[...q.slice(-150).map(b=>row('M15',b)),...h.slice(-125).map(b=>row('H1',b))].join('\r\n')+'\r\n');
   W('candles/'+m+'-lang.txt',['L;2.23;7200;ny7',...h.slice(m==='XAUUSD'?-7000:-3000).map(b=>lang('H1',b)),...q.slice(m==='XAUUSD'?-28000:-12000).map(b=>lang('M15',b))].join('\r\n')+'\r\n');
   mk[m].echt=(B.M15.find(b=>b.t>=Math.floor(now/9e5)*9e5)||B.M15.at(-1)).o}
}
const dagNL=t=>new Date(t).toLocaleDateString('sv-SE',{timeZone:'Europe/Amsterdam'}),som=(q,f)=>q.reduce((s,x)=>s+f(x),0);
const ct=m=>m==='XAUUSD'?100:1,prijsUit=p=>p.side==='LONG'?mk[p.market].last:mk[p.market].last+mk[p.market].sp,winst=(p,x)=>(x-p.entry)*(p.side==='LONG'?1:-1)*p.volume*ct(p.market);
function sluit(p,exit,reden){const pnl=+winst(p,exit).toFixed(2);rek.bal=+(rek.bal+pnl).toFixed(2);rek.dicht.unshift({...p,exit,pnl,closed:Math.floor(Date.now()/1000),reden});positions.splice(positions.indexOf(p),1);log('DICHT',p.id,p.market,pnl,reden)}
// Een ronde van de rekening: koers, stops en saldo. Geeft vermogen en dagresultaat terug zoals de EA: gesloten sinds middernacht in Nederland plus open.
function rekening(s,now){
  const kwart=Math.floor(now/9e5);if(kwart!==rek.kwart){rek.kwart=kwart;candles(now)}
  for(const m in mk)mk[m].last=s.prijs?.[m]??mk[m].echt;
  if(s.saldo&&s.saldo!==rek.gezet)rek.bal=rek.gezet=s.saldo;
  for(const p of [...positions]){const x=prijsUit(p),d=p.side==='LONG'?1:-1;if(d*(x-p.sl)<=0)sluit(p,x,'Stop-loss');else if(d*(x-p.tp)>=0)sluit(p,p.tp,'Take-profit')}
  const eq=+(rek.bal+som(positions,p=>winst(p,prijsUit(p)))).toFixed(2),dag=+(eq-rek.bal+som(rek.dicht.filter(x=>dagNL(x.closed*1000)===dagNL(now)),x=>x.pnl)).toFixed(2);
  if(!s.geenHistorie)W('trade-history.txt',['1',Math.floor(now/1000),s.acc||ACC].join(';')+'\r\n'+rek.dicht.slice(0,25).map(x=>['C',x.id,x.id+'9',x.market,x.side,x.volume,x.opened,x.closed,x.entry,x.exit,x.pnl,'TvW '+x.pref,x.reden].join(';')).join('\r\n')+'\r\n');
  W('rekening.json',JSON.stringify({at:now,bal:rek.bal,eq,dag,positions,dicht:rek.dicht,koers:{XAUUSD:mk.XAUUSD.last,BTCUSD:mk.BTCUSD.last}}));
  return {eq,dag};
}
const mk={XAUUSD:{last:xPrice,sp:.25,dg:2},BTCUSD:{last:bPrice,sp:25,dg:2}};
// Storingen naspelen: een test schrijft stuur.json in de TvW-map, bijvoorbeeld {"bind":"218-9-9-9-9","equity":10000,"uit":true}.
const stuur=()=>{try{return JSON.parse(fs.readFileSync(path.join(root,'stuur.json'),'utf8'))}catch{return {}}};
// Lots zoals MakeOrder in de EA: risico van het kleinste lot vanaf de koers + 10 punten, daarna naar beneden afronden.
function lots(o,eq,fx){const m=o[4],k=mk[m],pt=.01,px=o[5]==='LONG'?k.last+k.sp+10*pt:k.last-10*pt,een=.01*(m==='XAUUSD'?100:1)*Math.abs(px-+o[8])*fx;return Math.floor(eq*+o[10]/100/een+1e-9)/100}
function tick(){
  const now=Math.floor(Date.now()/1000),s=stuur(),bind=s.bind||BIND,acc=s.acc||ACC,mijn=SNEL?rekening(s,Date.now()):null,eq=mijn?mijn.eq:s.equity||100000,bal=mijn?rek.bal:eq,cur=s.currency||'USD',soort=s.mode||'demo';
  if(s.uit)return;
  const lines=Object.entries(mk).map(([m,x])=>['Q',m,x.last,+(x.last+x.sp).toFixed(x.dg),x.dg,m==='XAUUSD'?100:1,now].join(';'));
  for(const p of positions)lines.push(['P',p.market,p.id].join(';'));
  if(SNEL)for(const x of rek.dicht)lines.push(['C',x.id,x.pnl].join(';')); // gesloten trades, zoals de EA: hiervan leert het kantoor
  for(const [m,v] of Object.entries(s.quotes||{}))lines.push(['Q',m,v,v,5,100000,now].join(';'));
  W('status.txt',['2.0',now,acc,soort,eq,cur,1,1,soort==='live'?1:0,positions.length,0,mijn?mijn.dag:s.dagPnl||0,'FTMO',s.maxRisk||2,5,'FTMO-Demo',bind,mijn?+(eq-mijn.dag).toFixed(2):eq].join(';')+'\r\n'+lines.join('\r\n')+'\r\n');
  const rows=positions.map(p=>{const price=prijsUit(p);return ['P',p.id,p.ticket,p.market,p.side,p.volume,p.opened,p.entry,price,p.sl,p.tp,winst(p,price).toFixed(2),0,'TvW '+p.pref,winst(p,p.sl).toFixed(2),''].join(';')});
  if(!s.geenPortfolio)W('portfolio.txt',['1',now,acc,cur,bal,eq,1,'close1',soort,bind].join(';')+'\r\n'+rows.join('\r\n')+'\r\n');
  for(const dir of ['orders','modify-orders','close-orders']){const d=path.join(root,dir);if(!fs.existsSync(d))continue;
   for(const f of fs.readdirSync(d)){if(f.includes('.tmp'))continue;const text=fs.readFileSync(path.join(d,f),'utf8').trim();fs.unlinkSync(path.join(d,f));const x=text.split(';');
    if(dir==='orders'){const v=lots(x,eq,s.fx||1);log('ORDER',text,'lots='+v);if(SNEL&&v>=.01&&!s.weiger){const id=String(++rek.id),k=mk[x[4]];positions.push({id,ticket:id,market:x[4],side:x[5],volume:v,opened:now,entry:+(x[5]==='LONG'?k.last+k.sp:k.last).toFixed(2),sl:+x[8],tp:+x[9],pref:x[0].slice(0,12)})}W(path.join('results',x[0]+'.res'),s.weiger||v<.01?'rejected;'+(s.weiger||'Kleinste lot is te groot'):'accepted;Nagebootst geplaatst '+v+' lot;'+(SNEL?rek.id:92000))}
    if(dir==='modify-orders'){log('MODIFY',text);const p=positions.find(p=>p.id===x[4]);const sl=+x[8],d=p?.side==='SHORT'?-1:1;const ok=p&&d*(sl-p.sl)>0&&d*(prijsUit(p)-sl)>0;if(ok)p.sl=sl;
     W(path.join('modify-results',x[0]+'.res'),(ok?'done;Stop verplaatst naar '+sl:'rejected;Nagebootste weigering')+';'+x[4])}
    if(dir==='close-orders'){log('CLOSE',text);const p=SNEL&&positions.find(p=>p.id===x[4]);if(p&&!s.weigerSluit)sluit(p,prijsUit(p),'Via kantoor');W(path.join('close-results',x[0]+'.res'),(SNEL&&s.weigerSluit?'rejected;Nagebootste weigering;':'closed;Nagebootst gesloten;')+x[4])}}}
}
tick();setInterval(tick,1000);log('klaar');
