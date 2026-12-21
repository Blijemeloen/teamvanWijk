// Meet dezelfde tien kalenderdagen per start, ook na vroeg bereiken van het doel.
const fs=require('node:fs'),assert=require('node:assert/strict');
function run({P,options,phase,DAY,end,at,cost,auditStats,reset}){
 const seen=new Set();
 for(const source of ['keten135','shiftketen135']){
  const refs=fs.readFileSync(__dirname+'/'+source+'-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
  const s=auditStats();
  for(const {y,rows,shift,hours,feed} of refs){
   assert.deepEqual(P.feed,feed);assert.deepEqual(P.hourAudit,hours);
   const out=[];
   for(const ref of rows){
    reset();
    const t=Date.parse(ref.date);
    assert(!seen.has(t)&&t+90*DAY<=end);seen.add(t);
    const book=[],audit={},groups={};
    const markets=P.markets;
    const opened=new Map();
    const gold=markets[0],old=gold.S;
    gold.S={...old,orders(B,i,c,acct){
     const ds=old.orders(B,i,c,acct);
     for(const d of ds)if(d.tag==='A')opened.set(B[i].t+3600000,acct.pos.some(p=>p.tag==='T'));
     return ds;
    }};
    const r=phase(P,at(t),t+10*DAY,10,{...options(s),book,audit,preplan:true,expireGold:true,continueAfterTarget:true});
    gold.S=old;
    assert.equal(r.res,0);
    for(const p of book){
     let key=p.tag;
     if(p.tag==='A'){
      const h=Math.floor(p.t/3600000)*3600000;
      assert(opened.has(h));
      key+=(p.d>0?'plus':'min')+(opened.get(h)?'T':'');
     }
     const g=groups[key]??={n:0,net:0,negative:0};
     const v=p.u*(p.close-p.e)*p.d+p.net;
     g.n++;g.net+=v;if(v<0)g.negative++;
    }
    assert(Math.abs(Object.values(groups).reduce((a,b)=>a+b.net,100)-audit.eq)<1e-7);
    out.push({date:ref.date,first:ref.first,status:ref.status,net:audit.eq-100,peak:audit.peak-100,groups});
   }
   assert(s.maxRisico<=.8+1e-8&&!s.over);
   console.log(JSON.stringify({y,cost,shift,rows:out},(k,v)=>typeof v==='number'?+v.toFixed(6):v));
  }
 }
 assert.equal(seen.size,488);
}
module.exports={run};
