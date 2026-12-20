// Concept 85. Dezelfde looptijd voor alle groepen. Geen stop bij het winstdoel.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
const data=require('fs').readFileSync(__dirname+'/tempo84-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(data.length,4);
for(const {y,base} of data){
 assert.equal(base.rows.length,61);
 for(const {date,status,peak,net} of base.rows){
  const t=Date.parse(date);
  assert(t+90*DAY<=end);
  const group=status==='fase1-tijd'?(peak<5?'laag':'hoog'):status;
  for(const days of [14,90]){
   const audit={},book=[],s=stats();
   const x=phase(P,at(t),t+days*DAY,10,{continueAfterTarget:true,...options(s),audit,book});
   assert.equal(x.res,0);
   assert(s.maxRisico<=.9);
   const tags={};
   let sum=0;
   for(const p of book){
    const tag=p.tag==='T'?(p.bucket==='T1'?'eerste':'extra'):p.tag;
    const g=tags[tag]??={n:0,loss:0,net:0};
    const value=p.net+p.u*p.d*(p.close-p.e);
    g.n++;g.net+=value;sum+=value;if(value<0)g.loss++;
   }
   assert(Math.abs(sum+100-audit.eq)<1e-6);
   if(days===90&&status==='fase1-tijd')assert(Math.abs(sum-net)<1e-5);
   console.log(JSON.stringify({date,cost,group,days,tags},(k,v)=>typeof v==='number'?+v.toFixed(6):v));
  }
 }
}
