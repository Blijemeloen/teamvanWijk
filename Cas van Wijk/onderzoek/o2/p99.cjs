// Ronde 94: goud kopen in de Aziatische uren. Instap op de eerste opening na middernacht (servertijd), uit op uur b, stop sk ATR(48).
const {atrH,hr}=require('./stratH.cjs');
function nacht({b=10,sk=4}){const tag='N';return {tag,init(B){return {a:atrH(B,48)}},
 orders(B,i,c,acct){if(hr(B[i].t)!==23||!(c.a[i]>0)||acct.pos.some(p=>p.tag===tag))return [];return [{dir:1,type:'mkt',sl:B[i].c-sk*c.a[i],tag}]},
 manage(){return null},exit(B,i,p){return p.tag===tag&&hr(B[i].t)===b-1}}}
module.exports={nacht};
