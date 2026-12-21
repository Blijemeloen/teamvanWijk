// Alleen vóór instap gesloten MT5-uren. Kalenderbestanden zijn onvolledige benaderingen.
const assert=require('node:assert/strict');
const H=3600000;
function trend(map,t){
 const a=map.get(t-2*H),b=map.get(t-H);
 return a&&b?Math.sign(b.c-a.o):null;
}
function agree(a,b){
 return a==null||b==null?null:a===b?a:0;
}
function build(cryptoOnly=false){
 const {load}=require('../../../Cas van Wijk/onderzoek/o2/mt5c.cjs');
 const events=cryptoOnly?null:JSON.parse(require('node:fs').readFileSync(process.env.TVW_EVENTS,'utf8'));
 const markets=['BTCUSD','ETHUSD'].map(s=>{
  const data=load(s,'H1');
  const map=new Map(data.map(b=>[b.t,b]));
  assert(map.size===data.length&&data.every(b=>b.t%H===0&&b.o>0&&b.c>0));
  return map;
 });
 const out=new Map();
 for(const b of require('../../../Cas van Wijk/onderzoek/o2/mt5.cjs').load('H1')){
  const t=b.t+H,d=new Date(t).toISOString().slice(0,10);
  const [btc,eth]=markets.map(m=>trend(m,t));
  const pair=agree(btc,eth);
  if(cryptoOnly){
   const lag=agree(...markets.map(m=>trend(m,t-H)));
   out.set(t,{eth,lag,persistent:agree(pair,lag)});
   continue;
  }
  out.set(t,{btc,pair,fed:events.fed.includes(d),jobs:events.jobs.includes(d),inflation:events.inflation.includes(d)});
 }
 return out;
}
module.exports={build};
if(require.main===module){
 assert.equal(agree(1,-1),0);assert.equal(agree(-1,-1),-1);assert.equal(agree(null,-1),null);
 const m=new Map([[0,{o:1}],[H,{c:2}],[2*H,{c:-9}]]);
 assert.equal(trend(m,2*H),1);m.delete(H);assert.equal(trend(m,2*H),null);
 console.log('Toekomstige en ontbrekende uren gecontroleerd');
}
