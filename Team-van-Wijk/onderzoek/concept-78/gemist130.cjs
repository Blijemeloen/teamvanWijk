// Concept 130. Achteraf gekoppeld, nooit een handelskeuze op grond van de einduitslag.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2];
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps'&&process.argv[6]==='fine');
function read(name){
 return fs.readFileSync(__dirname+'/'+name+'-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
}
const m15from=read('sluit98')[0].m15from;
const source=read('fijn111'),trial=read('deel125');
const s={...stats(),attempts:0,shortfall:0,expired:0,invalid:0,fills:0,maxFill:0,over:0,A:0,T:0,B:0};
function replay(row,cut){
 const t=Date.parse(row.date),from=t+row.first*DAY,until=t+90*DAY;
 assert(until<=end);
 const book=[],audit={};
 let atCut=0;
 const measure=(time,eq)=>{if(time<cut)atCut=eq-100};
 const x=from>=until?{res:0}:phase(P,at(from),until,5,{...options(s),book,measure,audit,settle:true,reserve:true,m15from,preplan:true,expireGold:true});
 assert.equal(x.res===1?'ok':'fase2-'+(x.why||'tijd'),row.status);
 if(x.res===1){
  assert(x.days>=4&&x.settled>=105);
  assert.equal(1+Math.floor((x.t-t)/DAY),row.both);
  if(x.t<cut)atCut=x.settled-100;
 }
 const before={A:0,T:0,B:0},after={A:0,T:0,B:0};
 let net=0;
 for(const p of book){
  const v=p.net+p.u*p.d*(p.close-p.e);
  (p.t<cut?before:after)[p.tag]+=v;
  net+=v;
 }
 const final=x.res===1?x.settled:(audit.eq??100);
 assert(Math.abs(final-net-100)<1e-7);
 return {start:new Date(from).toISOString().slice(0,10),ok:x.res===1,net,atCut,before,after};
}
for(const [i,y] of source.entries()){
 const rows=[];
 for(const [j,a] of y.rows.entries()){
  const b=trial[i].rows[j];
  assert.equal(a.date,b.date);
  if(!a.first||!b.first||a.first===b.first)continue;
  const [early,late]=a.first<b.first?[a,b]:[b,a];
  const cut=Date.parse(a.date)+late.first*DAY;
  rows.push({date:a.date,referenceFirst:a===early,delta:late.first-early.first,
    early:replay(early,cut),late:replay(late,cut)});
 }
 assert(!s.over&&s.maxRisico<=.9);
 console.log(JSON.stringify({y:y.y,cost,rows},(k,v)=>typeof v==='number'?+v.toFixed(7):v));
}
