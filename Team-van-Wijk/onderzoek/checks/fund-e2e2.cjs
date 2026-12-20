const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.clock.install({time:+process.env.TVW_FAKE_NOW+(Date.now()-+process.env.START_REAL)-2000});
 await pg.goto('http://127.0.0.1:18764/');await pg.waitForTimeout(4000);
 const r=await pg.evaluate(async()=>{const out={};tvwLearning=[];await tvwReadTerminal();await tvwNews();tvwPortfolio=await tvwRequest('/tvw/portfolio');
  const long=await tvwLoadGoldLong(true);const xau=await tvwMarketData('XAU/USD',tvwTerminal);xau.goldLong=long;
  out.rem=[];for(const start of [0,100300,100700,103000,105000,107000]){tvwFundedProfile={...tvwFundedProfile,start};const a=tvwAnalyse('XAU/USD',xau,Date.now(),tvwFundParts);
  out.rem.push([start,a.strategy,a.baseRisk,+a.riskFactor.toFixed(4),a.audit.conditions.find(c=>c.startsWith('Rem'))])}
  // Azië-short: beheer per uur
  const t0=Math.floor(Date.now()/864e5)*864e5+2*36e5,H=[];let p=3700;for(let k=0;k<16;k++){const t=t0+k*36e5,o=p;p-=k<6?4:0.5;H.push({t,o,h:Math.max(o,p)+1,l:Math.min(o,p)-1,c:p})}
  tvwLearning=[{strategy:tvwFundAsia,market:'XAU/USD',at:t0+5000,entry:3700,stop:3714}];
  const pos={id:'7',strategy:tvwFundAsia,market:'XAUUSD',side:'SHORT',entry:3700,sl:3714,opened:t0+6000,price:p};
  const plans=[];for(let k=1;k<=16;k++){const pl=tvwDailyPlan({...pos},{H1:H.slice(0,k)},t0+k*36e5+1000);plans.push(new Date(t0+k*36e5).toISOString().slice(11,16)+' '+(pl?pl.action+' '+(pl.sl?.toFixed?.(2)||'')+' '+pl.reason:'-'));if(pl?.action==='stop')pos.sl=pl.sl}
  out.short=plans;return out});
 console.log(JSON.stringify(r,null,1),'fouten',errs);await b.close()})();
