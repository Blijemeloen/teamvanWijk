// Concept 156. Eén voorspelling om 02 UTC. Alleen afgeronde voorbeelden.
const assert=require('node:assert/strict');
const src='../../../Cas van Wijk/onderzoek/o2/';
const {U}=require(src+'stratG.cjs'),{load}=require(src+'mt5.cjs');
const H=3600000,Q=H/4;
function predict(history,x,extra){
 if(history.length<90)return null;
 const near=history.slice(-252).map(r=>({r,d:r.x.reduce((s,v,i)=>s+(v-x[i])**2,0)}))
  .sort((a,b)=>a.d-b.d).slice(0,31);
 const up=near.filter(a=>a.r.y>0).length;
 return {...(extra?extra.decide(history,near.map(a=>a.r)):{}),up,vote:up>=20?1:up<=11?-1:0};
}
function build(extra){
 const data=require('./bronnen146.cjs').build().table;
 const maps=['BTCUSD','ETHUSD'].map(s=>new Map(require(src+'mt5c.cjs').load(s,'H1').map(b=>[b.t,b])));
 const bars=load('M15'),idx=new Map(bars.map((r,i)=>[r.t,i]));
 const out=new Map(),history=[],report=[],pending=[];
 for(const [t,i] of idx){
  if(U(t)%86400000!==2*H)continue;
  while(pending.length&&pending[0].end<=t)history.push(pending.shift());
  const a=bars.slice(i-8,i),f=data.get(t);
  if(a.length!==8||a.some((r,j)=>r.t!==t-(8-j)*Q)||f?.ticks==null)continue;
  const [btc,eth]=maps.map(m=>m.has(t-2*H)&&m.has(t-H)?Math.sign(m.get(t-H).c-m.get(t-2*H).o):null);
  const old=a.slice(0,4),now=a.slice(4),hi=Math.max(...old.map(b=>b.h)),lo=Math.min(...old.map(b=>b.l));
  const top=Math.max(...now.map(b=>b.h)),bottom=Math.min(...now.map(b=>b.l)),close=a.at(-1).c;
  if(hi<=lo||top<=bottom)continue;
  const sweep=bottom<lo&&top<=hi&&close>lo?1:top>hi&&bottom>=lo&&close<hi?-1:0;
  const pos=Math.max(-1,Math.min(1,2*(close-lo)/(hi-lo)-1));
  const regime=top-bottom>2*(hi-lo)?'Onrustig':Math.abs(pos)===1?'Uitbraak':'Binnen bereik';
  const x=[pos,sweep,Math.sign(close-a[0].o),Math.sign(close-now[0].o),f.ticks,btc,eth,f.dollar,f.real,f.calm==null?null:Number(f.calm),regime==='Onrustig'?1:0];
  const valid=x.every(Number.isFinite),p=valid?predict(history,x,extra):null;
  const vote=p?.vote??null;
  const confirm=vote==null?null:vote&&vote===f.ticks&&regime!=='Onrustig'&&sweep!==-vote?vote:0;
  out.set(t,{sweep,vote,confirm,...p});
  report.push({...(extra?p:{}),day:new Date(t).toISOString().slice(0,10),regime,pos:+pos.toFixed(2),sweep,ticks:f.ticks,btc,eth,dollar:f.dollar,real:f.real,calm:f.calm,up:p?.up??null,vote,confirm});
  const later=bars.slice(i,i+24);
  if(valid&&later.length===24&&later.every((b,j)=>b.t===t+j*Q)){
   const y=Math.sign(later.at(-1).c-later[0].o);
   if(y)pending.push({x,y,...(extra?{1:extra.net(later[0],later[23],1),[-1]:extra.net(later[0],later[23],-1)}:{}),end:t+6*H});
  }
 }
 return {out,report};
}
module.exports={build,predict};
if(require.main===module){
 assert.equal(predict([],[]),null);
 assert.equal(predict(Array.from({length:90},()=>({x:[1],y:-1})),[1]).vote,-1);
 const {report}=build();
 console.log(JSON.stringify(report));
}
