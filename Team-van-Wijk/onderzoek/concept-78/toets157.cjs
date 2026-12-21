const assert=require('node:assert/strict');
const src='../../../Cas van Wijk/onderzoek/o2/';
const {load}=require(src+'mt5.cjs'),{U}=require(src+'stratG.cjs');
const H=3600000;
const bars=load('M15'),slots=new Map();
for(const [i,b] of bars.entries())if(U(b.t)%86400000===2*H)slots.set(new Date(b.t).toISOString().slice(0,10),i);
const {report}=require('./inzicht156.cjs').build();
assert.equal(report.length,new Set(report.map(x=>x.day)).size);
const results={};
for(const r of report){
 const i=slots.get(r.day),last=bars[i+23];
 if(!last||last.t!==bars[i].t+23*H/4)continue;
 const dir=Math.sign(last.c-bars[i].o);
 if(!dir)continue;
 for(const key of ['vote','confirm','sweep']){
  if(!r[key])continue;
  for(const period of ['alle',r.day.slice(0,4)]){
   const z=(results[period]??={})[key]??={count:0,correct:0,long:0,up:0};
   z.count++;z.correct+=r[key]===dir;z.long+=r[key]===1;z.up+=dir===1;
  }
 }
}
console.log(JSON.stringify(results,null,2));
