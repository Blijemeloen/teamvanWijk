const assert=require('node:assert/strict');
const {plan,fill}=require('./vooraf89.cjs');
const C=require('./motor.cjs').CM.high;
for(const dir of [1,-1]){
 const d={dir,type:'mkt',sl:100-dir,tag:'A'};
 const stats={maxRisico:0,maxFill:0,fills:0,over:0,A:0,beperkt:0};
 const args={orders:[[d]],markets:[{w:1,_s:0,cfg:{com:.00003}}],lastC:[100],bal:100,ref:100,pos:[],C,o:{stats,r:.8,sz:()=>1},t:1,target:10};
 plan(args);
 const u=d.plan.u;
 assert.throws(()=>fill(d,1,1,stats));
 args.lastC[0]+=dir;
 plan({...args,t:2});
 assert.equal(fill(d,2,3,stats),u);
 assert.equal(stats.over,1);
 assert.equal(stats.maxRisico,.8);
 const next={...d,plan:null};
 args.orders[0].push(next);
 plan({...args,ref:103,t:4});
 assert(Math.abs(next.plan.risk-.2)<1e-8);
}
console.log('Beide richtingen, vaste omvang, tijdsvolgorde en reservering OK');
for(const proRata of [false,true]){
 const stats={maxRisico:0,beperkt:0,split:0};
 const orders=[[1,.5].map(risk=>({dir:1,type:'mkt',sl:99,risk}))];
 plan({orders,markets:[{w:1,_s:0,cfg:{com:.00003}}],lastC:[100],bal:100,ref:103.4,pos:[],C,o:{proRata,stats,r:.8,sz:()=>1},t:1,target:10});
 const [a,b]=orders[0].map(x=>x.plan?.risk||0);
 assert(Math.abs(a+b-.6)<1e-8);
 assert(Math.abs(a-(proRata?.4:.6))<1e-8);
}
console.log('Budgetverdeelsleutel en standaardvolgorde OK');
