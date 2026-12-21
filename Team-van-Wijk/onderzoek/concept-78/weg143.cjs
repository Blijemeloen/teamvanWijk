// Concept 143. Stressproef met kennis achteraf, nooit een orderregel.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const gain=p=>p.net+p.d*p.u*(p.close-p.e);
function run({P,phase,options,at,end,DAY,cost,shift,auditStats,gold,m15from,reset}){
 const ref=fs.readFileSync(__dirname+'/'+(shift?'shift':'')+'keten135-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
 for(const {y,ok,rows} of ref){
  const results=[],stats=auditStats();
  for(const row of rows.filter(r=>r.status==='ok')){
   const t=Date.parse(row.date),until=t+90*DAY;
   assert(until<=end);
   function play(miss){
    reset();
    let start=t,hits=0;
    const out={status:'ok'},top=[];
    for(const target of [10,5]){
     const book=[],o={...options(stats),book,settle:true,reserve:true,m15from,preplan:true,expireGold:true};
     let undo;
     if(target===5){
      undo=require('./start128.cjs').attach(gold,'trend',book,{edits:0});
      const sz=o.sz;
      o.protect132={triggered:false};
      o.sz=x=>sz(x)*(o.protect132.triggered&&x.bal>=105?.1:1);
     }
     if(miss&&target===miss.target)o.omit143=(time,tag,d)=>{
      if(time!==miss.time||tag!==miss.tag||d!==miss.d)return false;
      assert.equal(++hits,1);
      return true;
     };
     const r=start>=until?{res:0}:phase(P,at(start),until,target,o);
     if(undo)undo();
     if(r.res!==1){
      out.status=(target===10?'fase1-':'fase2-')+(r.why||'tijd');
      break;
     }
     assert(r.days>=4&&r.t<until&&r.settled>=100+target);
     out[target===10?'first':'both']=1+Math.floor((r.t-t)/DAY);
     start=(Math.floor(r.t/DAY)+1)*DAY;
     if(!miss){
      assert(Math.abs(book.reduce((s,p)=>s+gain(p),100)-r.settled)<1e-7);
      const best=book.reduce((a,b)=>gain(a)>=gain(b)?a:b);
      assert(gain(best)>0);
      top.push({target,time:best.t,tag:best.tag,d:best.d,net:gain(best)});
     }
    }
    if(!miss){
     assert.deepEqual(out,{status:row.status,first:row.first,both:row.both});
     return top;
    }
    assert.equal(hits,1);
    if(miss.target===5)assert.equal(out.first,row.first);
    return out;
   }
   const [a,b]=play();
   results.push({date:row.date,first:row.first,both:row.both,tests:[a,b].map(p=>({...p,...play(p)}))});
  }
  assert(results.length===ok&&!stats.over&&stats.maxRisico<=.8+1e-8);
  console.log(JSON.stringify({y,cost,shift,plan:stats.maxRisico,fill:stats.maxFill,results},(k,v)=>typeof v==='number'?+v.toFixed(7):v));
 }
}
module.exports={run};
