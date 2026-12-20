const assert=require('node:assert/strict');
const day=t=>Math.floor(t/86400000);
function summarize(book){
 const groups=new Map();
 for(const p of book)if(p.tag==='T'){
  const g=p.group;
  groups.set(g,(groups.get(g)||0)+p.net+p.u*(p.close-p.e)*p.d);
 }
 const series=[...groups.keys()];
 const out={series:series.length,exit:0,same:0,loss:0,net:0,noNext:0};
 for(const [i,g] of series.entries()){
  if(g.exited==null)continue;
  out.exit++;
  const next=series[i+1];
  if(!next){out.noNext++;continue}
  assert(next.start>=g.exited);
  if(day(g.exited)===day(next.start)){
   out.same++;
   const v=groups.get(next);
   out.net+=v;
   if(v<0)out.loss++;
  }
 }
 out.net=+out.net.toFixed(3);
 return out;
}
module.exports={summarize};
