// Concept 95. Netto per goudtrend van eerste T tot alle T-posities gesloten zijn.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps');
for(const delayTrend of [false,true]){
 const name=(delayTrend?'traag95-':'verval90-')+cost+'.jsonl';
 const refs=require('fs').readFileSync(__dirname+'/'+name,'utf8').trim().split('\n').map(JSON.parse);
 assert.equal(refs.length,4);
 for(const {y,rendement} of refs){
  const s={...stats(),skippedBars:0,expired:0,invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0};
  const book=[],audit={},groups=[];
  const x=phase(P,at(Date.UTC(y,0,1)),Math.min(end,Date.UTC(y+1,0,1)),1e9,
   {...options(s),preplan:true,expireGold:true,delayTrend,book,audit});
  assert.equal(x.res,0);
  let all=0,trend=0;
  for(const p of book){
   const net=p.net+p.u*p.d*(p.close-p.e);
   all+=net;
   if(p.tag!=='T')continue;
   if(p.bucket==='T1')groups.push({start:new Date(p.t).toISOString().slice(0,10),n:0,net:0});
   groups.at(-1).n++;groups.at(-1).net+=net;trend+=net;
  }
  assert(Math.abs(all+100-audit.eq)<1e-6&&Math.abs(all-rendement)<1e-5);
  groups.sort((a,b)=>b.net-a.net);
  const top=groups.slice(0,3);
  console.log(JSON.stringify({cost,y,delayTrend,all,trend,count:groups.length,
   residual:all-top.reduce((v,g)=>v+g.net,0),top},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
 }
}
