const assert=require('node:assert/strict'),fs=require('node:fs');
const read=f=>fs.readFileSync(__dirname+'/'+f+'.txt','utf8').trim().split('\n');
const comparisons=new Map();
function parse(file,count){
 const rows=[];
 let n=0;
 for(const line of read(file)){
  if(/^202[3456] /.test(line)){
   assert.equal(+line.slice(0,4),2023+rows.length);
   const v=JSON.parse(line.slice(5));
   assert.equal(v.ok+Object.values(v.why).reduce((a,b)=>a+b,0),61);
   rows.push(v);
  }else if(line.includes('| 2023 ')){
   const id=line.match(/goldOnly=(M5|M15)/)[1]+' '+(line.includes('cost=x3')?'x3':'high');
   const mode=line.match(/reentry=(\w+)/)?.[1]||line.match(/failed=(\w+)/)?.[1]||'basis';
   const scores=rows.map(v=>v.ok);
   assert.equal(scores.length,4);
   assert.deepEqual(scores,[...line.matchAll(/\| 202[3456] (\d+)/g)].map(m=>+m[1]));
   if(!comparisons.has(id))comparisons.set(id,new Map());
   const bucket=comparisons.get(id);
   assert(!bucket.has(mode));
   bucket.set(mode,{scores,years:rows.map(v=>v.jaar)});
   n++;rows.length=0;
  }
 }
 assert(!rows.length&&n===count);
}
parse('p70-resultaat',4);
for(const tf of ['M15','M5']){
 parse('p84-'+tf,6);
 parse('p90-'+tf,4);
 parse('p92-'+tf,2);
}
const seen=new Set();
for(const line of read('p89-resultaat')){
 const [y,tf,cost,total,json]=line.split(' '),id=tf+' '+cost,v=JSON.parse(json);
 assert.equal(comparisons.get(id).get('twee').years[y-2023],+total);
 assert(v.loss<=v.same&&v.same<=v.exit&&v.exit<=v.series);
 seen.add(y+' '+id);
}
assert.equal(seen.size,16);
for(const [id,bucket] of comparisons){
 for(const mode of ['basis','twee','dag','top','proef']){
  const {scores,years}=bucket.get(mode);
  const delta=scores.map((v,i)=>v-bucket.get('twee').scores[i]);
  console.log(id,mode,scores.join('/'),'min',Math.min(...scores),'vs twee',delta.join('/'),'jaar',years.join('/'));
 }
}
