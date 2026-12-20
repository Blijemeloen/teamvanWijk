// Terugkeer uit de staart van de verdeling van de uursloten van de vorige handelsdag.
const assert=require('node:assert/strict');
const DAY=86400000,HR=3600000;
function value(mode){
 assert(['terug','door'].includes(mode));
 return {tag:'V',init(B){
  const events=new Map();
  let day,closes=[],lo,hi,mid,used;
  for(let i=0;i<B.length;i++){
   const b=B[i],d=Math.floor(b.t/DAY);
   if(day!==d){
    used=closes.length<18||d-day>4;
    if(!used){
     closes.sort((x,y)=>x-y);
     const q=f=>closes[Math.floor(f*(closes.length-1))];
     lo=q(.2);hi=q(.8);mid=q(.5);
     used=!(lo<mid&&mid<hi);
    }
    day=d;closes=[];
   }
   closes.push(b.c);
   if(used||closes.length<2||b.t-B[i-1].t!==HR||b.t%DAY>=21*HR)continue;
   const prev=B[i-1].c;
   let dir=0;
   if(mode==='terug'){
    if(prev<lo&&b.c>=lo&&b.c<mid)dir=1;
    if(prev>hi&&b.c<=hi&&b.c>mid)dir=-1;
   }else{
    if(prev>hi&&b.c>prev)dir=1;
    if(prev<lo&&b.c<prev)dir=-1;
   }
   if(!dir)continue;
   const dist=(hi-lo)/2,tp=mode==='terug'?mid:b.c+dir*2*dist;
   if(dir*(tp-b.c)<.5*dist)continue;
   events.set(i,{dir,type:'mkt',sl:b.c-dir*dist,tp,tag:'V'});
   used=true;
  }
  return events;
 },orders(B,i,s,acct){
  if(!s.has(i)||acct.pos.some(p=>p.tag==='V'))return [];
  return [{...s.get(i)}];
 }};
}
module.exports={value};
if(require.main===module){
 const rows=Array.from({length:24},(_,i)=>({t:i*HR,c:100+i}));
 const bars=(a,b)=>rows.concat([{t:DAY,c:a},{t:DAY+HR,c:b}]);
 const s=value('terug');
 assert.equal(s.init(bars(102,104)).get(25).tp,111);
 assert.equal(s.init(bars(121,118)).get(25).dir,-1);
 assert.equal(value('door').init(bars(102,101)).get(25).dir,-1);
 assert(!s.init(bars(102,104).slice(12)).size);
 assert.deepEqual(s.init(bars(102,104)),s.init(bars(102,104).concat({t:DAY+2*HR,c:999})));
 console.log('Richting, mediaan, korte handelsdag en afkapping OK');
}
