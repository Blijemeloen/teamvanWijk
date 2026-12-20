const assert=require('node:assert/strict'),fs=require('node:fs');
for(const cost of ['high','x3']){
 const rows=fs.readFileSync(__dirname+'/'+cost+'.jsonl','utf8').trim().split('\n').map(l=>JSON.parse(l));
 assert.equal(rows.length,12);
 for(const cap of [3,3.5,4]){
  const ys=rows.filter(v=>v.cap===cap);
  assert.deepEqual(ys.map(v=>v.y),[2023,2024,2025,2026]);
  let dag=0,totaal=0,max=0,verlies=0;
  for(const v of ys){
   assert.equal(v.cost,cost);
   assert.equal(v.ok+Object.values(v.uitval).reduce((a,b)=>a+b,0),61);
   for(const [k,n] of Object.entries(v.uitval))if(!k.endsWith('tijd'))verlies+=n;
   for(const s of [v.challenge,v.jaar]){
    dag=Math.max(dag,s.dag);totaal=Math.max(totaal,s.totaal);max=Math.max(max,s.maxRisico);
   }
  }
  assert(max<=.9);
  const scores=ys.map(v=>v.ok);
  console.log(cost,cap,scores.join('/'),'min',Math.min(...scores),'som',scores.reduce((a,b)=>a+b),
   'grensuitval starts',verlies,'jaar',ys.map(v=>v.rendement).join('/'),'dag',dag,'totaal',totaal,'risico',max);
 }
}
