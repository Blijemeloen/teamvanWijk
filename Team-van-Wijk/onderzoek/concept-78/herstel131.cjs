// Concept 131. Na een gesloten uitbraak en zes uren onder de top.
const H=3600000;
function trigger(B,i,complete){
 if(i<71)return null;
 let prior=-Infinity,peak=-Infinity,recent=-Infinity,confirmed=false;
 for(let j=i-71;j<=i;j++){
  const b=B[j];
  if(!complete.has(b.t))return null;
  if(j>i-71){
   const gap=(b.t-B[j-1].t)/H;
   if(gap!==1&&!(gap===2&&new Date(b.t).getUTCHours()===1)){
    if(j>i-24||gap<48||gap>52||new Date(b.t).getUTCDay()!==1)return null;
   }
  }
  if(j<=i-24)prior=Math.max(prior,b.h);
  else if(j<=i-6){
   peak=Math.max(peak,b.h);
   if(b.c>prior)confirmed=true;
  }else recent=Math.max(recent,b.h);
 }
 return confirmed&&B[i].c>prior&&recent<peak?recent:null;
}
function prepare(m){
 const times=new Set(m.M.map(b=>b.t));
 const full=new Set(m.H.filter(b=>[0,1,2,3].every(k=>times.has(b.t+k*H/4))).map(b=>b.t));
 return m.H.map((_,i)=>trigger(m.H,i,full));
}
function change(list,level,book,counter){
 if(level==null||book.some(p=>p.tag==='T'))return list;
 return list.map(d=>{
  if(d.tag!=='T'||d.type!=='stop'||d.dir!==1||level>=d.px)return d;
  counter.edits++;
  return {...d,px:level,sl:level-(d.px-d.sl),catchup:true};
 });
}
module.exports={trigger,prepare,change};
if(require.main===module){
 const a=require('node:assert/strict');
 const bars=Array.from({length:72},(_,i)=>({t:i*H,h:i<48?100:i<66?108:104,c:i<48?99:102}));
 const full=new Set(bars.map(x=>x.t));
 a.equal(trigger(bars,71,full),104);
 a.equal(trigger([...bars,{h:200,c:190,t:72*H}],71,full),104);
 for(const [i,p] of [[71,{c:100}],[70,{h:108}],[69,{t:80*H}]]){
  a.equal(trigger(bars.map((b,k)=>k===i?{...b,...p}:b),71,full),null);
 }
 full.delete(9*H);a.equal(trigger(bars,71,full),null);
 const list=[{tag:'T',type:'stop',dir:1,px:108,sl:102,risk:.7}],counter={edits:0};
 a.equal(change(list,104,[{tag:'T'}],counter),list);
 const [d]=change(list,104,[],counter);
 a.equal(d.px,104);a.equal(d.sl,98);a.equal(d.risk,.7);a.equal(counter.edits,1);
 console.log('Uitbraak, terugval, gegevens, toekomst, stopafstand en eerste order OK');
}
