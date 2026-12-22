// Externe markten (Cas van Wijk/marktdata-extern): M5 in servertijd -> H1 (beslissing) en M15 (uitvoering).
// Kosten zijn schattingen van FTMO-spreads (geen spread in de bestanden): sf = spread als fractie van de prijs.
const fs=require('fs'),path=require('path');const HR=36e5,Q=HR/4;
const DIR=(process.env.TVW_EXT||path.join(__dirname,'..','..','marktdata-extern'))+path.sep;
const cache={};
function m5(f){if(cache[f])return cache[f];return cache[f]=fs.readFileSync(DIR+f,'utf8').trim().split(/\r?\n/).slice(1).map(l=>{const x=l.split('\t');const [Y,M,D]=x[0].split('.').map(Number),[h,m]=x[1].split(':').map(Number);return {t:Date.UTC(Y,M-1,D,h,m),o:+x[2],h:+x[3],l:+x[4],c:+x[5],v:+x[6]}})}
function agg(B,st){const out=[];for(const b of B){const t=Math.floor(b.t/st)*st,x=out.at(-1);if(x&&x.t===t){x.h=Math.max(x.h,b.h);x.l=Math.min(x.l,b.l);x.c=b.c;x.v+=b.v}else out.push({...b,t})}return out}
const mk=(f,cfg)=>({H:()=>agg(m5(f),HR),M:()=>agg(m5(f),Q),...cfg});
const MKX={
 US500:mk('US500-fut_M5_servertijd.csv',{sf:.0001,com:0,swL:.00016,swS:.00006}),
 US100:mk('US100-fut_M5_servertijd.csv',{sf:.0001,com:0,swL:.00016,swS:.00006}),
 EURUSD:mk('EURUSD-dukascopy_M5_servertijd.csv',{sf:.00003,com:.00003,swL:.00008,swS:.00002}),
 USDJPY:mk('USDJPY-dukascopy_M5_servertijd.csv',{sf:.00003,com:.00003,swL:0,swS:.0002}),
 // OANDA-CFD's (ronde 79). Spread geschat naar FTMO: zilver ~0,025, olie ~0,03, GBPJPY ~1,5 pip.
 XAGUSD:mk('XAGUSD-oanda_M5_servertijd.csv',{sf:.0006,com:0,swL:.0002,swS:.0001}),
 USOIL:mk('USOIL-oanda_M5_servertijd.csv',{sf:.0004,com:0,swL:.0002,swS:.0002}),
 GBPJPY:mk('GBPJPY-oanda_M5_servertijd.csv',{sf:.0001,com:.00003,swL:0,swS:.0002})};
// Ronde 95: 10 crypto's (crypto/haal.sh, map via TVW_ALT). Commissie 0,0325% per kant (FTMO), spread ruim geschat op 5 bp. com × 1,6 (high) = 6,4 bp heen en terug.
const alt=c=>()=>cache['A'+c]??=fs.readFileSync(process.env.TVW_ALT+'/m15/'+c+'.csv','utf8').trim().split('\n').map(l=>{const x=l.split(',');return {t:+x[0],o:+x[1],h:+x[2],l:+x[3],c:+x[4]}});
if(process.env.TVW_ALT)for(const c of ['XRP','LTC','ADA','DOGE','DOT','SOL','AVAX','LINK','BNB','BCH'])MKX[c]={H:()=>agg(alt(c)(),HR),M:alt(c),sf:.0005,com:.0004,swL:.0006,swS:.0006};
module.exports={MKX,agg,m5};
if(require.main===module)for(const [k,v] of Object.entries(MKX)){const H=v.H(),M=v.M();const py={};for(const b of H){const y=new Date(b.t).getUTCFullYear();py[y]=(py[y]||0)+1}console.log(k,'H1',H.length,'M15',M.length,JSON.stringify(py))}
