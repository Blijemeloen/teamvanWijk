// Ronde 96: marktinformatie per dag (data/info/stand.json, 1 = gunstig, bekend vóór de serverdag begint).
// gate: risico van een onderdeel × lo op ongunstige dagen. eigen: los onderdeel, koop zolang de stand gunstig is, stop sk ATR(48).
const fs=require('fs'),{DATA}=require('./paden.cjs'),{atrH,hr}=require('./stratH.cjs');
const alles=JSON.parse(fs.readFileSync(DATA+'info/stand.json','utf8'));
function stand(id){const m=alles[id];if(!m)throw Error('onbekende bron '+id);return t=>m[new Date(t).toISOString().slice(0,10)]}
function gate(s,id,lo=.5){const f=stand(id);return {...s,orders(B,i,c,a){const o=s.orders.call(s,B,i,c,a)||[];return f(B[i].t)===0?o.map(x=>({...x,risk:(x.risk??1)*lo})):o}}}
function eigen({id,sk=4,h=1}){const f=stand(id),tag='I'+id;return {tag,init(B){return {a:atrH(B,48)}},
 orders(B,i,c,acct){if(hr(B[i].t)!==h||f(B[i].t)!==1||!(c.a[i]>0)||acct.pos.some(p=>p.tag===tag))return [];return [{dir:1,type:'mkt',sl:B[i].c-sk*c.a[i],tag}]},
 manage(){return null},exit(B,i,p){return p.tag===tag&&f(B[i].t)===0}}}
module.exports={gate,eigen,stand};
