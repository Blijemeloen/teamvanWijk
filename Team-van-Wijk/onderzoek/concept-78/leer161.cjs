// Concept 161. Vaste referentie, alleen al gesloten ochtendposities als voorbeelden.
const assert=require('node:assert/strict');
const H=3600000;
function score(rows,x,t){
 const past=rows.filter(z=>z.end<t).slice(-252);
 if(past.length<90)return null;
 const near=past.map(z=>({z,d:x.reduce((s,v,i)=>s+(v-z.x[i])**2,0)})).sort((a,b)=>a.d-b.d).slice(0,31).map(a=>a.z);
 assert(near.every(z=>z.end<t));
 const sum=near.reduce((v,z)=>v+z.r,0);
 const stops=near.filter(z=>z.initialLoss).length;
 return {negative:sum<0,stopRisk:stops>=16,both:sum<0&&stops>=16};
}
const vector=(f,d)=>[d,f.pos,f.sweep,f.ticks,f.btc,f.eth,f.real,f.dollar,Number(f.regime==='Onrustig')];
function train({P,phase,options,at,end,auditStats,reset}){
 const rows=[],signals={},counts=[];
 const features=new Map(require('./inzicht156.cjs').build().report.map(r=>[r.day,r]));
 const refs=require('fs').readFileSync('keep116-high.jsonl','utf8').trim().split('\n').map(JSON.parse);
 for(let y=2023;y<=2026;y++){
  const a=Date.UTC(y,0,1),b=Math.min(end,Date.UTC(y+1,0,1)),book=[],audit={},s=auditStats();
  reset();
  const r=phase(P,at(a),b,10,{...options(s),book,audit,preplan:true,expireGold:true,trace121:true,continueAfterTarget:true});
  assert.equal(r.res,0);assert.equal(+(audit.eq-100).toFixed(5),refs[y-2023].annualPhase.net);
  const info={y,orders:0,skipped:0,trained:0,signals:0,loss:0,tp:0};
  for(const p of book.filter(z=>z.tag==='A')){
   info.orders++;
   const f=features.get(new Date(p.t).toISOString().slice(0,10));
   if(!f||p.stopSource==='end'||p.t%H||require('../../../Cas van Wijk/onderzoek/o2/stratG.cjs').U(p.t)%86400000!==2*H){info.skipped++;continue}
   const x=vector(f,p.d);
   if(!x.every(Number.isFinite)){info.skipped++;continue}
   assert(p.exit161>=p.t&&p.initial141>0&&Number.isFinite(p.close));
   const result=score(rows,x,p.t);
   if(result)info.signals++
   const net=(p.net/p.u+p.d*(p.close-p.e))/p.initial141;
   assert(Number.isFinite(net));
   rows.push({x,end:p.exit161+H,r:net,initialLoss:net<0&&p.stopSource==='initial'});
   info.loss+=net<0;info.tp+=p.stopSource==='tp';info.trained++;
  }
  counts.push(info);
 }
 for(const f of features.values()){
  const t=Date.parse(f.day);
  if(!vector(f,1).every(Number.isFinite))continue;
  const buy=score(rows,vector(f,1),t),sell=score(rows,vector(f,-1),t);
  if(buy)signals[f.day]={buy,sell};
 }
 console.log(JSON.stringify({counts,signals}));
}
module.exports={train,score};
if(require.main===module){
 const hist=Array.from({length:90},()=>({x:[0],end:1,r:-1,initialLoss:true}));
 assert.equal(score(hist,[0],1),null);
 assert(score(hist,[0],2).both);
 assert(score(hist.concat(Array(31).fill({x:[0],end:3,r:1})),[0],2).negative);
}
