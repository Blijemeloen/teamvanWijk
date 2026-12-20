// Na terugkeer binnen de prijsband wachten op een betere prijs.
// Geen grotere geplande positie door de kleinere afstand tot de stop.
const assert=require('node:assert/strict');
const {value}=require('./p59.cjs');
function patient(fraction){
 assert([.25,.5].includes(fraction));
 const base=value('terug');
 return {...base,orders(B,i,s,acct){
  return base.orders(B,i,s,acct).map(o=>({
   ...o,type:'limit',px:B[i].c+fraction*(o.sl-B[i].c),
   risk:.5*(1-fraction)
  }));
 }};
}
module.exports={patient};
if(require.main===module){
 for(const fraction of [.25,.5])for(const dir of [-1,1]){
  const s=patient(fraction),B=[{c:100}],signals=new Map([[0,{dir,sl:100-4*dir,tp:100+3*dir,tag:'V'}]]);
  const [o]=s.orders(B,0,signals,{pos:[]});
  assert.equal(o.px,100-dir*4*fraction);
  assert.equal(o.risk/Math.abs(o.px-o.sl),.5/4);
  assert.deepEqual(s.orders(B,0,signals,{pos:[{tag:'V'}]}),[]);
 }
 console.log('Limietprijs, richting, geplande omvang en dubbele positie OK');
}
