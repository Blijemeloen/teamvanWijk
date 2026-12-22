// Ronde 97: oudere koersen (map via TVW_OUD) in de plaats van MT5. laad(MK,van,tot) vervangt goud en BTC; kosten van nu als deel van de prijs.
const fs=require('fs'),{agg}=require('../o2/mktX.cjs');const HR=36e5;
function csv(n,a,b){const f=fs.readFileSync(process.env.TVW_OUD+'/'+n+'.csv','latin1');let i=0,out=[];while(i<f.length){let j=f.indexOf('\n',i);if(j<0)j=f.length;const t=+f.slice(i,f.indexOf(',',i));if(t>=b)break;if(t>=a){const x=f.slice(i,j).split(',');out.push({t,o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5]})}i=j+1}return out}
// deel: 'goud' of 'btc' = alleen die markt vervangen; mtSp = spread van MT5 aanhouden waar die bekend is.
function laad(MK,van,tot,{warm=400,deel,mtSp}={}){const a=Date.UTC(van,0,1)-warm*864e5,b=Date.UTC(tot+1,0,1);let g,m,q;const G=()=>g??=csv('XAU_M5',a,b),B=()=>q??=csv('BTC_M15',a,b);
 if(deel!=='btc'){const S=mtSp?new Map(MK.XAU.M().map(b=>[b.t,Math.max(b.sp||0,8)/100])):null;MK.XAU.H=()=>agg(G(),HR);const M=()=>m??=agg(G(),HR/4);MK.XAU.M=M;MK.XAU.sp=x=>S?.get(x.t)??.00004*x.c}
 if(deel!=='goud'){const S=mtSp?new Map(MK.BTC5.M().map(b=>[b.t,b.sp/100])):null;MK.BTC5.H=()=>agg(B(),HR);MK.BTC5.M=B;MK.BTC5.sp=x=>S?.get(x.t)??.0003*x.c}
 return {G,B}}
module.exports={csv,laad};
