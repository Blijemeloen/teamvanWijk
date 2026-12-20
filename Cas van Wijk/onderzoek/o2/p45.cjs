// Ronde 25. Zelfstandige proef op goud, met alleen gesloten BTC-uren als context.
const {MK}=require('./mkt.cjs');
const {prep,phase}=require('./engP.cjs');
const {atrH}=require('./stratH.cjs');
const assert=require('node:assert/strict');
const HR=3600000,DAY=24*HR,start=Date.UTC(2023,0,1),end=Date.UTC(2026,11,1);
const H=MK.XAU.H(),M=MK.XAU.M(),btc=MK.BTC5.H();
const bt=new Map(btc.map((b,i)=>[b.t,i])),at=atrH(btc,48);
const tag='BTCimpuls';
function signal(B,i,a,threshold){
  const t=B[i].t,j=bt.get(t-HR);
  // Een uur buffer. De zes uren vóór het huidige goud-uur moeten aaneengesloten zijn.
  if(t<start||t>=end||!(j>=48)||i<48||btc[j-5].t!==t-6*HR||B[i-6].t!==t-6*HR)return 0;
  if(!(at[j-6]>0&&a[i-7]>0))return 0;
  const move=(btc[j].c-btc[j-5].o)/at[j-6];
  const gold=(B[i-1].c-B[i-6].o)/a[i-7];
  return Math.abs(move)>=threshold&&Math.abs(gold)<1?Math.sign(move):0;
}
function make(dir,threshold){
  const a=atrH(H,48);
  const S={tag,init:()=>({}),
    orders(B,i,ctx,account){
      const h=new Date(B[i].t).getUTCHours();
      if(h<8||h>14||account.pos.some(p=>p.tag===tag))return [];
      const d=dir*signal(B,i,a,threshold);
      if(!d)return [];
      return [{tag,dir:d,type:'mkt',sl:B[i].c-d*2*a[i]}];
    },
    exit(B,i,p){return B[i].t+HR-p.t>=6*HR}
  };
  return {name:'XAU',cfg:MK.XAU,H,M,S,w:1};
}
if(require.main===module){
  console.log('richting;drempel;kosten;maand;procent');
  for(const dir of [1,-1])for(const threshold of [1.5,2,2.5])for(const cost of ['high','x3']){
    const P=prep([make(dir,threshold)]),o={r:.35,cost,noLimit:true,rec:[]};
    const k=P.T.findIndex(t=>t>=start);
    assert(k>=0);
    // Eerste dagreferentie van de volgende maand levert het meetpunt na de laatste handelsdag.
    phase(P,k,end+DAY,1e9,o);
    const first=new Map();
    for(const [d,ref] of o.rec){
      const key=new Date(d*DAY).toISOString().slice(0,7);
      if(!first.has(key))first.set(key,ref);
    }
    const dates=[...first.keys()];
    assert.equal(dates.length,48);
    for(let i=1;i<dates.length;i++){
      const pct=100*(first.get(dates[i])/first.get(dates[i-1])-1);
      console.log([dir,threshold,cost,dates[i-1],pct.toFixed(5)].join(';'));
    }
  }
}
module.exports={make};
