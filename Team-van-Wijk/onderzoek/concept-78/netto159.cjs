// Concept 159. Vaste high-kosten voor de voorspeller, ook bij zwaardere uitvoering.
const {high}=require('./motor.cjs').CM;
const gold=require('../../../Cas van Wijk/onderzoek/o2/mkt.cjs').MK.XAU;
function net(a,b,d,c=high){
 const enter=a.o+(d>0?gold.sp(a)*c.k:0);
 const leave=(b.c+(d<0?gold.sp(b)*c.k:0))*(1-d*c.slip);
 return 10000*(d*(leave-enter)-enter*gold.com*c.k)/enter;
}
function decide(history,near){
 const pool=history.slice(-252);
 const normal=pool.filter(x=>x.y>0).length/pool.length;
 const diff=near.filter(x=>x.y>0).length-31*normal;
 const centered=Math.abs(diff)>=4?Math.sign(diff):0;
 const benefits=[1,-1].map(d=>{
  const v=near.map(r=>r[d]).sort((a,b)=>a-b);
  return v.slice(3,-3).reduce((a,b)=>a+b,0)/25;
 });
 const [buy,sell]=benefits;
 const edge=buy>0?1:sell>0?-1:0;
 return {normal,centered,buy,sell,edge,aligned:edge===centered?edge:0};
}
module.exports={net,decide};
