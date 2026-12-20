// Samengevoegde goud-dagreeks: echt (H1) t/m laatste volle H1-dag, daarna GLD-proxy (range ×1,2 rond het midden), daarna AV-slot (alleen indicatief).
const {build,DAY}=require('./data.cjs');
function bars(o={}){const {D,proxy,closeOnly,lastH1}=build();const W=o.widen??0.1;
 const real=D.filter(d=>d.k<lastH1&&(o.allProxy?d.k<Date.UTC(2023,0,1)/DAY:true));const out=real.map(d=>({...d}));let prev=out.at(-1).c;
 for(const x of proxy){if(x.k<=out.at(-1).k)continue;const h0=Math.max(x.h,prev),l0=Math.min(x.l,prev),w=(h0-l0)*W;out.push({k:x.k,o:prev,h:h0+w,l:l0-w,c:x.c,src:'GLD'});prev=x.c}
 if(o.closeOnly)for(const x of closeOnly){if(x.k<=out.at(-1).k)continue;out.push({...x,o:prev,h:Math.max(prev,x.c),l:Math.min(prev,x.c)});prev=x.c}
 return out}
module.exports={bars,DAY};
