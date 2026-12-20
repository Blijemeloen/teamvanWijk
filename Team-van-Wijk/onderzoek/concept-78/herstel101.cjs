// Concept 101. Afwijzing aan kanaalrand of mislukte opleving in dalende markt.
const HR=3600000;
function signal(B,i,mode,pause=false){
 if(i<24)return null;
 let gaps=0;
 for(let j=i-23;j<=i;j++){
  const diff=B[j].t-B[j-1].t;
  if(diff===HR)continue;
  if(!pause||diff!==2*HR||new Date(B[j].t).getUTCHours()!==1||++gaps>1||j===i)return null;
 }
 const range=(from,to)=>{
  const bars=B.slice(from,to);
  return [Math.min(...bars.map(x=>x.l)),Math.max(...bars.map(x=>x.h))];
 };
 const [lo,hi]=range(i-12,i),[prevLo,prevHi]=range(i-24,i-12);
 const mid=(lo+hi)/2,b=B[i],w=hi-lo;
 if(w<=0)return null;
 let dir;
 if(mode==='rand'){
  if(Math.abs(mid-(prevLo+prevHi)/2)>w/4)return null;
  if(b.h>hi&&b.l>=lo&&b.c<hi&&b.c>mid&&b.c<b.o)dir=-1;
  else if(b.l<lo&&b.h<=hi&&b.c>lo&&b.c<mid&&b.c>b.o)dir=1;
  else return null;
 }else if(mode==='daling'){
  if(!(hi<prevHi&&lo<prevLo&&B[i-1].c<mid&&b.h>=mid&&b.c<mid&&b.c>lo&&b.c<b.o))return null;
  dir=-1;
 }else throw Error('Onbekende variant');
 const tp=mode==='rand'?mid:lo;
 const sl=(dir>0?b.l:b.h)-dir*w/10;
 if(dir*(tp-b.c)<Math.abs(b.c-sl))return null;
 return {tag:'R',dir,type:'mkt',risk:.4,sl,tp};
}
module.exports={signal};
