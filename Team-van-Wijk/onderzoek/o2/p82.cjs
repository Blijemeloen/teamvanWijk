const assert=require('node:assert/strict');
// Vier geplande gewichten bij ongewijzigd saldo. De trendregel koopt alleen.
function shape(s,mode){
 assert.equal(s.tag,'T');
 assert(['vroeg','afbouw','tempo'].includes(mode));
 return {...s,orders(B,i,c,acct){
  const orders=s.orders(B,i,c,acct);
  if(!orders.length)return [];
  const mine=acct.pos.filter(p=>p.tag==='T'),n=mine.length;
  let factor;
  if(mode==='vroeg')factor=[1.25,1.25,.75,.75][n];
  if(mode==='afbouw')factor=[1,.75,.5,.25][n];
  if(mode==='tempo'){
   factor=1;
   if(n){
    // Is minstens de helft van de hoogste stijging sinds instap behouden?
    const first=mine.reduce((a,b)=>a.t<=b.t?a:b);
    let peak=first.e;
    for(let k=i;k>=0&&B[k].t>first.t;k--)peak=Math.max(peak,B[k].h);
    if(peak<=first.e||B[i].c<=(first.e+peak)/2)factor=.5;
   }
  }
  assert(factor>0);
  return orders.map(o=>({...o,risk:o.risk*factor}));
 }};
}
module.exports={shape};
if(require.main===module){
 const s={tag:'T',orders:()=>[{risk:.7}]};
 const run=(mode,n,c=106)=>shape(s,mode).orders([{t:1,h:110,c}],0,null,{pos:Array(n).fill({tag:'T',e:100,t:0})})[0].risk;
 assert.equal(run('tempo',1),.7);
 assert.equal(run('tempo',2,105),.35);
 assert.equal(run('tempo',0,101),.7);
 assert.equal(run('afbouw',3),.175);
 assert(Math.abs([0,1,2,3].reduce((a,n)=>a+run('vroeg',n),0)-2.8)<1e-8);
 console.log('Gewichten, instap en grens bij halve stijging OK');
}
