// Concept 128. Alleen afgesloten transacties en bestaande stops zijn bekend.
const DAY=86400000,H=3600000;
function adjust(rule,list,book,acct,when,counter,level){
 if(acct.target!==(rule==='firsttrend'?10:5)||!list.length)return list;
 const days=new Set();
 for(const p of book){
  days.add(Math.floor(p.t/DAY));
  if(days.size>4||days.size===4&&Math.floor(p.t/DAY)<Math.floor(when/DAY))return list;
 }
 if(rule==='catchup')return require('./herstel131.cjs').change(list,level,book,counter);
 if(rule==='morning'){
  const prev=book.findLast(p=>p.tag==='A'&&p.close!=null);
  if(!prev||prev.net+prev.u*prev.d*(prev.close-prev.e)>=0)return list;
  return list.map(d=>{
   if(d.tag!=='A')return d;
   counter.edits++;
   return {...d,risk:(d.risk??1)/2};
  });
 }
 if(rule==='trend'||rule==='firsttrend'||rule==='smaller'){
  const first=acct.pos.find(p=>p.tag==='T');
  if(!first||first.sl>=first.e)return list;
  if(rule==='smaller')return list.map(d=>{
   if(d.tag!=='T')return d;
   counter.edits++;
   return {...d,risk:(d.risk??1)/2};
  });
  return list.filter(d=>{
   if(d.tag!=='T')return true;
   counter.edits++;
   return false;
  });
 }
 throw Error('Onbekende variant');
}
function attach(m,rule,book,counter){
 const old=m.S;
 if(rule==='catchup')m.levels131??=require('./herstel131.cjs').prepare(m);
 m.S={...old,orders(B,i,c,acct){
  return adjust(rule,old.orders(B,i,c,acct),book,acct,B[i].t+H,counter,m.levels131?.[i]);
 }};
 return ()=>{m.S=old};
}
module.exports={adjust,attach};
if(require.main===module){
 const a=require('node:assert/strict');
 const list=[{tag:'A',risk:.8},{tag:'T',risk:.7}];
 const prev={tag:'A',d:-1,e:10,close:10,u:1,t:0,net:-.01};
 const pos=[{tag:'T',sl:9,e:10}];
 const f=(rule,book,t=DAY,target=5)=>adjust(rule,list,book,{pos,target},t,{edits:0});
 a.equal(f('morning',[prev])[0].risk,.4);
 a.equal(f('morning',[{...prev,close:9}]),list);
 a.equal(f('morning',[{...prev,close:undefined}]),list);
 a.equal(f('morning',[prev],DAY,10),list);
 const b=[0,0,1,3,7].map(n=>({...prev,t:n*DAY}));
 a.equal(f('morning',b,7*DAY)[0].risk,.4);
 a.equal(f('morning',b,8*DAY),list);
 a.deepEqual(f('trend',b,7*DAY),[list[0]]);
 a.deepEqual(f('smaller',b,7*DAY),[list[0],{tag:'T',risk:.35}]);
 a.equal(f('smaller',b,8*DAY),list);
 a.equal(f('trend',b,8*DAY),list);
 a.equal(f('firsttrend',b,7*DAY),list);
 a.deepEqual(f('firsttrend',b,7*DAY,10),[list[0]]);
 a.equal(f('firsttrend',b,8*DAY,10),list);
 pos[0].sl=10;
 a.equal(f('smaller',b,7*DAY),list);
 a.equal(f('trend',b,7*DAY),list);
 a.equal(list[0].risk,.8);
 console.log('Netto kosten, open positie, richting, daggrens en eerste stop OK');
}
