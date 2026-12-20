const assert=require('node:assert/strict');
const HR=3600000;
function failed(s,mode){
 assert.equal(s.tag,'T');
 assert(['een','twee','zwak','meting'].includes(mode));
 return {...s,orders(B,i,c,acct){
  const first=acct.pos.find(p=>p.tag==='T');
  if(first){
   const group=first.group,age=B[i].t+HR-group.start;
   const below=B[i].c<group.level;
   const twice=B[i-1].t>=group.start&&B[i].t-B[i-1].t===HR&&B[i-1].c<group.level;
   if(age>0&&age<=6*HR&&below&&(mode==='een'||mode==='twee'&&twice||mode==='zwak'&&!group.strong)){
    for(const p of acct.pos)if(p.tag==='T')p.exitNext=true;
    return [];
   }
  }
  return s.orders(B,i,c,acct).map(o=>({...o,group:first?first.group:{
   level:o.px,strong:B[i].c-B[i-6].c>=c.a[i]
  }}));
 }};
}
module.exports={failed};
if(require.main===module){
 const s={tag:'T',orders:()=>[{px:105}]};
 const check=(mode,age,strong,prev=104,close=104)=>{
  const group={start:0,level:105,strong};
  const pos=[{tag:'T',group},{tag:'T',group},{tag:'V'}];
  const B=[{t:(age-2)*HR,c:prev},{t:(age-1)*HR,c:close}];
  failed(s,mode).orders(B,1,{}, {pos});
  assert.equal(pos[0].exitNext,pos[1].exitNext);
  assert(!pos[2].exitNext);
  return !!pos[0].exitNext;
 };
 assert(check('een',1,true));
 assert(!check('een',7,false));
 assert(!check('een',3,false,104,105));
 assert(!check('twee',1,false));
 assert(check('twee',2,false));
 assert(!check('zwak',2,true));
 assert(check('zwak',6,false));
 console.log('Groep, richting, leeftijd en drempel OK');
}
