const assert=require('node:assert/strict'),fs=require('node:fs');
const read=f=>fs.readFileSync(__dirname+'/'+f+'.txt','utf8').trim().split('\n');
const ref=new Map();
for(const name of ['p70-resultaat','p80-M15','p82-M15']){
 const rows=[];
 const seen=new Set();
 for(const line of read(name)){
  if(/^202[3456] /.test(line)){
   assert.equal(+line.slice(0,4),2023+rows.length);
   const v=JSON.parse(line.slice(5));
   assert.equal(v.ok+Object.values(v.why).reduce((a,b)=>a+b,0),61);
   rows.push(v);
  }else if(line.includes('| 2023 ')){
   const id=line.match(/goldOnly=(M5|M15)/)[1]+' '+(line.includes('cost=x3')?'x3':'high');
   const mode=line.match(/(?:shape|pyramid)=(\w+)/)?.[1]||'basis';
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
 assert.equal(seen.size,name==="p70-resultaat"?4:6);
}
assert.equal(ref.size,16);
for(const line of read('p81-resultaat')){
 const [y,tf,cost,total,json]=line.split(' '),key=[y,tf,cost].join(' ');
 assert.equal(ref.get(key),+total);
 ref.delete(key);
 const b=JSON.parse(json);
 const extra=b.T2.net+b.T3.net+b.T4.net;
 assert(Math.abs(b.T1.net+extra+b.A.net+b.V.net-total)<.009);
 console.log(key,'bijgekocht',extra.toFixed(3),'totaal',total);
}
assert.equal(ref.size,0);
