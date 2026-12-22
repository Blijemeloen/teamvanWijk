// Ronde 99, regel 7 en 9c: dagresultaten van de trendregel per markt met de portefeuillemotor. node breed/trend7.cjs <bin-map> <uitmap> <markt|XAU|BTC5>
const fs=require('fs'),O='../o2/',{agg}=require(O+'mktX.cjs'),{api,phase}=require(O+'engP.cjs'),{donH}=require(O+'stratH.cjs');const [V,U,n]=process.argv.slice(2),HR=36e5,DAY=864e5;
const stand=JSON.parse(fs.readFileSync(V+'/stand.json','utf8')),uit={};let H,M,cfg,L;
function f64(f){const b=fs.readFileSync(f),a=new Float64Array(b.buffer,b.byteOffset,b.length/8),r=[];for(let i=0;i<a.length;i+=5)r.push({t:a[i],o:a[i+1],h:a[i+2],l:a[i+3],c:a[i+4],v:1});return r}
if(n==='XAU'||n==='BTC5'){const {MK}=require(O+'mkt.cjs');require('../oud/laad.cjs').laad(MK,2007,2026,{warm:300});H=MK[n].H();M=MK[n].M();cfg=MK[n];const p=n==='XAU'?{N:48,X:24,sk:3,U:4,step:1,tf:0,both:false}:{N:96,X:24,sk:3,U:3,step:1,tf:0,both:false};
 const poort=(s,id)=>{const m=stand[id];return {...s,orders(B,i,c,a){return m[new Date(B[i].t).toISOString().slice(0,10)]===0?[]:s.orders.call(s,B,i,c,a)}}};L={zonder:donH(p),US10:poort(donH(p),'US10')}}
else{M=f64(`${V}/${n}.f64`);H=agg(M,HR);cfg={...JSON.parse(fs.readFileSync(V+'/markten.json','utf8'))[n],com:0};L={'7':donH({N:96,X:24,sk:3,U:3,step:1,tf:0}),'7koop':donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false})}}
for(const [k,S] of Object.entries(L)){const A=api([{name:n,H,M,cfg,S,w:1}]);uit[k]={};for(const cost of ['real','high','x3']){const o={r:.5,cost,noLimit:true,rec:[]};phase(A.P,0,Date.UTC(2026,11,10),1e9,o);const r=[];for(let i=1;i<o.rec.length;i++)r.push([o.rec[i-1][0],o.rec[i][1]/o.rec[i-1][1]-1]);uit[k][cost]=r}}
fs.writeFileSync(`${U}/t7-${n}.json`,JSON.stringify(uit));
