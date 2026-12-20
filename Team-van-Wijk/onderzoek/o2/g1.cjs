// F1: sessie-uitbraken (Azië/Londen/NY en combinaties), beide richtingen of met trend.
const {evalAll,fmt,minOk}=require('./all.cjs'),{sess,combo}=require('./stratH.cjs');
const mk=p=>{const s=sess(p);s.tag=p.tag;return s};
const SES={A:{a:0,b:7,c:14},L:{a:7,b:10,c:15},N:{a:13,b:16,c:20}};
const out=[];
for(const set of ['A','L','N','AL','AN','LN','ALN'])for(const sk of [.75,1,1.5,2])for(const rr of [1.5,2,3,5])for(const tf of [0,20,50])for(const x of [null,23]){
 const parts=[...set].map(c=>mk({...SES[c],sk,rr,tf,x,tag:c}));const St=parts.length>1?combo(parts):parts[0];if(parts.length>1)parts.forEach(p=>p.tag=p.tag);
 const R=evalAll(St,{r:.9});out.push([minOk(R),`${set} sk${sk} rr${rr} tf${tf} x${x}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,15).forEach(x=>console.log(x[0],x[1].padEnd(28),x[2]));
