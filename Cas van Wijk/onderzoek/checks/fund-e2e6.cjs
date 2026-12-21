// Keten-test nieuwswachter (V27.43): zoals fund-e2e5, maar met nieuwswachter. NEWS=uit|VOORZICHTIG|PAUZE (stand Actief).
// Controleert ook de verwerking van een (nagebootst) brein-antwoord en het paneel.
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
 const b=await chromium.launch();const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.clock.install({time:+process.env.TVW_FAKE_NOW+ (Date.now()-+process.env.START_REAL)-2000});
 await pg.addInitScript(s=>{window.__START=s},process.env.CSTART||'100000');await pg.addInitScript(s=>{window.__STAGE=s},process.env.STAGE||'phase1');await pg.addInitScript(s=>{window.__NEWS=s},process.env.NEWS||'uit');await pg.goto('http://127.0.0.1:18764/');await pg.waitForTimeout(4000);
 const r=await pg.evaluate(async()=>{
  const out={};const wait=ms=>new Promise(r=>setTimeout(r,ms));
  out.now=new Date().toISOString();
  tvwSettings.mode="own";tvwLearning=[];await tvwReadTerminal();await tvwNews();
  tvwPortfolio=await tvwRequest('/tvw/portfolio');
  out.terminal={ready:tvwTerminal.ready,quotes:Object.keys(tvwTerminal.quotes)};
  const long=await tvwLoadGoldLong(true);out.long={H1:long?.H1?.length,M15:long?.M15?.length,rows:long?.rows?.length,last:long&&new Date(long.H1.at(-1).t).toISOString()};
  const xau=await tvwMarketData('XAU/USD',tvwTerminal);xau.goldLong=long;
  const a=tvwAnalyse('XAU/USD',xau,Date.now(),tvwFundParts);
  out.xau={dir:a.direction,strat:a.strategy,riskFactor:a.riskFactor,baseRisk:a.baseRisk,entry:a.entry,stop:a.stop,target:a.target,trigger:a.trigger,reason:a.direction==='WACHTEN'?a.reason:undefined,
    parts:a.strategies.filter(x=>tvwFundParts.includes(x.name)).map(x=>x.name.split(':')[0]+' → '+x.state+' · '+x.reason.slice(0,110))};
  const btc=await tvwMarketData('BTC/USD',tvwTerminal);const bb=tvwAnalyse('BTC/USD',btc,Date.now(),tvwFundParts);
  out.btc=bb.strategies.filter(x=>tvwFundParts.includes(x.name)).map(x=>x.name.split(':')[0]+' → '+x.state+' · '+x.reason.slice(0,110));
  // Live-sessie met het funded-pakket: order + stopbeheer via de brug.
  tvwFundedProfile={...tvwFundedProfile,program:"ftmo-2",stage:window.__STAGE,start:+(window.__START||100000)};
  Object.assign(tvwLive.config,{markets:["XAU/USD","BTC/USD"],strategies:[tvwChalPack13],auto:true,total:10,open:8,cooldown:0,repeat:false,losses:5,interval:900,hours:1,pick:null});
  const NEWS=window.__NEWS||'uit';
  if(NEWS!=='uit'){tvwWacht.mode='actief';tvwWacht.log=[];
   const real=tvwBridge;tvwSettings.studyModel='test-model';tvwSettings.studyAccount='test';
   tvwBridge=async(route,body)=>route.endsWith('-study')?{value:{stand:NEWS,redenen:['proef'],gebeurtenissen:[{wanneer_utc:'2026-12-18 13:30',wat:'proefcijfer'}]},sources:[{url:'https://example.org/a',title:'bron'}]}:real(route,body);
   out.newsEntry=await tvwNewsCheck(true);tvwBridge=real;}
  out.newsFactor=tvwNewsFactor();out.newsPanel=tvwNewsPanel().textContent.slice(0,140);
  out.riskNow=tvwFundRiskNow();
  tvwLive.session=null;
  await tvwStartLive(false,true,tvwTerminal.binding);
  for(let i=0;i<40&&tvwLive.session.rounds<1;i++)await wait(500);await wait(5000);
  const s=tvwLive.session;out.mode=tvwFundMode;out.filter=tvwFundFilter;out.shadow={ok:tvwShadowInfo.ok,last:tvwShadowInfo.last,mean:tvwShadowInfo.mean,reason:tvwShadowInfo.reason,days:tvwShadowInfo.days};out.goal=tvwFundGoalHit;out.phaseRisk=tvwFundPhaseRisk;out.riskNow=tvwFundRiskNow();out.target=tvwFundedRules(tvwFundedProfile).target;out.session={orders:s.orders.map(o=>o.market+" "+o.state),log:s.log.map(x=>x.line).reverse().slice(0,14)};
  out.sent=tvwLearning.map(x=>({m:x.market,s:x.strategy,side:x.side,risk:x.risk,entry:x.entry,stop:x.stop}));
  await tvwStopLive("test klaar.");return out;
 });
 console.log(JSON.stringify(r,null,1));
 const ui=await pg.evaluate(async()=>{office=true;view.page="home";view.tab="live";renderPanel();await new Promise(r=>setTimeout(r,500));
  return [...document.querySelectorAll("details")].map(d=>d.textContent).filter(t=>t.startsWith('Strategie')).map(t=>t.slice(0,900))});
 console.log(ui);console.log('fouten',errs);await b.close();
})();
