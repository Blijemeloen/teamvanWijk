const assert=require('node:assert/strict'),{phase}=require('./engP.cjs');
function ledger(P,at,mko,endT,c){
 assert(c.goldOnly&&c.through18&&c.netRisk);
 for(let y=2023;y<=2026;y++){
  const audit={},book=[],out={};
  const r=phase(P,at(Date.UTC(y,0,1)),Math.min(endT,Date.UTC(y+1,0,1)),1e9,{...mko(),audit,book});
  assert.equal(r.res,0,'Afgebroken jaar');
  let sum=0;
  for(const p of book){
   const b=out[p.bucket]??={n:0,loss:0,net:0};
   const v=p.net+p.u*(p.close-p.e)*p.d;
   b.n++;if(v<0)b.loss++;b.net+=v;sum+=v;
  }
  assert(Math.abs(sum+100-audit.eq)<1e-8);
  for(const b of Object.values(out))b.net=+b.net.toFixed(3);
  console.log(y,c.goldOnly,c.cost,+(sum.toFixed(2)),JSON.stringify(c.reentryAudit?require("./p89.cjs").summarize(book):c.failed==="meting"?require("./p85.cjs").split(book):out));
 }
}
module.exports={ledger};
