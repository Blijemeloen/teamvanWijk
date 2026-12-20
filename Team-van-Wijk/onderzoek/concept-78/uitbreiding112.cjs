// Concept 112. Een extra trendpositie na opbouw van een positieve stopwaarde.
function attach(m,mi){
 const previous=m.S,tag=mi===0?'T':'B',limit=mi===0?4:3;
 m.S={...previous,orders(B,i,c,acct){
  const list=previous.orders(B,i,c,acct);
  if(acct.target!==10||i<48)return list;
  const group=acct.pos.filter(p=>p.tag===tag);
  if(group.length!==limit||group.some(p=>p.extension||p.d!==1))return list;
  let tr=0;
  for(let j=i-47;j<=i;j++)tr+=Math.max(B[j].h,B[j-1].c)-Math.min(B[j].l,B[j-1].c);
  const a=tr/48;
  if(!(a>0))return list;
  const px=Math.max(B[i].h,...group.map(p=>p.ent+a));
  return list.concat({dir:1,type:'stop',tag,px,sl:px-3*a,risk:.4/m.w,extension:true});
 }};
}
module.exports={attach};
