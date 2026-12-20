// Concept 82. Halveer het risico per markt op basis van eigen historie.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options,factor}=require('./proef.cjs');
const {api}=require('./motor.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
const base=require('fs').readFileSync(__dirname+'/gaps.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.cost===cost);
assert.equal(base.length,4);
const brakes=P.markets.map(m=>{
 const rec=[],days=new Set();
 const solo=api([{...m}]).P;
 phase(solo,0,end,1e9,{r:1,netRisk:true,noLimit:true,cost,eqCap:4.5/.7,rec});
 for(let i=60;i<rec.length;i++){
  const avg=rec.slice(i-60,i).reduce((s,x)=>s+x[1],0)/60;
  if(rec[i-1][1]<avg)days.add(rec[i][0]);
 }
 return days;
});
function test(y,separate){
 const s=stats(),annual=stats(),audit={},out=[],counts={};
 function config(st,key){
  const o=options(st),size=o.sz;
  o.sz=x=>{
   const d=Math.floor(x.t/DAY),old=factor.get(d)??1,local=brakes[x.mi].has(d)?.5:1;
   const k=key+'-'+P.markets[x.mi].name;
   const c=counts[k]??={equal:0,restore:0,reduce:0};
   c[local===old?'equal':local>old?'restore':'reduce']++;
   return size(x)*(separate&&(process.argv[5]!=="fase2"||key===5)?local/old:1);
  };
  return o;
 }
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 for(let q=0;q<61;q++){
  const t=a+DAY*Math.round((b-a)/DAY*q/60),until=t+90*DAY;
  let start=t,status='ok';
  for(const target of [10,5]){
   const x=start>=until?{res:0}:phase(P,at(start),until,target,config(s,target));
   if(x.res!==1){status=(target===10?'fase1':'fase2')+'-'+(x.why||'tijd');break}
   assert(x.days>=4&&x.t<until);
   start=(Math.floor(x.t/DAY)+1)*DAY;
  }
  out.push(status);
 }
 const r=phase(P,at(a),Math.min(Date.UTC(y+1,0,1),end),1e9,{...config(annual,'jaar'),audit});
 assert(Math.max(s.maxRisico,annual.maxRisico)<=.90000001);
 const totals={};
 for(const k of out)totals[k]=(totals[k]||0)+1;
 return {out,totals,s,annual,net:r.res===0?audit.eq-100:r.why,counts};
}
for(const row of base){
 const y=row.y,a=process.argv[5]==="fase2"?JSON.parse(require("fs").readFileSync(__dirname+"/markt82-"+cost+".jsonl","utf8").split("\n")[y-2023]).a:test(y,false),b=test(y,true);
 if(process.argv[5]==="fase2"){assert.equal(+b.net.toFixed(5),row.rendement);assert.equal(b.totals["fase1-tijd"],row.uitval["fase1-tijd"])}
 assert.deepEqual(a.totals,{ok:row.ok,...row.uitval});
 assert.equal(+a.net.toFixed(5),row.rendement);
 const transitions={};
 a.out.forEach((v,i)=>{const k=v+'>'+b.out[i];transitions[k]=(transitions[k]||0)+1});
 console.log(JSON.stringify({cost,y,transitions,a,b},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
