// Concept 121. Symmetrische uitsplitsing per gelijk instapmoment.
const assert=require('node:assert/strict');
function split(a,b){
 assert(a.u>0&&b.u>0&&a.d===b.d);
 const va=a.d*(a.close-a.e)+a.net/a.u,vb=b.d*(b.close-b.e)+b.net/b.u;
 const u=(a.u+b.u)/2;
 const size=(b.u-a.u)*(va+vb)/2,entry=-a.d*(b.e-a.e)*u;
 const exit=a.d*(b.close-a.close)*u,cost=(b.net/b.u-a.net/a.u)*u;
 const delta=b.u*vb-a.u*va;
 assert(Math.abs(size+entry+exit+cost-delta)<1e-8);
 return {size,entry,exit,cost,delta};
}
function pair(first,second){
 const groups={};
 for(const k of new Set([...first.keys(),...second.keys()])){
  const [tag,t]=k.split('/');
  const a=first.get(k),b=second.get(k);
  const month=new Date(+t).toISOString().slice(0,7);
  const row=groups[tag+month]??={tag,month,n:0,added:0,removed:0,unpaired:0,size:0,entry:0,exit:0,cost:0,
   delta:0,qtyChange:0,exitChange:0,budgetExit:0,exitBudget:0,brakeChange:0};
  if(!a||!b){
   const p=a||b;
   const val=(b?1:-1)*(p.net+p.d*p.u*(p.close-p.e));
   row[a?'removed':'added']++;row.unpaired+=val;row.delta+=val;
   continue;
  }
  row.n++;
  const s=split(a,b);
  for(const key of Object.keys(s))row[key]+=s[key];
  if(Math.abs(a.u-b.u)>1e-9*Math.max(a.u,b.u))row.qtyChange++;
  if(a.tier!==b.tier)row.brakeChange++;
  if(a.close!==b.close){
   row.exitChange++;
   if(a.stopSource==='budget'||b.stopSource==='budget'){
    row.budgetExit++;row.exitBudget+=s.exit;
   }
  }
 }
 return Object.values(groups);
}
module.exports={pair,split};
if(require.main===module){
 const a={u:1,e:10,close:12,net:-.1,d:1},b={...a,u:3,close:15,net:-.3};
 const z=split(a,b);
 assert(Math.abs(z.size-6.8)<1e-9&&z.exit===6);
 for(const d of [1,-1]){
  const x={...a,d},y={...b,d,e:11,net:-.6};
  const f=split(x,y),g=split(y,x);
  for(const k of Object.keys(f))assert(Math.abs(f[k]+g[k])<1e-9);
  assert(f.entry===-2*d&&f.exit===6*d);
 }
 console.log('Omvang, instap, uitstap, kosten en omgekeerde vergelijking OK');
}
