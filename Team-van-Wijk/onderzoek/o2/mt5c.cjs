// MT5-export crypto (servertijd) BTCUSD/ETHUSD: H1+M30 vanaf 2023-01-02, M15 vanaf jan 2024. Spread in punten (0,01).
const fs=require('fs'),{mt5File}=require('./paden.cjs');const HR=36e5;
function load(sym,tf){return fs.readFileSync(mt5File(sym+'_'+tf+'_'),'utf8').trim().split(/\r?\n/).slice(1).map(l=>{const x=l.split('\t');const [Y,M,D]=x[0].split('.').map(Number),[h,m]=x[1].split(':').map(Number);return {t:Date.UTC(Y,M-1,D,h,m),o:+x[2],h:+x[3],l:+x[4],c:+x[5],v:+x[6],sp:+x[8]}})}
// uitvoeringsbalken: M15 waar beschikbaar, daarvoor M30
function sub(sym){const m15=load(sym,'M15'),t0=m15[0].t;return load(sym,'M30').filter(b=>b.t<t0).concat(m15)}
module.exports={load,sub};
if(require.main===module){const {bin}=require('./mkt.cjs');
 for(const [s,bs] of [['BTCUSD','BTCUSDT'],['ETHUSD','ETHUSDT']]){for(const tf of ['H1','M30','M15']){const B=load(s,tf);let bad=0,gw=0;const st={H1:HR,M30:HR/2,M15:HR/4}[tf];for(let i=1;i<B.length;i++){const b=B[i];if(!(b.h>=Math.max(b.o,b.c)&&b.l<=Math.min(b.o,b.c)))bad++;if(B[i].t-B[i-1].t>3*st)gw++}
  const py={};for(const b of B){const y=new Date(b.t).getUTCFullYear();py[y]=(py[y]||0)+1}console.log(s,tf,B.length,JSON.stringify(py),'OHLC-fouten',bad,'gaten>3 balken',gw)}
  const B=load(s,'H1');const sp=B.map(b=>b.sp/100/b.c*1e4).sort((a,b)=>a-b);console.log(' spread bp p50',sp[sp.length>>1].toFixed(1),'p90',sp[Math.floor(sp.length*.9)].toFixed(1));
  const bn=new Map(bin(bs,'1h').map(b=>[b.t,b]));for(const sh of [-1,0,1]){let n=0,x=0;for(const b of B){const o=bn.get(b.t+sh*HR);if(o){n++;x+=Math.abs(o.c-b.c)/b.c}}console.log(' vs Binance verschuiving',sh,'u overlap',n,'gem verschil',(x/n*1e4).toFixed(1),'bp')}}}
