// Concept 118. Terug richting gemiddelde na een draai in het buitenste kwart.
function order(zone,b){
 if(!zone)return null;
 const {lo,hi,mid}=zone,w=hi-lo;
 if(!(w>0))return null;
 const dir=b.c<=lo+w/4&&b.c>b.o?1:b.c>=hi-w/4&&b.c<b.o?-1:0;
 if(!dir)return null;
 const px=dir>0?b.h:b.l,sl=dir>0?lo-w/10:hi+w/10;
 if(dir*(mid-px)<dir*(px-sl))return null;
 return {tag:'M',type:'stop',dir,px,sl,tp:mid,risk:.4};
}
function apply(list,acct,zone,bar,stats){
 if(acct.target!==10)return list;
 if(acct.pos.some(p=>p.tag==='M'))return [];
 if(acct.pos.length||list.length!==1||list[0].tag!=='T')return list;
 const candidate=order(zone,bar);
 if(!candidate)return list;
 stats.edits++;
 return [candidate];
}
module.exports={order,apply};
