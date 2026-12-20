// Concept 86. Alleen in fase 1, laatste twee gesloten A-posities.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
const data=require('fs').readFileSync(__dirname+'/tempo84-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(data.length,4);
for(const {y,base} of data){
 const s=stats(),results=[],transitions={},totals={};
 let reduced=0;
 for(const {date,status} of base.rows){
  let start=Date.parse(date),result='ok';
  const until=start+90*DAY;
  assert(until<=end);
  for(const target of [10,5]){
   const o=options(s);
   if(target===10){
    const book=o.book=[],size=o.sz;
    o.sz=x=>{
     const f=size(x);
     if(x.tag!=='A')return f;
     const prior=book.filter(p=>p.tag==='A');
     assert(prior.every(p=>Number.isFinite(p.close)));
     if(prior.length>=2&&prior.slice(-2).every(p=>p.net+p.u*p.d*(p.close-p.e)<0)){
      reduced++;return f*.5;
     }
     return f;
    };
   }
   const x=start>=until?{res:0}:phase(P,at(start),until,target,o);
   if(x.res!==1){result=(target===10?'fase1':'fase2')+'-'+(x.why||'tijd');break}
   assert(x.days>=4&&x.t<until);
   start=(Math.floor(x.t/DAY)+1)*DAY;
  }
  results.push(result);
  const k=status+'>'+result;
  transitions[k]=(transitions[k]||0)+1;
  totals[result]=(totals[result]||0)+1;
 }
 assert(results.length===61&&s.maxRisico<=.9&&reduced>0);
 console.log(JSON.stringify({cost,y,totals,transitions,s,reduced,results}));
}
