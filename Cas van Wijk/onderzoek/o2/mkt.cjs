// Marktreeksen in servertijd (UTC+2/+3 EU-zomertijd). XAU: MT5-export. Crypto: Binance (UTC -> servertijd).
const fs=require('fs');const {load}=require('./mt5.cjs'),{ser}=require('./all2.cjs');const HR=36e5;
const euDST=t=>{const y=new Date(t).getUTCFullYear();const ls=m=>{const d=new Date(Date.UTC(y,m+1,0,1));d.setUTCDate(d.getUTCDate()-d.getUTCDay());return d.getTime()};return t>=ls(2)&&t<ls(9)};
function bin(sym,tf){return fs.readFileSync(require('./paden.cjs').DATA+'bin/'+sym+'_'+tf+'.csv','utf8').trim().split('\n').map(l=>{const x=l.split(',');let t=+x[0];if(t>1e14)t=Math.floor(t/1000);return {t:t+(euDST(t)?3:2)*HR,o:+x[1],h:+x[2],l:+x[3],c:+x[4]}}).filter((b,i,a)=>!i||b.t>a[i-1].t)}
// kosten per markt: spread als fractie (sf) of uit de bar (sp punten /100), commissie com, swap per nacht long/short
const MK={
 XAU:{H:()=>ser('H1'),M:()=>ser('M15'),sp:b=>Math.max(b.sp||0,8)/100,com:.00003,swL:.0002,swS:.00005},
 BTC:{H:()=>bin('BTCUSDT','1h'),M:()=>bin('BTCUSDT','15m'),sf:.0003,com:.00005,swL:.0006,swS:.0006},
 ETH:{H:()=>bin('ETHUSDT','1h'),M:()=>bin('ETHUSDT','15m'),sf:.0005,com:.00005,swL:.0006,swS:.0006}};
// MT5-crypto (broker-eigen prijzen en spread). H1 met Binance-2022 ervoor als opwarming; uitvoering M15 (2023: M30).
const C5=require('./mt5c.cjs');const h5=(s,bs)=>()=>{const B=C5.load(s,'H1'),t0=B[0].t;return bin(bs,'1h').filter(b=>b.t<t0).map(b=>({...b,sp:0})).concat(B)};
const spC=b=>b.sp/100;
MK.BTC5={H:h5('BTCUSD','BTCUSDT'),M:()=>C5.sub('BTCUSD'),sp:spC,com:.00005,swL:.0006,swS:.0006};
MK.ETH5={H:h5('ETHUSD','ETHUSDT'),M:()=>C5.sub('ETHUSD'),sp:spC,com:.00005,swL:.0006,swS:.0006};
module.exports={MK,bin,euDST};
