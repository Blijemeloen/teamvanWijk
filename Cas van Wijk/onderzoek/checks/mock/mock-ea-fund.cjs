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
const positions=RUST?[{id:'91001',ticket:'91001',market:'XAUUSD',side:'LONG',volume:.1,opened:Math.floor((NOWH-30*HR)/1000),entry:+(xPrice-30).toFixed(2),sl:+(low24-40).toFixed(2),tp:+(hi48+500).toFixed(2),pref:'c1d2e3f4a5b6',strategy:'Rustige trend goud: 48-uurs uitbraak met ruime stop (long)'},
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
const mk={XAUUSD:{last:xPrice,sp:.25,dg:2},BTCUSD:{last:bPrice,sp:25,dg:2}};
// Storingen naspelen: een test schrijft stuur.json in de TvW-map, bijvoorbeeld {"bind":"218-9-9-9-9","equity":10000,"uit":true}.
const stuur=()=>{try{return JSON.parse(fs.readFileSync(path.join(root,'stuur.json'),'utf8'))}catch{return {}}};
// Lots zoals MakeOrder in de EA: risico van het kleinste lot vanaf de koers + 10 punten, daarna naar beneden afronden.
function lots(o,eq,fx){const m=o[4],k=mk[m],pt=.01,px=o[5]==='LONG'?k.last+k.sp+10*pt:k.last-10*pt,een=.01*(m==='XAUUSD'?100:1)*Math.abs(px-+o[8])*fx;return Math.floor(eq*+o[10]/100/een+1e-9)/100}
function tick(){
  const now=Math.floor(Date.now()/1000),s=stuur(),bind=s.bind||BIND,acc=s.acc||ACC,eq=s.equity||100000,cur=s.currency||'USD',soort=s.mode||'demo';
  if(s.uit)return;
  const lines=Object.entries(mk).map(([m,x])=>['Q',m,x.last,+(x.last+x.sp).toFixed(x.dg),x.dg,m==='XAUUSD'?100:1,now].join(';'));
  for(const p of positions)lines.push(['P',p.market,p.id].join(';'));
  for(const [m,v] of Object.entries(s.quotes||{}))lines.push(['Q',m,v,v,5,100000,now].join(';'));
  W('status.txt',['2.0',now,acc,soort,eq,cur,1,1,soort==='live'?1:0,positions.length,0,s.dagPnl||0,'FTMO',s.maxRisk||2,5,'FTMO-Demo',bind,eq].join(';')+'\r\n'+lines.join('\r\n')+'\r\n');
  const rows=positions.map(p=>{const price=mk[p.market].last,ct=p.market==='XAUUSD'?100:1;return ['P',p.id,p.ticket,p.market,p.side,p.volume,p.opened,p.entry,price,p.sl,p.tp,((price-p.entry)*p.volume*ct).toFixed(2),0,'TvW '+p.pref,((p.sl-p.entry)*p.volume*ct).toFixed(2),''].join(';')});
  if(!s.geenPortfolio)W('portfolio.txt',['1',now,acc,cur,eq,eq,1,'close1',soort,bind].join(';')+'\r\n'+rows.join('\r\n')+'\r\n');
  for(const dir of ['orders','modify-orders','close-orders']){const d=path.join(root,dir);if(!fs.existsSync(d))continue;
   for(const f of fs.readdirSync(d)){if(f.includes('.tmp'))continue;const text=fs.readFileSync(path.join(d,f),'utf8').trim();fs.unlinkSync(path.join(d,f));const x=text.split(';');
    if(dir==='orders'){const v=lots(x,eq,s.fx||1);log('ORDER',text,'lots='+v);W(path.join('results',x[0]+'.res'),s.weiger||v<.01?'rejected;'+(s.weiger||'Kleinste lot is te groot'):'accepted;Nagebootst geplaatst '+v+' lot;92000')}
    if(dir==='modify-orders'){log('MODIFY',text);const p=positions.find(p=>p.id===x[4]);const sl=+x[8];const ok=p&&sl>p.sl&&sl<mk[p.market].last;if(ok)p.sl=sl;
     W(path.join('modify-results',x[0]+'.res'),(ok?'done;Stop verplaatst naar '+sl:'rejected;Nagebootste weigering')+';'+x[4])}
    if(dir==='close-orders'){log('CLOSE',text);W(path.join('close-results',x[0]+'.res'),'closed;Nagebootst gesloten;'+x[4])}}}
}
tick();setInterval(tick,1000);log('klaar');
