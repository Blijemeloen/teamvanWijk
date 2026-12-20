// Concept 122. Vervang sprongen in het saldo door een geleidelijk verloop.
const levels=[[94,.1],[96,.25],[98,.4],[99.5,.7],[100,1]];
function smooth(b){
 if(b<=94)return .1;
 if(b>=100)return 1;
 for(let i=1;i<levels.length;i++){
  const [x,y]=levels[i], [a,c]=levels[i-1];
  if(b<x)return c+(y-c)*(b-a)/(x-a);
 }
 throw Error('Onbekend saldo');
}
function gradual(o,stats){
 return {...o,sz:input=>{
  const b=input.bal;
  const step=b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1;
  const factor=smooth(b);
  if(factor<step)stats.reduced=(stats.reduced||0)+1;
  return o.sz(input)*(factor/step);
 }};
}
module.exports={smooth,gradual};
if(require.main===module){
 const a=require('node:assert/strict');
 for(const [b,r] of levels)a.equal(smooth(b),r);
 const stats={};
 const rule=gradual({sz:({bal:b})=>(b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1)*.5},stats);
 let last=0;
 for(let i=90000;i<=110000;i++){
  const bal=i/1000,r=rule.sz({bal});
  a(r>=last&&r<=.5);
  a(Math.abs(r-smooth(bal)*.5)<1e-12);
  if(last)a(r-last<=.000301);
  last=r;
 }
 a(stats.reduced>0);
 console.log('Overgangen, bestaande halvering en bovengrens OK');
}
