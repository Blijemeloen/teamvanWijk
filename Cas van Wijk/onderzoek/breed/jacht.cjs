// Ronde 112 A1: dagresultaten van twee trendregels, koop en verkoop apart, per markt. node breed/jacht.cjs <bin-map> <uitmap> <markt|XAU|BTC5>
// snel = het BTC-deel van 1.3 (96 uur in, 24 uit, stop 3 ATR, 3 eenheden), ruim = dat van R (144 in, 36 uit, stop op de uitstapgrens). 0,5% risico per trade. Kosten echt, hoog, x3; goud en BTC altijd de spread van FTMO.
const fs=require('fs'),O='../o2/',{agg}=require(O+'mktX.cjs'),{api,phase}=require(O+'engP.cjs'),{donH}=require(O+'stratH.cjs'),{ruim}=require(O+'p110.cjs');const [V,U,n]=process.argv.slice(2),HR=36e5,END=Date.UTC(2026,11,10);
function f64(f){const b=fs.readFileSync(f),a=new Float64Array(b.buffer,b.byteOffset,b.length/8),r=[];for(let i=0;i<a.length;i+=5)r.push({t:a[i],o:a[i+1],h:a[i+2],l:a[i+3],c:a[i+4],v:1});return r}
let H,M,C;const K={real:1,high:1.6,x3:2.5};
if(n==='XAU'||n==='BTC5'){const {MK}=require(O+'mkt.cjs');require('../oud/laad.cjs').laad(MK,2007,2026,{warm:300,deel:n==='XAU'?'goud':'btc'});H=MK[n].H();M=MK[n].M();const g=n==='XAU'?[1.45e-4,.14e-4,1.7e-4,0]:[.5e-4,6.5e-4,8.3e-4,8.3e-4];C=c=>({sp:b=>g[0]/K[c]*b.c,com:g[1]/K[c],swL:g[2],swS:g[3]})}
else{M=f64(`${V}/${n}.f64`);H=agg(M,HR);const g=JSON.parse(fs.readFileSync(V+'/markten2.json','utf8'))[n];C=()=>({sf:g.sf,swL:g.swL,swS:g.swS,com:0})}
const kant=(S,d)=>({...S,orders(B,i,c,a){return (S.orders.call(this,B,i,c,a)||[]).filter(o=>o.dir===d)}});
const L={'snel+':donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),'snel-':kant(donH({N:96,X:24,sk:3,U:3,step:1,tf:0}),-1),'ruim+':ruim({N:144,X:36,U:3,step:1,smin:2}),'ruim-':ruim({N:144,X:36,U:3,step:1,smin:2,kort:true})};
const uit={slot:{}};for(const b of H)uit.slot[Math.floor(b.t/864e5)]=b.c;
for(const [k,S] of Object.entries(L)){uit[k]={};for(const cost of ['real','high','x3']){const A=api([{name:n,H,M,cfg:C(cost),S,w:1}]),o={r:.5,cost,noLimit:true,rec:[],sw7:true};phase(A.P,0,END,1e9,o);const r=[];for(let i=1;i<o.rec.length;i++)r.push([o.rec[i-1][0],+(o.rec[i][3]/o.rec[i-1][3]-1).toFixed(8)]);uit[k][cost]=r}}
fs.writeFileSync(`${U}/j-${n}.json`,JSON.stringify(uit));console.log(n,H.length,'uren',Object.entries(L).map(([k])=>k+' '+uit[k].high.reduce((q,x)=>q+x[1]*100,0).toFixed(0)+'%').length,'lijnen');
