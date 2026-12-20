// Concept 113. Geef bij de overgang alleen informatie door, geen posities.
const H=3600000;
function levels(book,settled){
 const out={};
 for(const tag of ['T','B']){
  const group=book.filter(p=>p.tag===tag&&p.d===1&&p.settledAt===settled);
  if(!group.length)continue;
  const net=group.reduce((v,p)=>v+p.net+p.u*(p.close-p.e),0);
  if(net>0)out[tag]=group[0].close;
 }
 return out;
}
function replace(list,b,tag,level,start,book){
 // Het eerste orderuur ligt volledig in de eerste twee kalenderdagen.
 if(!level||b.t<start||b.t+H>=start+48*H||b.c>=level||book.some(p=>p.tag===tag))return list;
 const px=Math.max(level,b.h);
 return list.map(o=>{
  if(o.tag!==tag||o.type!=='stop'||o.dir!==1||px>=o.px)return o;
  return {...o,px,sl:px-(o.px-o.sl),restart:true};
 });
}
function attach(m,tag,level,start,book){
 const old=m.S;
 m.S={...old,orders(B,i,c,acct){
  const list=old.orders(B,i,c,acct);
  return acct.target===5?replace(list,B[i],tag,level,start,book):list;
 }};
 return ()=>{m.S=old};
}
module.exports={levels,replace,attach};
