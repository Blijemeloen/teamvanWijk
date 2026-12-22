// Concept 147. Eén extra bron per proef, alle overige regels van keten135 gelijk.
const assert=require('node:assert/strict');
const H=3600000;
function apply(list,features,kind,counter,t){
 return list.map(x=>{
  if(x.tag!=='A')return x;
  counter.seen++;
  const f=kind==='flat'&&features?.buy?true:features?.buy?features[x.dir>0?'buy':'sell'][kind]:features?.[kind];
  if(f==null){counter.missing++;return x}
  if(!(typeof f==='boolean'?f:f*x.dir<0))return x;
  counter.edits++;
  counter.times.push(t);
  return {...x,risk:(x.risk??1)/2};
 });
}
function attach(m,table,kind,counter){
 const old=m.S;
 Object.assign(counter,{edits:0,seen:0,missing:0,times:[]});
 m.S={...old,orders(B,i,c,acct){
  const list=old.orders(B,i,c,acct);
  if(acct.target!==10||!list.length)return list;
  const when=B[i].t+H;
  return apply(list,table.get(when),kind,counter,when);
 }};
 return ()=>{m.S=old};
}
module.exports={attach,apply};
if(require.main===module){
 const input=[{tag:'T',dir:-1,risk:.7},{tag:'A',dir:1,risk:.8}];
 const m={S:{orders(){return input}}},b=[{t:0}],c={};
 const undo=attach(m,new Map([[H,{ticks:-1}],[2*H,{ticks:1}]]),'ticks',c);
 const run=target=>m.S.orders(b,0,{}, {target});
 assert.equal(run(5),input);
 assert.deepEqual(run(10).map(p=>p.risk),[.7,.4]);
 assert.equal(input[1].risk,.8);
 assert.deepEqual(c.times,[H]);
 assert.deepEqual(apply(input,{},'ticks',c,H),input);
 assert.equal(c.missing,1);
 assert.equal(apply(input,{calm:true},'calm',c,H)[1].risk,.4);
 assert.equal(apply([{...input[1],dir:-1}],{real:1},'real',c,H)[0].risk,.4);
 undo();assert.equal(run(10),input);
 console.log('Uureinde, fase, tags, risico, richting, ontbrekende waarde en herstel OK');
}
