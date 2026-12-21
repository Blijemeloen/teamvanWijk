// Concept 127. Speel alleen fase 2 opnieuw, vanaf dezelfde dag met dezelfde einddatum.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2],shift=process.argv[7]==='shift';
assert(+process.argv[3]===3.5&&process.argv[4]==='gaps'&&process.argv[6]==='fine');
const read=name=>fs.readFileSync(__dirname+'/'+name+'-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
const m15from=read('sluit98')[0].m15from;
const refs=read(shift?'normal114':'fijn111');
assert.deepEqual(refs.map(r=>r.y),[2023,2024,2025,2026]);
function replay(start,until,s,rule){
 const book=[],early=[],days=new Set();
 let i=0;
 function measure(t,eq){
  const day=Math.floor(t/DAY);
  while(i<book.length)days.add(Math.floor(book[i++].t/DAY));
  if(!days.has(day)||days.size>4)return;
  const x={day:day-start/DAY+1,equity:eq-100,n:book.length,A:0,T:0,B:0};
  for(const p of book){
   const m=P.markets[p.m];
   const price=p.close??(m._b.c+(p.d<0?m._s:0));
   x[p.tag]+=p.net+p.d*p.u*(price-p.e);
  }
  assert(Math.abs(x.A+x.T+x.B-x.equity)<1e-7);
  early[days.size-1]=x;
 }
 const o={...options(s),book,measure,settle:true,reserve:true,m15from,preplan:true,expireGold:true};
 const counter={edits:0};
 if(rule==='protect'||rule==='both'){
  const original=o.sz;
  o.protect132={triggered:false};
  o.sz=input=>original(input)*(o.protect132.triggered&&input.bal>=105?.1:1);
 }
 const restore=['base','protect'].includes(rule)?null:require('./start128.cjs').attach(P.markets[0],rule==='both'?'trend':rule,book,counter);
 const result=start>=until?{res:0}:phase(P,at(start),until,5,o);
 if(restore)restore();
 if(o.protect132?.triggered){
  counter.edits++;
  assert(o.protect132.days>=1&&o.protect132.days<4);
 }
 const adjusted=book.filter(p=>p.catchup);
 if(adjusted.length){
  assert(rule==='catchup'&&adjusted.length===1&&adjusted[0]===book.find(p=>p.tag==='T'));
  assert(new Set(book.filter(p=>p.t<=adjusted[0].t).map(p=>Math.floor(p.t/DAY))).size<=4);
 }
 if(result.res===1){
  assert(result.settled>=105&&result.days>=4&&result.t<until);
  assert.equal(early.length,4);
 }
 return {early,...(adjusted.length?{adjusted:adjusted[0].t}:{}),edits:rule==='base'?undefined:counter.edits,status:result.res===1?'ok':'fase2-'+(result.why||'tijd'),
  duration:result.res===1?1+Math.floor((result.t-start)/DAY):undefined};
}
for(const rule of process.argv[5].split(',')){
assert(['base','morning','trend','catchup','protect','both','smaller'].includes(rule));
for(const ref of refs){
 const {y}=ref;
 assert.equal(ref.shift,shift);assert.equal(ref.mode,'stil');
 assert.deepEqual(ref.feed,P.feed);assert.deepEqual(ref.hours,P.hourAudit);
 assert(ref.rows.length===61&&ref.cost===cost&&!ref.extend&&!ref.restart);
 const s={...stats(),attempts:0,shortfall:0,expired:0,invalid:0,fills:0,maxFill:0,over:0,A:0,T:0,B:0,events:[]};
 const rows=[];
 for(const [q,prev] of ref.rows.entries()){
  const {date,first}=prev,t=Date.parse(date);
  const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
  assert.equal(t,a+DAY*(Math.round((b-a)/DAY*q/60)+(shift?(q===60?-1:2):0)));
  const until=t+90*DAY;
  assert(until<=end);
  if(!first){assert.equal(prev.status,'fase1-tijd');rows.push({date,status:prev.status});continue}
  const start=t+first*DAY;
  const r=replay(start,until,s,rule);
  const row={date,first,start:new Date(start).toISOString().slice(0,10),left:90-first,...r};
  if(r.duration)row.both=first+r.duration;
  if(rule==='base'){
   assert.equal(prev.status,row.status);assert.equal(prev.both,row.both);
  }
  rows.push(row);
 }
 assert(s.maxRisico<=.90000001);
 console.log(JSON.stringify({y,cost,rule,shift,ok:rows.filter(r=>r.status==='ok').length,s,rows},
   (k,v)=>typeof v==='number'?+v.toFixed(6):v));
}
}
