// Controleer alle starttellingen en zet uitsluitend volledige vaste regels naast elkaar.
const fs=require('node:fs'),assert=require('node:assert/strict');
function read(n,expected){
 const rows=fs.readFileSync(__dirname+'/p'+n+'-resultaat.txt','utf8').trim().split('\n');
 const data=[],buf=[];
 for(const line of rows){
  if(/^202[3456] /.test(line)){
   assert.equal(Number(line.slice(0,4)),2023+buf.length);
   const v=JSON.parse(line.slice(5));
   assert.equal(v.ok+Object.values(v.why).reduce((a,b)=>a+b,0),61);
   buf.push(v);
  }else if(line.includes('| 2023 ')){
   assert.equal(buf.length,4);
   const totals=buf.map(v=>v.ok);
   assert.deepEqual(totals,[...line.matchAll(/\| 202[3-6] (\d+)/g)].map(m=>Number(m[1])));
   data.push({totals,annual:buf.map(v=>v.jaar)});
   buf.length=0;
  }
 }
 assert.equal(buf.length,0);
 assert.equal(data.length,expected);
 return data;
}
const base=read(51,2),gold=read(54,4),market=read(59,4),solo=read(61,6),cost=read(62,6),limit=read(63,4);
function compare(label,a,b){
 const delta=b.totals.map((v,i)=>v-a.totals[i]);
 console.log(label,'basis',a.totals.join('/'),'proef',b.totals.join('/'),'verschil',delta.join('/'),'som verschil',delta.reduce((x,y)=>x+y,0),'jaar proef',b.annual.join('/'));
}
for(let j=0;j<2;j++){
 const tf=j?'M5':'M15';
 compare(tf+' high',gold[2*j],solo[3*j]);
 compare(tf+' x3',solo[3*j+2],solo[3*j+1]);
}
const labels=['high','spread','commissie','slip','x3'];
const pairs=[[base[0],market[0]],[cost[0],cost[1]],[cost[2],cost[3]],[cost[4],cost[5]],[base[1],market[2]]];
pairs.forEach(([a,b],i)=>compare('mix '+labels[i],a,b));
limit.forEach((v,i)=>compare('markt vs limiet '+(i%2?.5:.25)+(i<2?' high':' x3'),market[i<2?0:2],v));
