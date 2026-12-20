const assert=require('node:assert/strict');
const HR=3600000;
function pyramid(s,mode){
 assert.equal(s.tag,'T');
 assert(['geen','top','laat'].includes(mode));
 return {...s,orders(B,i,c,acct){
  const orders=s.orders(B,i,c,acct),mine=acct.pos.filter(p=>p.tag==='T');
  if(!orders.length||!mine.length)return orders;
  if(mode==='geen')return [];
  if(mode==='laat'&&mine.length===1)return orders;
  const last=Math.max(...mine.map(p=>p.t));
  // Alleen hele uren na de laatste nog open instap. Top vóór de terugval.
  let peak=-Infinity;
  for(let k=i-1;k>=0&&B[k].t>last&&B[k+1].t-B[k].t===HR;k--){
   peak=Math.max(peak,B[k].h);
  }
  if(B[i].h>=peak||peak-B[i].c<.5*c.a[i])return [];
  return orders.map(o=>{
   const px=Math.max(peak,o.px);
   return {...o,px,sl:px-(o.px-o.sl)};
  });
 }};
}
module.exports={pyramid};
if(require.main===module){
 const o={dir:1,px:103,sl:97,risk:.7,tag:'T',type:'stop'};
 const s={tag:'T',orders:()=>[o]},p={tag:'T',t:0};
 const B=[{t:0,h:120},{t:HR,h:106},{t:2*HR,h:105,c:104}];
 const run=(mode,pos,b=B)=>pyramid(s,mode).orders(b,2,{a:[2,2,2]},{pos});
 assert.deepEqual(run('geen',[]),[o]);
 assert.deepEqual(run('geen',[p]),[]);
 assert.deepEqual(run('laat',[p]),[o]);
 assert.deepEqual(run('top',[p]),[{...o,px:106,sl:100}]);
 assert.deepEqual(run('laat',[p,p]),run('top',[p]));
 assert.deepEqual(run('top',[p],B.concat({t:3*HR,h:140})),run('top',[p]));
 for(const change of [{h:106},{t:3*HR},{c:105.5,h:105.6}])
  assert.deepEqual(run('top',[p],[...B.slice(0,2),{...B[2],...change}]),[]);
 console.log('Eerste instap, bijplaatsen, terugval, tijdsgat en afkapping OK');
}
