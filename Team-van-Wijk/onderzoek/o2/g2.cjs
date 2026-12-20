// F2 H1-Donchian-piramide en F3 RSI2-terugval
const {evalAll,fmt,minOk}=require('./all.cjs'),{donH,mrH}=require('./stratH.cjs');const out=[];const fam=process.argv[2]||'F2';
if(fam==='F2')for(const N of [24,48,96,240])for(const X of [12,24,48,96])for(const sk of [1,2,3,5])for(const U of [1,3,5])for(const tf of [0,50]){if(X>N)continue;const St=donH({N,X,sk,U,step:1,tf});const R=evalAll(St,{r:.9});out.push([minOk(R),`N${N} X${X} sk${sk} U${U} tf${tf}`,fmt(R)])}
if(fam==='F3')for(const lo of [5,10,20])for(const hi of [60,70,80])for(const sk of [1,2,3,4])for(const tp of [2,4,8])for(const tf of [20,50,100])for(const both of [true,false]){const St=mrH({lo,hi,sk,tp,tf,both});const R=evalAll(St,{r:.9});out.push([minOk(R),`lo${lo} hi${hi} sk${sk} tp${tp} tf${tf} both${both}`,fmt(R)])}
out.sort((a,b)=>b[0]-a[0]);out.slice(0,10).forEach(x=>console.log(fam,x[0],x[1].padEnd(34),x[2]));
