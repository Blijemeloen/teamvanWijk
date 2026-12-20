const assert=require('node:assert/strict'),fs=require('node:fs');
const basename='p70-resultaat';
const read=name=>fs.readFileSync(__dirname+'/'+name+'.txt','utf8').trim().split('\n');
function parse(name,n){
 const groups=[];
 let rows=[];
 for(const line of read(name)){
  if(/^202[3456] /.test(line)){
   assert.equal(+line.slice(0,4),2023+rows.length);
   const v=JSON.parse(line.slice(5));
   assert.equal(v.ok+Object.values(v.why).reduce((a,b)=>a+b,0),61);
   rows.push(v);
  }else if(line.includes('| 2023 ')){
   const id=(line.includes('cost=x3')?'x3':'high')+' '+line.match(/goldOnly=(M5|M15)/)[1];
   const mode=line.match(/(?:omit|cross|replay)=(\w+)/)?.[1]||'basis';
   const scores=rows.map(v=>v.ok);
   assert.equal(scores.length,4);
   assert.deepEqual(scores,[...line.matchAll(/\| 202[3456] (\d+)/g)].map(m=>+m[1]));
   groups.push({id,mode,scores,years:rows.map(v=>v.jaar)});
   rows=[];
  }
 }
 assert(!rows.length&&groups.length===n);
 return groups;
}
const base=parse(basename,4);
const all=base.concat(parse('p71-M15',6),parse('p71-M5',6),parse('p72-M15',6),parse('p73-M15',4));
assert.equal(new Set(all.map(v=>v.id+v.mode)).size,all.length);
for(const {id,mode,scores,years} of all){
 const ref=base.find(v=>v.id===id);
 const delta=scores.map((n,j)=>n-ref.scores[j]);
 console.log(id,mode,scores.join('/'),'min',Math.min(...scores),'verschil',delta.join('/'),'jaar',years.join('/'));
}
