// Concept 93. Doorlopend zonder selectie op challengesucces.
const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats:basic,options:config}=require('./proef.cjs');
function stats(){return {...basic(),expired:0,invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0}}
function options(s){return {...config(s),preplan:true,expireGold:true}}
const cost=process.argv[2];
assert(+process.argv[3]===3.5 && process.argv[4]==='gaps');
const start=Date.UTC(2023,0,1),stop=Date.UTC(2026,11,1);
for(const flatOnly of [false,true])for(const buffer of [0,2]){
 const s=stats(),months=new Map();
 const o={...options(s),r:.5,flatOnly,pays:[],payout:buffer!==null,pbuf:buffer??0,audit:{},
  measure(t,eq,paid){months.set(new Date(t).toISOString().slice(0,7),eq+paid)}};
 const x=phase(P,at(start),stop,1e9,o);
 if(x.res<0)months.delete(new Date(x.t).toISOString().slice(0,7));
 let prev=100,chain=0,longest=0;
 const net={};
 for(const [month,val] of months){
  net[month]=val-prev;
  chain=val<prev?chain+1:0;longest=Math.max(chain,longest);
  prev=val;
 }
 assert(s.maxRisico<=.400001);
 const a=Object.values(net).sort((a,b)=>a-b),n=a.length;
 if(x.res===0){
  assert.equal(n,47);
  assert(Math.abs(a.reduce((u,v)=>u+v,100)-o.audit.eq-(o._paid||0))<1e-7);
 }
 const intervals=o.pays.map(p=>p.interval).sort((a,b)=>a-b);
 assert(o.pays.every(p=>p.interval>=14&&p.amount>0&&(!flatOnly||p.open===0)));
 assert(Math.abs(o.pays.reduce((sum,p)=>sum+p.amount,0)-(o._paid||0))<1e-8);
 if(!flatOnly){
  const ref=require('fs').readFileSync(__dirname+'/door92-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse).find(x=>x.buffer===buffer);
  assert.deepEqual(Object.values(net).map(x=>+x.toFixed(5)),Object.values(ref.net));
 }
 const count=intervals.length;
 const timing={count,open:o.pays.filter(p=>p.open).length,deferred:o.deferred||0,cancelled:o.cancelled||0,
  first:o.pays[0]?.dy-start/DAY,median:(intervals[count>>1]+intervals[(count-1)>>1])/2,
  max:intervals.at(-1),tail:stop/DAY-o.pays.at(-1)?.dy};
 console.log(JSON.stringify({cost,buffer,flatOnly,timing,pays:o.pays,failed:x.why||false,paid:o._paid||0,equity:o.audit.eq,s,n,
  median:(a[n>>1]+a[(n-1)>>1])/2,mean:(prev-100)/n,negative:a.filter(v=>v<0).length,
  longest,five:a.filter(v=>v>=5).length,worst:a[0],net},(k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
