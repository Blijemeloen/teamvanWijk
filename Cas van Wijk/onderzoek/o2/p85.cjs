const assert=require('node:assert/strict');
function split(book){
 const groups=new Map();
 for(const p of book){
  if(p.tag!=='T')continue;
  const g=p.group;
  if(!groups.has(g))groups.set(g,{n:0,net:0});
  const v=groups.get(g);
  v.n++;v.net+=p.net+p.u*(p.close-p.e)*p.d;
 }
 assert.equal(groups.size,book.filter(p=>p.bucket==='T1').length);
 const out={};
 for(const [g,v] of groups){
  const key=g.strong?'sterk':'zwak';
  const b=out[key]??={n:0,loss:0,extra:0,net:0};
  b.n++;b.loss+=+(v.net<0);b.extra+=v.n-1;b.net+=v.net;
 }
 for(const v of Object.values(out))v.net=+v.net.toFixed(3);
 return out;
}
module.exports={split};
