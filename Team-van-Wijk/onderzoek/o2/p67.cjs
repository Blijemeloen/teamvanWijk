// Goudtrend. Bevestig het niveau van het vorige uurslot. Instap op de volgende opening.
const assert=require('node:assert/strict');
function confirm(s,mode){
 assert.equal(s.tag,'T');
 assert(['eerste','extra','alle'].includes(mode));
 return {...s,orders(B,i,c,acct){
  const extra=acct.pos.some(p=>p.tag===s.tag);
  if((mode==='eerste'&&extra)||(mode==='extra'&&!extra))return s.orders(B,i,c,acct);
  if(!i||B[i].t-B[i-1].t!==3600000)return [];
  return s.orders(B,i-1,c,acct)
   .filter(o=>o.dir===1&&o.type==='stop'&&B[i].c>o.px)
   .map(o=>({...o,type:'confirmed'}));
 }};
}
module.exports={confirm};
if(require.main===module){
 const {donH}=require('./stratH.cjs');
 const trend=donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'});
 const bars=Array.from({length:60},(_,i)=>({t:i*3600000,o:100,h:101,l:99,c:100}));
 const test=(mode,close,pos=[],gap=0,future=false)=>{
  const B=bars.concat({t:60*3600000+gap,o:100,h:105,l:100,c:close});
  if(future)B.push({t:61*3600000,o:100,h:200,l:50,c:150});
  return confirm(trend,mode).orders(B,60,trend.init(B),{pos});
 };
 assert.deepEqual(test('eerste',101),[]);
 assert.deepEqual(test('alle',102,[],3600000),[]);
 assert.deepEqual(test('eerste',102),test('eerste',102,[],0,true));
 assert.equal(test('eerste',102)[0].type,'confirmed');
 assert.equal(test('extra',102)[0].type,'stop');
 const pos=[{tag:'T',ent:101,d:1}];
 assert.equal(test('eerste',102,pos)[0].type,'stop');
 assert.deepEqual(test('extra',103,pos),[]);
 assert.equal(test('extra',104,pos)[0].type,'confirmed');
 console.log('Slot, afkapping, pauze en bijplaatsen OK');
}
