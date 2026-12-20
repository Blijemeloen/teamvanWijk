// Nagebootste TeamVanWijk 2.20 voor tests: schrijft status, candles en portefeuille, en beantwoordt order-, stop- en sluitverzoeken.
// Echte historische koersen, verschoven naar "nu". Alleen voor de testomgeving (run21).
'use strict';
const fs=require('fs'),path=require('path');
const {load,DAY,HR}=require('../markt.cjs');const {F}=require('../fam.cjs');
const root=path.join(process.argv[2],'MetaQuotes','Terminal','Common','Files','TvW');
const ACC='5550001',BIND='218-1-2-3-4',START=Date.now(),NOW0=Math.floor(START/HR)*HR;
const log=(...a)=>fs.appendFileSync(path.join(__dirname,'mock-ea.log'),new Date().toISOString()+' '+a.join(' ')+'\n');
fs.mkdirSync(path.join(__dirname),{recursive:true});fs.writeFileSync(path.join(__dirname,'mock-ea.log'),'');
const MIX='Portefeuille: goud + crypto-trend + index-dip';
// --- markten kiezen ---
function shifted(M,j,extraH=1){ // dag j sluit extraH uur voor NOW0
  const close=(M.D[j].k+1)*DAY-2*HR, off=NOW0-extraH*HR-close;
  const D1=M.D.slice(Math.max(0,j-219),j+1).map(d=>({t:d.k*DAY-2*HR+off,o:d.o,h:d.h,l:d.l,c:d.c}));
  const iEnd=M.D[j].i1, H1=M.rows.slice(Math.max(0,iEnd-124),iEnd+1).map(r=>({t:r.t+off,o:r.o,h:r.h,l:r.l,c:r.c}));
  return {D1,H1,off,last:M.D[j].c};
}
// ETH: laatste dag waarop de 20-daagse uitbraak afgaat -> ordertest
const ETH=load('ETH');let je=-1;for(let j=ETH.D.length-2;j>40;j--){let m=-1e18;for(let k=j-20;k<j;k++)m=Math.max(m,ETH.D[k].h);if(ETH.D[j].c>m){je=j;break}}
// BTC: open trend-trade waarbij het 10-daagse laagste punt boven de beginstop ligt -> stoptest
const BTC=load('BTC');const bt=F.donchian(BTC,{N:20,X:10,stopA:2,side:'long'});let bk=-1,btr=null;
for(const t of bt.slice().reverse()){const j0=BTC.dOf[t.i0],j1=BTC.dOf[t.i1];for(let k=j0+2;k<j1-1;k++){let lo=1e18;for(let q=k-9;q<=k;q++)lo=Math.min(lo,BTC.D[q].l);if(lo>t.e-t.sd&&lo<BTC.D[k].c*.99){bk=k;btr=t;break}}if(btr)break}
// US500: dip-trade die op dag jx sluit door slot boven SMA5 -> sluittest
const SPX=load('SPX500');const st=F.rsi2(SPX,{lo:10,hold:10,stopA:3});let sx=-1,str=null;
for(const t of st.slice().reverse()){const j1=SPX.dOf[t.i1],j0=SPX.dOf[t.i0];const C=SPX.D.map(d=>d.c);const s5=C.slice(j1-4,j1+1).reduce((a,b)=>a+b,0)/5;if(j1>j0&&C[j1]>s5&&SPX.rows[t.i1].t===SPX.rows[SPX.D[j1].i1].t){sx=j1;str=t;break}}
const NAS=load('NAS100');const {prep}=require('../fam.cjs');const NP=prep(NAS);let nj=-1;for(let j=NAS.D.length-2;j>220;j--)if(NP.rsi2[j]<10&&NP.C[j]>NP.s200[j]){nj=j;break}
const mk={ETHUSD:shifted(ETH,je),BTCUSD:shifted(BTC,bk),US500:shifted(SPX,sx),NAS100:shifted(NAS,nj)};
const spread={ETHUSD:1.2,BTCUSD:25,US500:.5,NAS100:1.5},digits={ETHUSD:2,BTCUSD:2,US500:2,NAS100:2};
const positions=[
 {id:'90001',ticket:'90001',market:'BTCUSD',side:'LONG',volume:1.5,opened:Math.floor((btr.t0+mk.BTCUSD.off)/1000),entry:btr.e,sl:+(btr.e-btr.sd).toFixed(2),tp:+(btr.e+50*btr.sd/2).toFixed(2),pref:'a1b2c3d4e5f6',strategy:MIX},
 {id:'90002',ticket:'90002',market:'US500',side:'LONG',volume:20,opened:Math.floor((str.t0+mk.US500.off)/1000),entry:str.e,sl:+(str.e-str.sd).toFixed(2),tp:+(str.e+3*str.sd).toFixed(2),pref:'b1c2d3e4f5a6',strategy:MIX}];
