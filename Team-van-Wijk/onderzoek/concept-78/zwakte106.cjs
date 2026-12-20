// Concept 106. Alleen eerdere handelsdagen met minstens 18 H1-balken.
const DAY=864e5;
function weak(H){
 const map=new Map(),out=new Set();
 for(const b of H){
  const day=Math.floor(b.t/DAY);
  const x=map.get(day)||{n:0};
  x.n++;x.last=b.c;map.set(day,x);
 }
 const history=[];
 for(const [day,x] of map){
  if(x.n<18)continue;
  if(history.length>=5){
   const prior=history.slice(-5).sort((a,b)=>a-b);
   if(x.last<prior[2]&&x.last<history.at(-1))out.add(day+1);
  }
  history.push(x.last);
 }
 return out;
}
module.exports={weak};
if(require.main===module){
 const a=require('node:assert/strict');
 const bars=[10,11,12,13,14,9,20].flatMap((c,d)=>Array.from({length:18},(_,h)=>({t:d*DAY+h*36e5,c})));
 a.deepEqual([...weak(bars)],[6]);
 a.deepEqual([...weak(bars.slice(0,108))],[6]);
 a.equal(weak(bars.slice(0,107)).size,0);
}
