// Concept 107. Doorrekening vanaf de eerstvolgende dag na gesloten saldo uit ronde 103.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats:basic,options:config}=require('./proef.cjs');
function stats(){return {...basic(),expired:0,invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0}}
function options(s){return {...config(s),preplan:true,expireGold:true}}
const cost=process.argv[2];
assert(+process.argv[3]===3.5 && process.argv[4]==='gaps');
const source=process.argv[5]||'stil103';
const filter162=process.argv[7]==='stopRisk'?'stopRisk':'both';
assert(['stil103','fijn111','door113','keten135','context151','learn162'].includes(source));
assert.equal(source!=='stil103',!!P.fineUntil);
const data=require('fs').readFileSync(__dirname+'/'+source+'-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.mode==='stil'&&(source!=='learn162'||x.kind===filter162)&&(source!=='context151'||x.kind==='pair'));
assert.deepEqual(data.map(x=>x.y),[2023,2024,2025,2026]);
if(P.fineUntil)for(const x of data){
 assert.deepEqual(x.feed,P.feed);
 assert.deepEqual(x.hours,P.hourAudit);
 assert.equal(!!x.combined,['keten135','context151','learn162'].includes(source));
 assert(!x.shift&&!x.extend&&!!x.restart===(source==='door113'));
}
const starts=[];
for(const {y,rows,ok} of data){
 assert.equal(rows.length,61);
 assert.equal(rows.filter(x=>x.status==='ok').length,ok);
 for(const [q,x] of rows.entries()){
  const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
  const t=a+DAY*Math.round((b-a)/DAY*q/60);
  assert.equal(t,Date.parse(x.date));
  if(x.status!=='ok')continue;
  assert(x.first>=4&&x.both>=x.first+4&&x.both<=90);
  starts.push(t+x.both*DAY);
 }
}
const passed=starts.length;
for(const horizon of [90,365]){
 const eligible=starts.filter(t=>t+horizon*DAY<=end);
 const late=passed-eligible.length,dates=new Set(eligible);
 const periods=Math.floor(horizon/30);
function summary(v){
 const a=v.slice().sort((x,y)=>x-y),n=a.length;
 return {n,median:(a[n>>1]+a[(n-1)>>1])/2,negative:a.filter(x=>x<0).length,
  five:a.filter(x=>x>=5).length,worst:a[0]};
}
for(const buffer of [0,2,null]){
 const r=.5,payout=buffer!==null;
 const s=stats(),rows=[],blocks=[],calendar=[];
 for(const start of [...dates].sort((a,b)=>a-b)){
  const until=start+horizon*DAY;
  const row={start:new Date(start).toISOString().slice(0,10),net:[],months:{}};
  const points=new Map([[start,100]]);
  for(let m=1;m<=periods;m++)points.set(start+m*30*DAY,null);
  const d=new Date(start),months=[];
  for(let m=d.getUTCMonth()+(d.getUTCDate()===1?0:1);;m++){
   const a=Date.UTC(d.getUTCFullYear(),m,1),b=Date.UTC(d.getUTCFullYear(),m+1,1);
   if(b>until)break;
   months.push([a,b]);
   if(a>start)points.set(a,null);
   points.set(b,null);
  }
  const limits=[...points.keys()].sort((a,b)=>a-b);
  let i=1,total=100;
  const measure=(t,eq,paid)=>{
   while(i<limits.length&&limits[i]<=t)points.set(limits[i++],total);
   total=eq+paid;
  };
  const o={...options(s),r,payout,flatOnly:true,pbuf:buffer??0,pays:[],measure,audit:{}};
  const x=phase(P,at(start),until,1e9,o);
  if(x.res<0){row.fail=x.why;row.day=1+Math.floor((x.t-start)/DAY)}
  else assert.equal(total,o.audit.eq+(o._paid||0));
  const stop=x.res<0?x.t:until;
  while(i<limits.length&&limits[i]<=stop)points.set(limits[i++],total);
  row.paid=o._paid||0;
  row.firstPay=o.pays.length?o.pays[0].dy-start/DAY:null;
  row.count=o.pays.length;
  assert(o.pays.every(p=>!p.open&&p.amount>0&&p.interval>=14));
  assert(Math.abs(o.pays.reduce((v,p)=>v+p.amount,0)-row.paid)<1e-8);
  if(x.res===0)row.full=total-100;
  for(let m=1;m<=periods;m++){
   const b=start+m*30*DAY;
   if(b>stop)break;
   const net=points.get(b)-points.get(b-30*DAY);
   blocks.push(net);row.net.push(net);
  }
  if(x.res===0&&horizon===90)assert(Math.abs(row.net.reduce((a,b)=>a+b,100)-total)<1e-8);
  for(const [a,b] of months)if(b<=stop){
   const net=points.get(b)-points.get(a);
   row.months[new Date(a).toISOString().slice(0,7)]=net;
   calendar.push(net);
  }
  rows.push(row);
 }
 assert(s.maxRisico<=.400001&&s.fills>0);
 console.log(JSON.stringify({filter162:filter162==='stopRisk'?filter162:undefined,source:P.fineUntil?source:undefined,cost,horizon,buffer,r,payout,passed,late,unique:dates.size,failed:rows.filter(x=>x.fail).length,
  full:summary(rows.filter(x=>!x.fail).map(x=>x.full)),withdrawals:rows.filter(x=>x.paid>0).length,s,blocks:summary(blocks),calendar:summary(calendar),
  distinct:new Set(rows.flatMap(x=>Object.keys(x.months))).size,rows},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
}
