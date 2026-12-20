const assert=require('node:assert/strict');
const {prep,phase}=require('./engP.cjs');
const HR=3600000;
for(const [cost,entry,exit,k] of [['entryOnly',.0001,.00006,1.6],['exitOnly',.00006,.0001,1.6],['high',.00006,.00006,1.6],['x3',.0001,.0001,2.5]]){
 for(const type of ['stop','confirmed'])for(const dir of [1,-1]){
  const bars=[{t:0,o:100,c:100,h:101,l:99},{t:HR,o:101,c:100,h:105,l:95}];
  const sl=100-dir*2,px=100+dir*2;
  const S={init(){},orders(){return [{type,dir,px,sl,tag:'T'}]}};
  const P=prep([{M:bars,H:bars,name:'XAU',w:1,cfg:{sf:0,com:.00003},S}]);
  const events=[],audit={};
  phase(P,0,2*HR,10,{r:1,events,audit,cost,netRisk:true});
  assert.equal(events.length,2);
  assert.equal(events[0][1],HR);
  assert.equal(events[0][4],(type==='stop'?px:101)*(1+dir*entry));
  assert.equal(events[1][4],sl*(1-dir*exit));
  assert(Math.abs(audit.eq-99.1)<1e-9);
 }
}
console.log('16 controles op instap, stop, commissie en 0,90% verlies zonder gap OK');
