// Concept 84. Bij afnemende richtingsefficiëntie meer afstand tussen goudorders in fase 1.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
const reference=require('fs').readFileSync(__dirname+'/markt82-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(reference.length,4);
const gold=P.markets[0],original=gold.S.orders;
assert.equal(gold.name,'XAU');
function efficiency(B,i){
 let path=0;
 for(let j=i-23;j<=i;j++)path+=Math.abs(B[j].c-B[j-1].c);
 return path?(B[i].c-B[i-24].c)/path:0;
}
let adjusted=0;
function wider(B,i,c,acct){
 const orders=original.call(this,B,i,c,acct);
 if(acct.target===10&&i>=48&&acct.pos.some(p=>p.tag==='T')&&efficiency(B,i)<efficiency(B,i-24)){
  for(const o of orders)if(o.tag==='T'){
   assert(o.dir===1&&o.type==='stop');
   const atr=(o.px-o.sl)/3;
   o.px+=atr;o.sl+=atr;adjusted++;
  }
 }
 return orders;
}
function test(y,change){
 gold.S.orders=change?wider:original;adjusted=0;
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 const rows=[],s=stats();
 for(let q=0;q<61;q++){
  const t=a+DAY*Math.round((b-a)/DAY*q/60),until=t+90*DAY;
  let start=t;
  const row={date:new Date(t).toISOString().slice(0,10),status:'ok'};
  for(const target of [10,5]){
   const audit={};
   const x=start>=until?{res:0}:phase(P,at(start),until,target,{...options(s),audit});
   if(x.res!==1){
    row.status=(target===10?'fase1':'fase2')+'-'+(x.why||'tijd');
    row.peak=(audit.peak??100)-100;row.net=(audit.eq??100)-100;break;
   }
   assert(x.days>=4&&x.t<until);
   const next=(Math.floor(x.t/DAY)+1)*DAY;
   if(target===10)row.left=(until-next)/DAY;
   else row.used=(next-t)/DAY;
   start=next;
  }
  rows.push(row);
 }
 assert(s.maxRisico<=.9);
 return {s,adjusted,rows};
}
for(const {y,a} of reference){
 const base=test(y,false);
 assert.deepEqual(base.rows.map(r=>r.status),a.out);
 const variant=test(y,true);
 console.log(JSON.stringify({y,cost,base,variant},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
