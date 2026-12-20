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
const positions=[{id:'91001',ticket:'91001',market:'XAUUSD',side:'LONG',volume:1,opened:Math.floor((NOWH-30*HR)/1000),entry:+(xPrice-30).toFixed(2),sl:+(low24-40).toFixed(2),tp:+(hi48+500).toFixed(2),pref:'c1d2e3f4a5b6',strategy:TREND}];
fs.writeFileSync(path.join(__dirname,'mock-ea-fund.json'),JSON.stringify({hi48,xPrice,low24,bPrice,xLast:new Date(xh.at(-1).t).toISOString(),xm:new Date(xm.at(-1).t).toISOString(),positions},null,1));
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
function tick(){
  const now=Math.floor(Date.now()/1000);
  const lines=Object.entries(mk).map(([m,x])=>['Q',m,x.last,+(x.last+x.sp).toFixed(x.dg),x.dg,m==='XAUUSD'?100:1,now].join(';'));
  for(const p of positions)lines.push(['P',p.market,p.id].join(';'));
  W('status.txt',['2.0',now,ACC,'demo',100000,'USD',1,1,0,positions.length,0,0,'FTMO',2,5,'FTMO-Demo',BIND,100000].join(';')+'\r\n'+lines.join('\r\n')+'\r\n');
  const rows=positions.map(p=>{const price=mk[p.market].last;return ['P',p.id,p.ticket,p.market,p.side,p.volume,p.opened,p.entry,price,p.sl,p.tp,((price-p.entry)*p.volume*100).toFixed(2),0,'TvW '+p.pref,((p.sl-p.entry)*p.volume*100).toFixed(2),''].join(';')});
  W('portfolio.txt',['1',now,ACC,'USD',100000,100000,1,'close1','demo',BIND].join(';')+'\r\n'+rows.join('\r\n')+'\r\n');
  for(const dir of ['orders','modify-orders','close-orders']){const d=path.join(root,dir);if(!fs.existsSync(d))continue;
   for(const f of fs.readdirSync(d)){if(f.includes('.tmp'))continue;const text=fs.readFileSync(path.join(d,f),'utf8').trim();fs.unlinkSync(path.join(d,f));const x=text.split(';');
    if(dir==='orders'){log('ORDER',text);W(path.join('results',x[0]+'.res'),'accepted;Nagebootst geplaatst;92000')}
    if(dir==='modify-orders'){log('MODIFY',text);const p=positions.find(p=>p.id===x[4]);const sl=+x[8];const ok=p&&sl>p.sl&&sl<mk[p.market].last;if(ok)p.sl=sl;
     W(path.join('modify-results',x[0]+'.res'),(ok?'done;Stop verplaatst naar '+sl:'rejected;Nagebootste weigering')+';'+x[4])}
    if(dir==='close-orders'){log('CLOSE',text);W(path.join('close-results',x[0]+'.res'),'closed;Nagebootst gesloten;'+x[4])}}}
}
tick();setInterval(tick,1000);log('klaar');
