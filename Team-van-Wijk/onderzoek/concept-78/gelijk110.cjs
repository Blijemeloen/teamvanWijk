// Concept 110. Dubbele tijd verwijderen. Facultatief goud in hele halve uren vergelijken.
const assert=require('node:assert/strict');
const Q=900000,H=2*Q;
function sync(gold,btc,first,align){
 const change=Math.ceil(first/H)*H;
 const B=btc.filter(b=>b.t<first||b.t>=change);
 const dropped=btc.length-B.length;
 const stats={change,dropped,merged:0,single:0};
 for(let i=1;i<B.length;i++)assert(B[i].t-B[i-1].t>=(B[i-1].t<change?H:Q));
 if(!align)return {G:gold,B,stats};
 const G=[];
 for(let i=0;i<gold.length;i++){
  const a=gold[i],b=gold[i+1];
  if(a.t>=change){G.push(a);continue}
  if(a.t%H||b?.t!==a.t+Q){stats.single++;continue}
  G.push({t:a.t,o:a.o,l:Math.min(a.l,b.l),h:Math.max(a.h,b.h),c:b.c,
   v:a.v+b.v,sp:a.sp,step:H});
  stats.merged++;i++;
 }
 assert.equal(stats.single+stats.merged+G.length,gold.length);
 assert(G.every(b=>b.t>=change||b.t%H===0));
 return {G,B,stats};
}
module.exports={sync};
if(require.main===module){
 const bars=[0,Q,H,2*H].map((t,i)=>({t,o:10+i,h:12+i,l:9+i,c:11+i,v:5,sp:2+i}));
 const x=sync(bars,[{t:0},{t:Q},{t:H}],Q,true);
 assert.equal(x.stats.dropped,1);
 assert.deepEqual(x.G[0],{t:0,o:10,h:13,l:9,c:12,v:10,sp:2,step:H});
 assert.equal(sync(bars,[{t:0},{t:H}],2*H,true).stats.single,1);
 console.log('Overgang, samenvoegen, eerste spread en los kwartier OK');
}
