// Pariteit trend-onderdelen: instapniveau, stop en meeschuivende stop van het kantoor tegen onderzoeksregel donH.
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(process.argv[2],'utf8');const atrSrc=html.match(/function tvwH1Atr\([^\n]*/)[0];
const ctx={Intl,Math,Map,Date,Number,Infinity,console,tvwLearning:[],tvwPortfolio:{positions:[]},tvwNumber:(n,d)=>n.toFixed(d),tvwKey:m=>m.replace('/',''),tvwLocal:false};vm.createContext(ctx);
vm.runInContext(atrSrc+'\n'+fs.readFileSync(__dirname+'/kantoor/fund.js','utf8')+';this.tvwProvenTactics=tvwFundParts;this.F={tvwFundTrendSetup,tvwFundPlanFor,tvwFundTrend,tvwFundBtc,tvwFundPlan}',ctx);const F=ctx.F;
const {load}=require('./mt5.cjs');const {donH}=require('./stratH.cjs');const {MK}=require('./mkt.cjs');
for(const [name,B,mkt] of [[F.tvwFundTrend,load('H1'),'XAU/USD'],[F.tvwFundBtc,MK.BTC5.H(),'BTC/USD']]){
 const p=F.tvwFundPlan[name];const S=donH({N:p.n,X:p.x,sk:p.sk,U:p.units,step:p.step,tf:0,both:false});const c=S.init(B);let bad=0,n=0;
 for(let i=200;i<B.length;i+=37){n++;const at=B[i].t+36e5+60000,h=B.slice(i-150,i+1);
  ctx.tvwPortfolio={positions:[]};ctx.tvwLearning=[];
  const o=S.orders(B,i,c,{pos:[]})[0];const lvl=o.px;
  const s=F.tvwFundTrendSetup({H1:h},mkt,at,lvl+1e-9,name);
  if(s.state!=='NU'||Math.abs(s.fund.level-lvl)>1e-9||Math.abs(s.stop-o.sl)>1e-6){bad++;if(bad<3)console.log('instap',i,s.state,s.reason,s.fund?.level,lvl,s.stop,o.sl);continue}
  // tweede eenheid
  ctx.tvwPortfolio={positions:[{market:mkt.replace('/',''),strategy:name,entry:lvl,side:'LONG'}]};
  const o2=S.orders(B,i,c,{pos:[{tag:'D',d:1,ent:lvl}]})[0];const s2=F.tvwFundTrendSetup({H1:h},mkt,at,o2.px+1e-9,name);
  if(s2.state!=='NU'||Math.abs(s2.stop-o2.sl)>1e-6){bad++;if(bad<3)console.log('eenheid2',i,s2.state,s2.reason);continue}
  // meeschuivende stop
  const P={id:'1',strategy:name,market:mkt.replace('/',''),side:'LONG',entry:lvl,sl:0.0001,opened:B[i-5].t,price:1e9};
  const pl=F.tvwFundPlanFor(P,{H1:h},at);if(!pl||Math.abs(pl.sl-S.manage(B,i,{d:1},c))>1e-9){bad++;if(bad<3)console.log('trail',i,pl,S.manage(B,i,{d:1},c))}}
 console.log(name,'controles',n,'afwijkend',bad)}
