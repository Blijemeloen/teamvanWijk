// Concept 123. Bij overschrijding eerst dezelfde ruimte per markt.
// Resterende ruimte mag naar de andere markt, nooit verder dan de oude stop.
function divide(pos,px,cap,s){
 const sums=[0,0];
 for(const p of pos)sums[p.m]+=p.u*Math.max(0,(px(p)-p.sl)*p.d);
 if(sums[0]+sums[1]<=cap)return;
 const share=sums.map((amount,i)=>amount>0?Math.min(1,Math.max(cap/2,cap-sums[1-i])/amount):1);
 if(sums.every(v=>v>0))s.divided=(s.divided||0)+1;
 for(const p of pos){
  const r=share[p.m],dist=(px(p)-p.sl)*p.d;
  if(dist>0&&r<1)p.sl=px(p)-p.d*dist*r;
 }
}
module.exports={divide};
if(require.main===module){
 const a=require('node:assert/strict');
 for(const d of [1,-1])for(const x of [0,.5,2,5])for(const y of [0,1,3,7]){
  const pos=[{u:.5,d,m:0,sl:100-d*x},{u:.5,d,m:0,sl:100-d*x},{u:1,d:-d,m:1,sl:100+d*y}];
  const old=pos.map(p=>p.sl),stats={};
  divide(pos,()=>100,3.5,stats);
  const sum=pos.reduce((v,p,i)=>{
   a(p.d*(p.sl-old[i])>=-1e-10);
   return v+p.u*p.d*(100-p.sl);
  },0);
  a(Math.abs(sum-Math.min(3.5,x+y))<1e-10);
  if(x<=1.75)a.equal(pos[0].sl,old[0]);
  if(y<=1.75)a.equal(pos[2].sl,old[2]);
  if(x>=1.75&&y>=1.75)a.equal(pos[0].sl,100-d*1.75);
 }
 console.log('Eén of twee markten, long en short, nooit ruimere stops, totale grens OK');
}
