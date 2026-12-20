const assert=require('node:assert/strict'),fs=require('node:fs');
const read=f=>fs.readFileSync(__dirname+'/'+f+'.txt','utf8').trim().split('\n');
const ref=new Map();
for(const name of ['p70-resultaat','p84-M15','p84-M5','p86-M15']){
 const rows=[],seen=new Set();
 for(const line of read(name)){
  if(/^202[3456] /.test(line)){
   assert.equal(+line.slice(0,4),2023+rows.length);
   const v=JSON.parse(line.slice(5));
   assert.equal(v.ok+Object.values(v.why).reduce((a,b)=>a+b,0),61);
   rows.push(v);
  }else if(line.includes('| 2023 ')){
   const id=line.match(/goldOnly=(M5|M15)/)[1]+' '+(line.includes('cost=x3')?'x3':'high');
   const mode=line.match(/(?:failed|strength)=(\w+)/)?.[1]||'basis';
   assert.equal(rows.length,4);
   assert(!seen.has(id+mode));seen.add(id+mode);
   const scores=rows.map(v=>v.ok);
   assert.deepEqual(scores,[...line.matchAll(/\| 202[3456] (\d+)/g)].map(m=>+m[1]));
   if(mode==='basis')rows.forEach((v,i)=>ref.set((2023+i)+' '+id,v.jaar));
   console.log(id,mode,scores.join('/'),'min',Math.min(...scores),'jaar',rows.map(v=>v.jaar).join('/'));
   rows.length=0;
  }
 }
 assert(!rows.length);
 assert.equal(seen.size,name.startsWith('p84')?6:4);
}
const old=new Map(read('p81-resultaat').map(l=>[l.split(' ').slice(0,3).join(' '),JSON.parse(l.split(' ')[4])]));
for(const line of read('p85-resultaat')){
 const [y,tf,cost,total,json]=line.split(' '),key=[y,tf,cost].join(' ');
 assert.equal(ref.get(key),+total);
 ref.delete(key);
 const b=JSON.parse(json),a=old.get(key);
 assert.equal(a.T1.n,b.sterk.n+b.zwak.n);
 assert.equal(a.T2.n+a.T3.n+a.T4.n,b.sterk.extra+b.zwak.extra);
 assert(Math.abs(a.T1.net+a.T2.net+a.T3.net+a.T4.net-b.sterk.net-b.zwak.net)<.0031);
 console.log(key,'sterk',b.sterk.net,'zwak',b.zwak.net);
}
assert.equal(ref.size,0);
