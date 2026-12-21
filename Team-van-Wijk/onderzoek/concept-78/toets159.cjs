const assert=require('node:assert/strict'),fs=require('node:fs');
const ext=require('./netto159.cjs');
const {report}=require('./inzicht156.cjs').build(ext);
const bars=require('../../../Cas van Wijk/onderzoek/o2/mt5.cjs').load('M15');
const {U}=require('../../../Cas van Wijk/onderzoek/o2/stratG.cjs');
const {CM}=require('./motor.cjs');
const idx=new Map();
for(const [i,b] of bars.entries())if(U(b.t)%86400000===7200000)idx.set(new Date(b.t).toISOString().slice(0,10),i);
const test={o:100,c:100,sp:10};
for(const d of [1,-1])assert(ext.net(test,test,d,CM.x3)<ext.net(test,test,d)&&ext.net(test,test,d)<0);
const audit={};
for(const r of report){
 const i=idx.get(r.day),a=bars[i],b=bars[i+23];
 if(!b||b.t-a.t!==23*900000||r.vote==null)continue;
 for(const k of ['vote','centered','edge','aligned']){
  const d=r[k];if(!d)continue;
  for(const period of ['all',r.day.slice(0,4)]){
   const z=(audit[period]??={})[k]??={n:0,long:0,correct:0,profit:0,net:0,x3:0,alwaysLong:0,base:0};
   z.n++;z.long+=d>0;z.correct+=d*(b.c-a.o)>0;
   z.profit+=ext.net(a,b,d)>0;z.net+=ext.net(a,b,d);z.x3+=ext.net(a,b,d,CM.x3);
   z.alwaysLong+=ext.net(a,b,1);z.base+=r.normal;
  }
 }
}
for(const year of Object.values(audit))for(const z of Object.values(year))
 for(const k of ['net','x3','alwaysLong','base'])z[k]=+(z[k]/z.n).toFixed(4);
assert.equal(audit.all.vote.correct,51);
assert.equal(audit.all.vote.long,101);
fs.writeFileSync(process.argv[2],JSON.stringify(report));
console.log(JSON.stringify(audit,null,2));
