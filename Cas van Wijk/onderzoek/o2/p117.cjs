// Ronde 117: vier veranderingen aan de trendonderdelen van 1.3. Overal alleen gegevens van afgesloten uren. Gebruik: verander(trend,z), waarbij trend = donH met zijn risico (wrap).
// z.klok={op:'tik'|'weg',N,X}      kanaal terug tot er evenveel drukte in zit als in N (instap) of X (uitstap) gewone uren; een veld weglaten = gewoon op de klok
// z.vorm=[0.6,0.8,1.2,1.28]        risico van de 1e, 2e, 3e en 4e eenheid, keer het gewone risico (de motor houdt elke trade op hoogstens 0,90%)
// z.slot={X:24,op:'laag'|'slot'}   pas eruit als een uur sluit onder het laagste (dieptepunt of slotkoers) van de X uur ervoor; de harde stop blijft staan
// z.btc={wat:'weekend'|[van,tot],alleen:false}  geen nieuwe trend in die tijd (servertijd), of juist alleen dan; bijkopen gaat gewoon door
// z.leer='bestand'                 factor per uur en per nummer van de eenheid: {"<tijd uur>|<nummer>":factor}
const fs=require('fs');const HR=36e5,W=1200;
function drukte(B,op){const n=B.length,v=new Float64Array(n),mist=new Int32Array(n+1),som=new Float64Array(n+1);
 for(let i=0;i<n;i++){v[i]=op==='tik'?(B[i].v||0):i?Math.max(B[i].h,B[i-1].c)-Math.min(B[i].l,B[i-1].c):B[i].h-B[i].l;if(!(v[i]>=0))throw Error('drukte ontbreekt');som[i+1]=som[i]+v[i];mist[i+1]=mist[i]+(op==='tik'&&!B[i].v?1:0)}
 // lengte in uren van het venster dat eindigt met uur i; zonder volledige gegevens over W uur gewoon N
 return N=>{const L=new Int32Array(n);for(let i=0;i<n;i++){L[i]=N;if(i<W||mist[i+1]-mist[i+1-W]>W/20)continue;const doel=(som[i+1]-som[i+1-W])/W*N;let k=Math.ceil(N/4);while(k<4*N&&i+1-k>0&&som[i+1]-som[i+1-k]<doel)k++;L[i]=k}return L}}
function uiterst(B,L,get,cmp){const o=new Float64Array(B.length);for(let i=0;i<B.length;i++){let x=get(B[i]);for(let j=Math.max(0,i+1-L[i]);j<i;j++){const y=get(B[j]);if(cmp(y,x))x=y}o[i]=x}return o}
const F={};
function verander(S,z){
 for(const k of Object.keys(z))if(!['klok','vorm','slot','btc','leer'].includes(k))throw Error('onbekend: '+k);
 return {...S,init(B){const c=S.init(B);
   if(z.klok){const f=drukte(B,z.klok.op);if(z.klok.N)c.hi=uiterst(B,f(z.klok.N),b=>b.h,(a,b)=>a>b);if(z.klok.X)c.xl=uiterst(B,f(z.klok.X),b=>b.l,(a,b)=>a<b)}
   if(z.slot){const g=z.slot.op==='slot'?b=>b.c:b=>b.l;c.sl=uiterst(B,new Int32Array(B.length).fill(z.slot.X),g,(a,b)=>a<b)}return c},
  orders(B,i,c,a){let o=S.orders.call(S,B,i,c,a)||[];if(!o.length)return o;const n=a.pos.filter(p=>p.tag===S.tag).length;
   if(z.btc&&!n){const t=B[i].t+HR,d=new Date(t),h=d.getUTCHours(),w=z.btc.wat,in_=w==='weekend'?d.getUTCDay()%6===0:h>=w[0]&&h<w[1];if(in_!==!!z.btc.alleen)return []}
   if(z.vorm)o=o.map(x=>({...x,risk:x.risk*z.vorm[n]}));
   if(z.leer){const m=F[z.leer]??=JSON.parse(fs.readFileSync(z.leer,'utf8'));o=o.map(x=>({...x,risk:x.risk*(m[B[i].t+'|'+n]??1)}))}return o},
  manage(B,i,p,c){return z.slot&&p.tag===S.tag?null:S.manage.call(S,B,i,p,c)},
  exit(B,i,p,c){return z.slot&&p.tag===S.tag?i>0&&B[i].c<c.sl[i-1]:!!S.exit&&S.exit.call(S,B,i,p,c)}}}
module.exports={verander,drukte};
if(require.main===module){const A=require('assert/strict'),{donH}=require('./stratH.cjs'),{wrap}=require('./cand2.cjs');let q=7;const rnd=()=>(q=q*16807%2147483647)/2147483647;let c=100;
 const B=Array.from({length:3000},(_,i)=>{const o=c;c+=rnd()-.5;return {t:i*HR,o,h:Math.max(o,c)+rnd()/4,l:Math.min(o,c)-rnd()/4,c,v:1+Math.floor(rnd()*9)}}),T=wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),c0=T.init(B);
 // vaste drukte = precies het gewone kanaal
 const vlak=B.map(b=>({...b,v:5})),k=verander(T,{klok:{op:'tik',N:48,X:24}}).init(vlak);for(let i=100;i<3000;i++){A.equal(k.hi[i],c0.hi[i]);A.equal(k.xl[i],c0.xl[i])}
 // niets uit de toekomst: afkappen verandert niets aan eerdere uren
 for(const z of [{klok:{op:'tik',N:48,X:24}},{klok:{op:'weg',N:48}},{slot:{X:24,op:'slot'}}]){const x=verander(T,z).init(B),y=verander(T,z).init(B.slice(0,2000));for(let i=0;i<2000;i++)for(const f of ['hi','xl','sl'])if(x[f])A.equal(x[f][i],y[f][i])}
 const L=drukte(B,'tik')(48);A.ok(L.slice(W).every(x=>x>=12&&x<=192)&&new Set(L).size>5);
 const pos=[{tag:'T',ent:100}],v=verander(T,{vorm:[.5,1.2,1.2,1.2]});A.ok(Math.abs(v.orders(B,2000,c0,{pos})[0].risk-.84)<1e-9);A.ok(Math.abs(v.orders(B,2000,c0,{pos:[]})[0].risk-.35)<1e-9);
 const we=verander(T,{btc:{wat:'weekend'}}),al=verander(T,{btc:{wat:'weekend',alleen:true}});for(let i=100;i<400;i++){const z=new Date(B[i].t+HR).getUTCDay()%6===0;A.equal(we.orders(B,i,c0,{pos:[]}).length,z?0:1);A.equal(al.orders(B,i,c0,{pos:[]}).length,z?1:0)}
 console.log('p117 goed')}
