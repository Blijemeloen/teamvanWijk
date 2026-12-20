// Pariteit Azië-beheer: kantoor tvwFundPlanFor tegen onderzoeksregel G.manage/exit, per uur, op echte MT5-trades.
const fs=require('fs'),vm=require('vm');
const ctx={Intl,Math,Map,Date,Number,Infinity,console,tvwLearning:[],tvwPortfolio:{positions:[]},tvwNumber:(n,d)=>n.toFixed(d),tvwKey:m=>m.replace('/',''),tvwProvenTactics:[],tvwH1Atr:null,tvwLocal:false};vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname+'/kantoor/fund.js','utf8')+';this.F={tvwFundRows,tvwFundPick,tvwFServerToUtc,tvwFundPlanFor,tvwFundAsia}',ctx);const F=ctx.F;
const {load}=require('./mt5.cjs');const {gpt,U}=require('./stratG.cjs');
const H=load('H1'),M=load('M15');const Hu=H.map(b=>({...b,t:U(b.t)})),Mu=M.map(b=>({...b,t:U(b.t)}));
const rows=F.tvwFundRows(Hu,Mu);const G=gpt({M});const c=G.init(H);const iH=new Map(Hu.map((b,k)=>[b.t,k]));
let n=0,same=0,diff=[];
for(const r of rows){const p=F.tvwFundPick(rows,r.d);if(!p.pick)continue;const dir=p.pick*r.s.dir,k0=iH.get(r.d*864e5+2*36e5);if(k0==null)continue;
 const e=Hu[k0].o,r0=r.s.dist;let sl=e-dir*r0;const pos={e,sl,d:dir,tag:'G',x:{}};
 const P={id:'1',strategy:F.tvwFundAsia,market:'XAUUSD',side:dir>0?'LONG':'SHORT',entry:e,sl,opened:Hu[k0].t+1000,price:e};
 ctx.tvwLearning=[{strategy:F.tvwFundAsia,market:'XAU/USD',at:Hu[k0].t,entry:e,stop:e-dir*r0}];
 let ok=true,why='';n++;
 for(let k=k0;k<k0+20&&k<Hu.length;k++){
  // onderzoek
  const ns=G.manage(H,k,pos,c);if(ns!=null)pos.sl=dir>0?Math.max(pos.sl,ns):Math.min(pos.sl,ns);const ex=G.exit(H,k,pos,c);
  // kantoor
  P.price=Hu[k].c;const plan=F.tvwFundPlanFor(P,{H1:Hu.slice(Math.max(0,k-200),k+1)},Hu[k].t+36e5);
  if(plan?.action==='stop')P.sl=plan.sl;
  const kc=plan?.action==='close';
  if(ex!==kc&&!(kc&&!ex&&Math.abs(Hu[k].c-pos.sl)<=r0*.02)){ok=false;why='exit '+k+' '+ex+' '+kc+' '+(plan&&plan.reason);break}
  if(!ex&&Math.abs(P.sl-pos.sl)>1e-9){ok=false;why="sl k-k0="+(k-k0)+" kantoor "+P.sl+" onderzoek "+pos.sl+" e "+e+" r0 "+r0+" dir "+dir+" plan "+JSON.stringify(plan)+" cl "+JSON.stringify(pos.x.cl);break}
  if(ex)break;
  // stop geraakt in dit uur? beide eindigen
  const nb=Hu[k+1];if(nb&&(dir>0?nb.l<=pos.sl:nb.h>=pos.sl))break}
 if(ok)same++;else if(diff.length<5)diff.push([new Date(r.d*864e5).toISOString().slice(0,10),why])}
console.log('Azië-trades',n,'gelijk beheer',same,diff);
