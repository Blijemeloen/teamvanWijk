// Concept 108. Goud hoger terwijl BTC onder zijn voorgaande dagbereik breekt.
const HR=3600000;
function setup(g,b,m15from){
 const gold=new Map(g.H.map(x=>[x.t,x.c]));
 const gb=new Set(g.M.map(x=>x.t)),bb=new Set(b.M.map(x=>x.t));
 const complete=(set,t,step)=>{
  for(let offset=0;offset<HR;offset+=step)if(!set.has(t+offset))return false;
  return true;
 };
 const B=b.H;
 return B.map((bar,i)=>{
  const t=bar.t;
  if(i<25||B[i-25].t!==t-25*HR||!(gold.get(t)>gold.get(t-24*HR)))return null;
  if(!complete(gb,t,900000)||!complete(gb,t-24*HR,900000)||
      !complete(bb,t,t<m15from?1800000:900000))return null;
  let low=Infinity,sum=0;
  for(let k=i-24;k<i;k++){
   const x=B[k];
   low=Math.min(low,x.l);
   sum+=Math.max(x.h,B[k-1].c)-Math.min(x.l,B[k-1].c);
  }
  if(!(bar.c<low&&sum>0))return null;
  return {px:bar.c,dist:2*sum/24};
 });
}
function attach(P,mode,m15from,prior){
 const btc=P.markets[1],signals=setup(P.markets[0],btc,m15from);
 btc.S={...prior,orders(B,i,c,acct){
  if(acct.target!==10)return prior.orders(B,i,c,acct);
  if(acct.pos.some(p=>p.tag==='D'))return [];
  const s=signals[i];
  if(!s||acct.pos.length)return prior.orders(B,i,c,acct);
  const dir=mode==='door'?-1:1;
  return [{dir,tag:'D',type:'mkt',risk:.7,sl:s.px-dir*s.dist,tp:s.px+dir*3*s.dist}];
 }};
}
module.exports={setup,attach};
