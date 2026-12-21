// Concept 140. Vervang de ochtendorder door één uur wachten op een uitbraak.
const H=3600000,DAY=24*H;
function decide(list,acct,start,b,quotes,spread,counter){
 const when=b.t+H;
 if(acct.target!==10||when<start||when>=start+10*DAY)return list;
 return list.flatMap(d=>{
  if(d.tag!=='A'||d.type!=='mkt')return [d];
  counter.edits++;counter.times.push(when);
  if(![0,1,2,3].every(k=>quotes.has(b.t+k*H/4)))return [];
  const s=spread(quotes.get(when-H/4));
  const px=d.dir>0?b.h+s:b.l;
  const last=d.dir>0?b.c+s:b.c;
  if(!(d.dir*(px-last)>0&&d.dir*(d.tp-px)>0&&d.dir*(px-d.sl)>0))return [];
  counter.proposals++;
  return [{...d,px,type:'stop'}];
 });
}
function attach(m,start,counter,quotes,C){
 const old=m.S;
 counter.times=[];counter.proposals=0;
 const spread=q=>m.cfg.sp(q)*C.k;
 m.S={...old,orders(B,i,c,acct){
  return decide(old.orders(B,i,c,acct),acct,start,B[i],quotes,spread,counter);
 }};
 return ()=>{m.S=old};
}
module.exports={attach,decide};
if(require.main===module){
 const a=require('node:assert/strict');
 const b={t:0,h:103,l:97,c:100};
 const q=new Map([0,1,2,3].map(i=>[i*H/4,{}]));
 const c={edits:0,times:[],proposals:0};
 for(const dir of [1,-1]){
  const d={tag:'A',dir,type:'mkt',sl:100-5*dir,tp:100+10*dir,risk:.8};
  const f=(target=10,bar=b,order=d)=>decide([order],{target},0,bar,q,()=>.5,c);
  a.deepEqual(f(),[{...d,type:'stop',px:dir===1?103.5:97}]);
  a.deepEqual(f(5),[d]);
  a.deepEqual(f(10,{...b,t:10*DAY-H}),[d]);
  a.deepEqual(f(10,b,{...d,tp:100+2*dir}),[]);
  a.deepEqual(f(10,{...b,c:dir===1?103:97}),[]);
  q.delete(0);a.deepEqual(f(),[]);q.set(0,{});
 }
 a.equal(c.proposals,2);
 console.log('Koop, verkoop, doel, klok, onvolledig uur en fase OK');
}