fs.writeFileSync(path.join(__dirname,'mock-info.json'),JSON.stringify({eth:{j:je,date:new Date(ETH.D[je].k*DAY).toISOString().slice(0,10)},btc:{k:bk,date:new Date(BTC.D[bk].k*DAY).toISOString().slice(0,10),sl0:positions[0].sl,low10:Math.min(...mk.BTCUSD.D1.slice(-10).map(b=>b.l))},
 spx:{jx:sx,date:new Date(SPX.D[sx].k*DAY).toISOString().slice(0,10)},nas:{j:nj,date:new Date(NAS.D[nj].k*DAY).toISOString().slice(0,10)},positions},null,1));
const W=(rel,text)=>{const f=path.join(root,rel);fs.mkdirSync(path.dirname(f),{recursive:true});const tmp=f+'.tmp'+process.pid;fs.writeFileSync(tmp,text);fs.renameSync(tmp,f)};
for(const p of positions)W(path.join('trade-reasons',ACC+'-'+p.pref+'.json'),JSON.stringify({reason:'test',strategy:p.strategy,trigger:'test',plan:null,audit:null,origin:'live',at:p.opened*1000}));
for(const [m,x] of Object.entries(mk))W(path.join('candles',m+'.txt'),[...x.D1.map(b=>['D1',b.t/1000,b.o,b.h,b.l,b.c,100].join(';')),...x.H1.map(b=>['H1',b.t/1000,b.o,b.h,b.l,b.c,100].join(';'))].join('\r\n')+'\r\n');
let orders=[];
function tick(){
  const now=Math.floor(Date.now()/1000);
  const lines=Object.entries(mk).map(([m,x])=>['Q',m,x.last,+(x.last+spread[m]).toFixed(digits[m]),digits[m],1,now].join(';'));
  for(const p of positions)lines.push(['P',p.market,p.id].join(';'));
  W('status.txt',['2.0',now,ACC,'demo',200000,'USD',1,1,0,positions.length,0,0,'FTMO',2,3,'FTMO-Demo',BIND,200000].join(';')+'\r\n'+lines.join('\r\n')+'\r\n');
  const rows=positions.map(p=>{const price=mk[p.market].last;return ['P',p.id,p.ticket,p.market,p.side,p.volume,p.opened,p.entry,price,p.sl,p.tp,((price-p.entry)*p.volume).toFixed(2),0,'TvW '+p.pref,'',''].join(';')});
  W('portfolio.txt',['1',now,ACC,'USD',200000,200000,1,'close1','demo',BIND].join(';')+'\r\n'+rows.join('\r\n')+'\r\n');
  // orders
  for(const dir of ['orders','modify-orders','close-orders']){const d=path.join(root,dir);if(!fs.existsSync(d))continue;
   for(const f of fs.readdirSync(d)){if(f.includes('.tmp'))continue;const text=fs.readFileSync(path.join(d,f),'utf8').trim();fs.unlinkSync(path.join(d,f));const x=text.split(';');
    if(dir==='orders'){orders.push(text);log('ORDER',text);W(path.join('results',x[0]+'.res'),'accepted;Nagebootst geplaatst;91000')}
    if(dir==='modify-orders'){log('MODIFY',text);const p=positions.find(p=>p.id===x[4]);const sl=+x[8];
     const ok=p&&x.length===11&&x[10]===BIND&&p.ticket===x[5]&&p.market===x[6]&&p.side===x[7]&&sl>p.sl&&sl<mk[p.market].last;
     if(ok)p.sl=sl;W(path.join('modify-results',x[0]+'.res'),(ok?'done;Stop verplaatst naar '+sl:'rejected;Nagebootste weigering')+';'+x[4])}
    if(dir==='close-orders'){log('CLOSE',text);const i=positions.findIndex(p=>p.id===x[4]);if(i>=0)positions.splice(i,1);W(path.join('close-results',x[0]+'.res'),'closed;Nagebootst gesloten;'+x[4])}
   }}
}
tick();setInterval(tick,1000);
log('klaar',JSON.stringify({eth:je,btc:bk,spx:sx}));
