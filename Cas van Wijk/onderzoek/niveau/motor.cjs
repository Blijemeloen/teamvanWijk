// Ronde 100: alle bezoeken aan prijsniveaus (raster van 5 pips) met kenmerken en uitkomst.
// node niveau/motor.cjs <bin> <oud.json> <uit> <paar> [nul=1] [d=1] [w=.1]
// nul=<getal>: kunstmatige koersen, richting van elke balk willekeurig omgedraaid (controle: overal ongeveer 50%).
'use strict';
const fs=require('fs'),[BIN,OUD,UIT,P,...R]=process.argv.slice(2),opt=Object.fromEntries(R.map(x=>x.split('=')));
const NUL=+(opt.nul||0),D=+(opt.d||1),W=+(opt.w||.1),pip=P.endsWith('JPY')?.01:.0001,G=5,B=[.25,.5,1],MAX=2880;
const b=fs.readFileSync(`${BIN}/${P}.f64`),a=new Float64Array(b.buffer,b.byteOffset,b.byteLength/8),n=a.length/7;
const T=new Float64Array(n),O=new Float64Array(n),H=new Float64Array(n),L=new Float64Array(n),C=new Float64Array(n),DG=new Int32Array(n),MI=new Int32Array(n);
let s=NUL*7919+P.charCodeAt(0)*31+P.charCodeAt(3);const rnd=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
for(let i=0,cp=0,cn=0;i<n;i++){let[t,o,h,l,c,d,m]=a.subarray(7*i,7*i+7);T[i]=t;DG[i]=d;MI[i]=m;
  if(!NUL||!i){O[i]=o;H[i]=h;L[i]=l;C[i]=c;}else if(rnd()<.5){O[i]=cn*o/cp;H[i]=cn*h/cp;L[i]=cn*l/cp;C[i]=cn*c/cp;}else{O[i]=cn*cp/o;H[i]=cn*cp/l;L[i]=cn*cp/h;C[i]=cn*cp/c;}
  cp=c;cn=C[i];}
// dagen
const di=new Int32Array(n),dn=[],dh=[],dl=[],dc=[],dop=[];
for(let i=0;i<n;i++){if(!i||DG[i]!==DG[i-1]){dn.push(DG[i]);dh.push(H[i]);dl.push(L[i]);dc.push(C[i]);dop.push(O[i]);}const k=dn.length-1;di[i]=k;if(H[i]>dh[k])dh[k]=H[i];if(L[i]<dl[k])dl[k]=L[i];dc[k]=C[i];}
const nd=dn.length,ATR=new Float64Array(nd),EMA=new Float64Array(nd);
for(let k=0,q=[],e=dc[0];k<nd;k++){ATR[k]=q.length>=20?q.slice(-20).reduce((x,y)=>x+y)/20:0;EMA[k]=e;q.push(k?Math.max(dh[k],dc[k-1])-Math.min(dl[k],dc[k-1]):dh[k]-dl[k]);e+=(dc[k]-e)*2/51;}
// top en bodem van de vorige week, maand en jaar per dag
const vorig=f=>{const r=[];let u=null,h=0,l=0,ph=0,pl=0;for(let k=0;k<nd;k++){const x=f(dn[k]);if(x!==u){ph=h;pl=l;h=dh[k];l=dl[k];u=x;}else{h=Math.max(h,dh[k]);l=Math.min(l,dl[k]);}r.push([ph,pl]);}return r;};
const dat=d=>new Date(d*864e5),PX=[vorig(d=>d),vorig(d=>Math.floor((d+3)/7)),vorig(d=>dat(d).getUTCFullYear()*12+dat(d).getUTCMonth()),vorig(d=>dat(d).getUTCFullYear())];
// tellers per pip, met som over een bereik
let mn=Infinity,mx=0;for(let k=0;k<nd;k++){mn=Math.min(mn,dl[k]);mx=Math.max(mx,dh[k]);}
const b0=Math.max(0,Math.floor(mn/pip)-3000),NB=Math.ceil(mx/pip)+3000-b0;
class Teller{constructor(){this.a=new Float64Array(NB);this.s=new Float64Array(NB+1);this.v=false;}
  plus(i,x=1){if(i>=0&&i<NB){this.a[i]+=x;this.v=true;}}
  som(l,h){if(this.v){for(let i=0,q=0;i<NB;i++)this.s[i+1]=q+=this.a[i];this.v=false;}l=Math.max(0,l);h=Math.min(NB-1,h);return h<l?0:this.s[h+1]-this.s[l];}}
const bak=p=>Math.round(p/pip)-b0;
// draaipunten: top of bodem telt zodra de prijs z x ATR is teruggelopen
class Zig{constructor(z,f){this.z=z;this.f=f;this.r=0;}
  stap(i,h,l,at){const t=this.z*at;if(!this.r){this.r=1;this.h=h;this.l=l;return;}
    if(this.r>0){if(h>=this.h)this.h=h;else if(this.h-l>=t){this.f(this.h,1,i);this.r=-1;this.l=l;}}else{if(l<=this.l)this.l=l;else if(h-this.l>=t){this.f(this.l,-1,i);this.r=1;this.h=h;}}}}
