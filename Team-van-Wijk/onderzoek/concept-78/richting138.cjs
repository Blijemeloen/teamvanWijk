// Concept 138. Geen verkoop A tegen een bestaande koop T in de eerste tien dagen.
const DAY=86400000,H=3600000;
function adjust(rule,list,acct,start,when,counter){
 if(acct.target!==10||when<start||when>=start+10*DAY)return list;
 if(!acct.pos.some(p=>p.tag==='T'&&p.d===1))return list;
 return list.filter(d=>{
  if(d.tag!=='A'||d.dir!==-1)return true;
  counter.edits++;
  counter.times.push(when);
  return false;
 });
}
function attach(m,rule,start,counter){
 const old=m.S;
 counter.times=[];
 m.S={...old,orders(B,i,c,acct){
  return adjust(rule,old.orders(B,i,c,acct),acct,start,B[i].t+H,counter);
 }};
 return ()=>{m.S=old};
}
module.exports={attach,adjust};
if(require.main===module){
 const a=require('node:assert/strict');
 const list=[{tag:'A',dir:-1},{tag:'T',dir:1},{tag:'A',dir:1}];
 const counter={edits:0,times:[]},pos=[{tag:'T',d:1}];
 const run=(target=10,when=DAY,open=pos)=>adjust('oppose',list,{target,pos:open},0,when,counter);
 a.deepEqual(run(),list.slice(1));
 a.equal(run(5),list);
 a.equal(run(10,DAY,[]),list);
 a.equal(run(10,10*DAY),list);
 a.deepEqual(run(10,10*DAY-H),list.slice(1));
 a.equal(run(10,DAY,[{tag:'T',d:-1}]),list);
 a.equal(counter.edits,2);
 a.equal(list.length,3);
 console.log('Richting, bestaand bezit, tien dagen en fasegrens OK');
}
