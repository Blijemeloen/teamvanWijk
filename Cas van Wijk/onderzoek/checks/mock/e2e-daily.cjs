// Keten-test V27.27: pagina -> brug -> nagebootste EA 2.20 (mock-ea.cjs) voor de portefeuille-strategie.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{
 const b=await chromium.launch();const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://127.0.0.1:18764/');await pg.waitForTimeout(3500);
 const r=await pg.evaluate(async()=>{
  const out={};const wait=ms=>new Promise(r=>setTimeout(r,ms));
  await tvwReadTerminal();await tvwNews();tvwLearning=[];
  tvwPortfolio=await tvwRequest('/tvw/portfolio');
  out.terminal={ready:tvwTerminal.ready,quotes:Object.keys(tvwTerminal.quotes),calendar:tvwCalendar.events.length};
  // 1) analyse ETH (crypto-trend via portefeuille)
  const eth=await tvwMarketData('ETH/USD',tvwTerminal);
  const a=tvwAnalyse('ETH/USD',eth,Date.now(),[tvwMixTactic]);
  const d=eth.bars.D1,atr=tvwDailyAtr(d),mid=(eth.bid+eth.ask)/2;
  out.eth={dir:a.direction,strat:a.strategy,reason:a.direction==='WACHTEN'?a.reason:a.trigger,riskFactor:a.riskFactor,daily:a.daily,
   stopIs2Atr:Math.abs((mid-a.stop)-2*atr)<1e-6,d1:d.length,cond:a.audit?.conditions?.slice(2,4)};
  // 2) US500: genoeg dagcandles na tvwBars? (positie loopt al -> geen nieuwe order)
  const spx=await tvwMarketData('US500',tvwTerminal);
  const s1=tvwAnalyse('US500',spx,Date.now(),[tvwMixTactic]).strategies.find(x=>x.name===tvwMixTactic);
  const keep=tvwPortfolio;tvwPortfolio={positions:[]};
  const s2=tvwAnalyse('US500',spx,Date.now(),[tvwMixTactic]).strategies.find(x=>x.name===tvwMixTactic);tvwPortfolio=keep;
  out.us500={d1:spx.bars.D1.length,metPositie:s1.state+' · '+s1.reason,zonderPositie:s2.state+' · '+s2.reason.slice(0,90)};
  // 3) sessie en order ETH
  const id=crypto.randomUUID().replaceAll('-','');
  const session={id,account:tvwTerminal.account,binding:tvwTerminal.binding,log:[]};
  try{await tvwBridge('session-start',{id,account:tvwTerminal.account,binding:tvwTerminal.binding,end:Date.now()+3600000,total:10,open:5,cooldown:0,losses:5,repeat:false,auto:true,
   markets:['XAU/USD','BTC/USD','ETH/USD','US500','NAS100'],strategies:[tvwMixTactic]});out.session='gestart';}catch(e){out.session='fout: '+e.message}
  try{const q=await tvwPlace(a,'market','live',0.9,tvwTerminal,'',id);out.order=q;}catch(e){out.order='fout: '+e.message}
  // index-dip NAS100: gewicht 2 -> risico 1,8% bij 0,9 basis
  const nas=await tvwMarketData('NAS100',tvwTerminal);const n=tvwAnalyse('NAS100',nas,Date.now(),[tvwMixTactic]);
  out.nas={dir:n.direction,reason:n.direction==='WACHTEN'?n.reason:n.trigger,riskFactor:n.riskFactor,stopIs3Atr:Math.abs(((nas.bid+nas.ask)/2-n.stop)-3*tvwDailyAtr(nas.bars.D1))<1e-6};
  await wait(1200);
  try{out.nasOrder=await tvwPlace(n,'market','live',0.9,tvwTerminal,'',id);}catch(e){out.nasOrder='fout: '+e.message}
  // tweede ETH-signaal op hetzelfde dagslot moet geblokkeerd zijn
  out.ethNogmaals=tvwAnalyse('ETH/USD',eth,Date.now(),[tvwMixTactic]).strategies.find(x=>x.name===tvwMixTactic).reason;
  // 4) beheer: eerste poging faalt (nagebootst), daarna 10 minuten wachten, dan echt
  const real=tvwBridge;let fail=true;
  tvwBridge=(route,body,o)=>{if(fail&&route==='modify-stop'){fail=false;return Promise.reject(Error('nagebootste storing'))}return real(route,body,o)};
  await tvwManageDaily(session,tvwTerminal);
  out.ronde1=session.log.map(x=>x.line).reverse();
  await tvwManageDaily(session,tvwTerminal);
  out.ronde2=session.log.length;
  for(const v of tvwManaged.values())if(v.state==='fout')v.at-=11*60000;
  await tvwManageDaily(session,tvwTerminal);
  await wait(2500);
  await tvwManageDaily(session,tvwTerminal);
  await wait(1500);
  await tvwManageDaily(session,tvwTerminal);
  out.log=session.log.map(x=>x.line).reverse();
  out.managed=[...tvwManaged.entries()].map(([k,v])=>k.split(':')[1]+' '+v.action+' '+v.state+' pogingen '+v.tries);
  const p=await tvwRequest('/tvw/portfolio');out.na=p.positions.map(x=>x.market+' sl '+x.sl);
  try{await tvwBridge('session-stop',{id});}catch{}
  return out;
 });
 console.log(JSON.stringify(r,null,1));
 console.log('mock-ea log:\n'+fs.readFileSync(path.join(__dirname,'mock-ea.log'),'utf8'));
 console.log('fouten:',errs);await b.close();
})();
