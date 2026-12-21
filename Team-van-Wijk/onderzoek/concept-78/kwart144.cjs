// Concept 144. Een kwartier wachten na een ochtendbesluit, nooit groter inzetten.
const H=3600000,Q=H/4;
function ready(od,t,stats){
 const slot=(Math.floor(od.plan.t/H)+1)*H;
 if(t===slot){
  od.waited144=true;
  stats.wait144=(stats.wait144||0)+1;
  return false;
 }
 if(t!==slot+Q||!od.waited144){
  od._done=true;
  stats.missing144=(stats.missing144||0)+1;
  return false;
 }
 return true;
}
function fit(od,px,unit,stats){
 if(od.dir*(od.tp-px)<=0){
  stats.late144=(stats.late144||0)+1;
  return false;
 }
 if(od.plan.u*unit>od.plan.risk){
  od.plan.u=od.plan.risk/unit;
  stats.small144=(stats.small144||0)+1;
 }
 stats.fill144=(stats.fill144||0)+1;
 return true;
}
module.exports={ready,fit};
if(require.main===module){
 const a=require('node:assert/strict');
 for(const dir of [1,-1]){
  const od={plan:{t:3*Q,u:2,risk:1},tp:10+dir,dir},s={};
  a(!ready({...od},H+Q,s));
  a(!ready(od,H,s));a(ready(od,H+Q,s));
  a(!ready({...od},H+2*Q,s));
  a(!fit(od,od.tp,.4,s));a(!fit(od,od.tp+dir,.4,s));
  a(fit(od,10,.4,s));a.equal(od.plan.u,2);
  a(fit(od,10,1,s));a.equal(od.plan.u,1);
 }
 console.log('Klok, ontbrekende balken, doel en omvang voor beide richtingen OK');
}
