const {evalAll,fmt,minOk}=require('./all4.cjs'),{donH,sess,combo}=require('./stratH.cjs');const out=[];const part=+process.argv[2],np=+process.argv[3];let j=0;
const fam=process.argv[4];
if(fam==='trend')for(const N of [12,24,36,48,72,120,240])for(const X of [6,12,24,48,96])for(const sk of [2,3,4,6])for(const U of [1,2,4,6])for(const step of [.5,1])for(const both of [true,false]){if(X>N||(U===1&&step===1))continue;if(j++%np!==part)continue;
 const R=evalAll(donH({N,X,sk,U,step,tf:0,both}),{r:.9});out.push([minOk(R),`N${N} X${X} sk${sk} U${U} st${step} ${both?'beide':'long'}`,fmt(R)])}
if(fam==='sess'){const SES={A:{a:0,b:7,c:14},L:{a:7,b:10,c:15},N:{a:13,b:16,c:20}};for(const set of ['A','L','N','AL','ALN'])for(const sk of [1,1.5,2,3])for(const rr of [0,1.5,2,3,5])for(const tf of [0,50])for(const x of [null,23]){if(j++%np!==part)continue;
 const parts=[...set].map(c=>{const s=sess({...SES[c],sk,rr:rr||undefined,tf,x,tag:c});s.tag=c;return s});const R=evalAll(parts.length>1?combo(parts):parts[0],{r:.9});out.push([minOk(R),`${set} sk${sk} rr${rr} tf${tf} x${x}`,fmt(R)])}}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(fam,x[0],x[1].padEnd(30),x[2]));