const alle=new Teller,top=new Teller,jaar=new Teller,half=new Teller,twee=new Teller,oud=new Teller,dagen=new Teller,tijd=new Teller,laatst=new Float64Array(NB).fill(-1e9),rij=[];
if(!NUL){const q=JSON.parse(fs.readFileSync(OUD))[P]||[];const z=new Zig(1,p=>oud.plus(bak(p)));let g=0,v=0;q.forEach(([d,c],i)=>{if(d>=12784)return;if(i)g+=(Math.abs(c-v)*1.6-g)/20;v=c;if(i>20)z.stap(i,c,c,g);});}
const Z=[new Zig(1,(p,r,i)=>{const x=bak(p);alle.plus(x);if(r>0)top.plus(x);jaar.plus(x);rij.push([di[i],x]);laatst[x]=di[i];}),new Zig(.5,p=>half.plus(bak(p))),new Zig(2,p=>twee.plus(bak(p)))];
// orderblocks: laatste tegengestelde kaars voor een uitbraak (slot voorbij de laatste top of bodem, 2 balken aan elke kant)
const blok=[];
class Blok{constructor(m){this.m=m;this.o=[];this.h=[];this.l=[];this.c=[];this.k=null;this.z=[[],[]];this.sh=null;this.sl=null;}
  balk(i,k){if(k!==this.k){this.i=i;if(this.k!==null)this.klaar(di[i-1]);this.k=k;this.o.push(O[i]);this.h.push(H[i]);this.l.push(L[i]);this.c.push(C[i]);return;}const j=this.o.length-1;if(H[i]>this.h[j])this.h[j]=H[i];if(L[i]<this.l[j])this.l[j]=L[i];this.c[j]=C[i];}
  klaar(d){const{o,h,l,c}=this,j=o.length-1,at=ATR[d];
    for(const r of[0,1])this.z[r]=this.z[r].filter(z=>{if(r?c[j]>z.h:c[j]<z.l)return false;const in_=r?h[j]>=z.l:l[j]<=z.h;if(in_&&!z.in)z.n++;z.in=in_;return true;});
    if(j<4||!at)return;const q=j-2;
    if(h[q]>h[q-1]&&h[q]>h[q-2]&&h[q]>=h[j-1]&&h[q]>=h[j])this.sh=[q,h[q]];if(l[q]<l[q-1]&&l[q]<l[q-2]&&l[q]<=l[j-1]&&l[q]<=l[j])this.sl=[q,l[q]];
    if(this.sh&&c[j]>this.sh[1]){let m=this.sh[0];for(let x=m;x<=j;x++)if(l[x]<l[m])m=x;let y=m;while(y>this.sh[0]&&c[y]>=o[y])y--;if(c[y]>=o[y])y=m;blok.push(this.i,this.m,1,l[y],h[y],(c[j]-h[y])/at);this.z[0].push({l:l[y],h:h[y],n:0,in:false,s:(c[j]-h[y])/at,d});this.sh=null;}
    if(this.sl&&c[j]<this.sl[1]){let m=this.sl[0];for(let x=m;x<=j;x++)if(h[x]>h[m])m=x;let y=m;while(y>this.sl[0]&&c[y]<=o[y])y--;if(c[y]<=o[y])y=m;blok.push(this.i,this.m,-1,l[y],h[y],(l[y]-c[j])/at);this.z[1].push({l:l[y],h:h[y],n:0,in:false,s:(l[y]-c[j])/at,d});this.sl=null;}}
  // 0 = geen, anders grootte van de uitbraak in ATR; negatief als het blok al eerder is geraakt
  op(p,r){let f=0,g=0;for(const z of this.z[r])if(p>=z.l&&p<=z.h){const x=Math.max(.01,z.s);if(!z.n)f=Math.max(f,x);else g=Math.max(g,x);}return f||-g;}}
