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
   const mode=line.match(/(?:omit|cross|replay|morning|health|bias)=(\w+)/)?.[1]||'basis';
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

const base=parse(basename,4).filter(g=>g.id.endsWith('M15'));
const all=base.concat(parse('p76-M15',6),parse('p77-M15',4),parse('p78-M15',6));
assert.equal(new Set(all.map(v=>v.id+v.mode)).size,all.length);
for(const {id,mode,scores,years} of all){
 const ref=base.find(v=>v.id===id);
 const delta=scores.map((n,j)=>n-ref.scores[j]);
 console.log(id,mode,scores.join('/'),'min',Math.min(...scores),'verschil',delta.join('/'),'jaar',years.join('/'));
}
const DAY=864e5,endT=Date.UTC(2026,11,19);
const disjoint=dates=>{
 let end=0,n=0;
 for(const t of dates)if(t>=end){n++;end=t+90*DAY}
 return n;
};
const dates=[];
for(let y=2023;y<=2026;y++){
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),endT-90*DAY);
 const starts=Array.from({length:61},(_,q)=>a+Math.round((b-a)/DAY*q/60)*DAY);
 assert.equal(new Set(starts).size,61);
 assert(starts.at(-1)+90*DAY<=endT);
 const overlap=starts.slice(1).map((t,j)=>90-(t-starts[j])/DAY);
 console.log(y,'gedeelde kalenderdagen buren',Math.min(...overlap),Math.max(...overlap),'maximaal disjunct',disjoint(starts));
 dates.push(...starts);
}
console.log('Samen maximaal disjunct',disjoint(dates));
