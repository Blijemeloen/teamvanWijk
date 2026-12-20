// Dagmarkten (ronde 21): ETF's als index-proxy (Yahoo-export t/m 2026-08-28) en FX-dag (Alpha Vantage t/m 2026-12-18). Tijd in servertijd.
const fs=require('fs'),{euDST}=require('./mkt.cjs');const HR=36e5,D=require('./paden.cjs').DATA;
const etf=s=>()=>fs.readFileSync(D+'etf/'+s+'.csv','utf8').trim().split('\n').slice(1).map(l=>{const x=l.split(',');const t0=Date.parse(x[0]+'T14:00:00Z');return {t:t0+(euDST(t0)?3:2)*HR,o:+x[5],h:+x[3],l:+x[4],c:+x[2]}}).filter(b=>b.c>0&&b.h>=b.l);
const fx=s=>()=>fs.readFileSync(D+'av/'+s+'_d1.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>{const x=l.split(',');const t0=Date.parse(x[0]+'T00:00:00Z');return {t:t0+(euDST(t0)?3:2)*HR,o:+x[1],h:+x[2],l:+x[3],c:+x[4]}}).reverse();
const MKD={};for(const s of ['SPY','QQQ','DIA','IWM','EWG']){const f=etf(s);MKD[s]={H:f,M:f,sf:.0002,com:0,swL:.0002,swS:.00005}}
for(const s of ['EURUSD','USDCHF','USDJPY']){const f=fx(s);MKD[s]={H:f,M:f,sf:.0001,com:.00003,swL:.00006,swS:.00006}}
module.exports={MKD};