const BL=[new Blok(60),new Blok(240),new Blok(1440)];
// bezoeken
const KOL='t dag kant p atr n n1j ntop omg dagen oudz tijdr k20 vd vw vm vj ob1 ob4 obd trend ema uur dagb min houd bez gat y25 y50 y100 duur nhalf ntwee noud z25 z50 z100'.split(' '),uit=[],niv=new Map;
function bezoek(i,k,r){// r=1: steun (van boven), r=-1: weerstand (van onder)
  const d=di[i],at=ATR[d];if(!at||d<60)return;const p=k*G*pip,x=k*G-b0,wp=Math.max(G/2,W*at/pip),lo=Math.ceil(x-wp),hi=Math.floor(x+wp),rl=Math.ceil(x-1.5*at/pip),rh=Math.floor(x+1.5*at/pip),m=hi-lo+1,om=t=>(t.som(rl,rh)-t.som(lo,hi))/(rh-rl+1-m)*m;
  let lt=-1e9;for(let q=lo;q<=hi;q++)if(laatst[q]>lt)lt=laatst[q];
  const v=niv.get(k)||{n:0,h:0,open:[]};while(v.open.length&&v.open[0][0]<i){const o=v.open.shift();v.h=o[1]?v.h+1:0;}
  const ww=Math.max(G/2*pip,W*at),px=PX.map(q=>{const[h,l]=q[d],z=r>0?l:h,t=r>0?h:l;return Math.abs(p-z)<=ww?1:Math.abs(p-t)<=ww?2:0;}),y=[],du=[],zz=[];
  for(const f of B){const g=f*at;const br=j=>r>0?L[j]<=p-g:H[j]>=p+g,te=j=>r>0?H[j]>=p+g:L[j]<=p-g;let u=NaN,q=NaN,j=i;if(br(i)){u=0;q=te(i)?1:0;}else for(j=i+1;j<n&&j<i+MAX;j++){if(br(j)){u=0;q=te(j)?1:0;break;}if(te(j)){u=q=1;break;}}y.push(u);zz.push(q);du.push(j);}// y: twijfel = gebroken, z: twijfel = gedraaid
  v.n++;if(y[1]===y[1])v.open.push([du[1],y[1]]);niv.set(k,v);
  const tr=d>21?r*(dc[d-1]-dc[d-21])/at:0;
  uit.push(T[i],dn[d],r,p,at,alle.som(lo,hi),jaar.som(lo,hi),top.som(lo,hi),om(alle),dagen.som(x,x),lt<-1e8?-1:d-lt,tijd.som(lo,hi)/Math.max(1,om(tijd)),((k%20)+20)%20,...px,...BL.map(q=>q.op(p,r>0?0:1)),tr,r*(dc[d-1]-EMA[d])/at,i>12?r*(C[i-12]-p)/at:0,r*(dop[d]-p)/at,MI[i],v.h,v.n-1,Math.max(0,r*(p-O[i])/at),...y,du[1]-i,half.som(lo,hi),twee.som(lo,hi),oud.som(Math.ceil(x-3*wp),Math.floor(x+3*wp)),...zz);}
let st=Math.floor(C[0]/pip/G),we=st+1;const tq=[],E=1e-9;
for(let i=1;i<n;i++){const d=di[i],at=ATR[d];
  if(d!==di[i-1]){for(let q=bak(dl[d-1]);q<=bak(dh[d-1]);q++)dagen.plus(q);while(rij.length&&rij[0][0]<d-250)jaar.plus(rij.shift()[1],-1);if(tq.length>=60){const[q0,q]=tq.shift();for(let z=0;z<q.length;z++)tijd.plus(q0+z,-q[z]);}const q0=bak(dl[d-1]),q=new Float64Array(bak(dh[d-1])-q0+1);for(let j=i-1;j>=0&&di[j]===d-1;j--){const l=bak(L[j]),h=bak(H[j]);for(let z=l;z<=h;z++)q[z-q0]+=1/(h-l+1);}for(let z=0;z<q.length;z++)tijd.plus(q0+z,q[z]);tq.push([q0,q]);}
  const sm=(MI[i]+420)%1440;BL.forEach(q=>q.balk(i,DG[i]*1440+Math.floor(sm/q.m)*q.m));
  // st: laagste niveau dat niet meer 'scherp' staat voor steun; alles eronder is minstens D x ATR verlaten. we: hetzelfde voor weerstand.
  const kl=Math.ceil(L[i]/pip/G-E),kh=Math.floor(H[i]/pip/G+E);for(let k=st-1;k>=kl;k--)bezoek(i,k,1);if(kl<st)st=kl;for(let k=we+1;k<=kh;k++)bezoek(i,k,-1);if(kh>we)we=kh;
  if(at){const x=Math.floor((C[i]-D*at)/pip/G)+1,y=Math.ceil((C[i]+D*at)/pip/G)-1;if(x>st)st=x;if(y<we)we=y;Z.forEach(z=>z.stap(i,H[i],L[i],at));}}
const naam=`${UIT}/${P}${NUL?'_nul'+NUL:''}`;fs.writeFileSync(naam+'.f64',Buffer.from(new Float64Array(uit).buffer));fs.writeFileSync(naam+'_blok.f64',Buffer.from(new Float64Array(blok).buffer));fs.writeFileSync(`${UIT}/kolommen.json`,JSON.stringify(KOL));
console.log(P,NUL?'nul'+NUL:'echt',uit.length/KOL.length,'bezoeken | draaipunten',alle.som(0,NB),'(half',half.som(0,NB)+', dubbel',twee.som(0,NB)+', voor 2005',oud.som(0,NB)+') | orderblocks open',BL.map(q=>q.z[0].length+q.z[1].length).join('/'));
