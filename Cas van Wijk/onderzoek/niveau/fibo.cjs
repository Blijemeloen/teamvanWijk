// Ronde 101: 1:3 met Fibonacci, los en samen met het geheugen. Regels staan vooraf vast in onderzoek-vanaf-100.md.
// node niveau/fibo.cjs <bin> <uit> <paar> [nul]
// nul = getal: kunstmatige koersen, richting van elke balk willekeurig omgedraaid (controle: ongeveer 25% winnaars).
// Uitvoer per trade: regel, tijd, jaar, kant, uitkomst (0 stop, 1 doel, 2 tijd op), R voor kosten, prijs/inzet, nachten, trend mee, sterk niveau, vers orderblock, weeknummer.
'use strict';
const fs=require('fs'),K=require('../../forex-geheugen/Programma/kern.js');
const[BIN,UIT,P,NUL=0]=process.argv.slice(2),pip=K.pipVan(P),G=K.G,MAX=8640,DOEL=3,BUF=.05;
const b=fs.readFileSync(`${BIN}/${P}.f64`),a=new Float64Array(b.buffer,b.byteOffset,b.byteLength/8),n=a.length/7;
const T=new Float64Array(n),O=new Float64Array(n),H=new Float64Array(n),L=new Float64Array(n),C=new Float64Array(n),DG=new Int32Array(n),MI=new Int32Array(n);
let s=NUL*7919+P.charCodeAt(0)*31+P.charCodeAt(3);const rnd=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
for(let i=0,cp=0,cn=0;i<n;i++){const[t,o,h,l,c,d,m]=a.subarray(7*i,7*i+7);T[i]=t;DG[i]=d;MI[i]=m;
  if(!+NUL||!i){O[i]=o;H[i]=h;L[i]=l;C[i]=c;}else if(rnd()<.5){O[i]=cn*o/cp;H[i]=cn*h/cp;L[i]=cn*l/cp;C[i]=cn*c/cp;}else{O[i]=cn*cp/o;H[i]=cn*cp/l;L[i]=cn*cp/h;C[i]=cn*cp/c;}
  cp=c;cn=C[i];}
// dagen: ATR en trend uit afgesloten dagen
const di=new Int32Array(n),dh=[],dl=[],dc=[];
for(let i=0;i<n;i++){if(!i||DG[i]!==DG[i-1]){dh.push(H[i]);dl.push(L[i]);dc.push(C[i]);}const k=dh.length-1;di[i]=k;if(H[i]>dh[k])dh[k]=H[i];if(L[i]<dl[k])dl[k]=L[i];dc[k]=C[i];}
const ATR=new Float64Array(dh.length);for(let k=0,q=[];k<dh.length;k++){ATR[k]=q.length>=20?q.slice(-20).reduce((x,y)=>x+y)/20:0;q.push(k?Math.max(dh[k],dc[k-1])-Math.min(dl[k],dc[k-1]):dh[k]-dl[k]);}
const trend=d=>d>21?Math.sign(dc[d-1]-dc[d-21]):0,jaar=t=>new Date(t*1000).getUTCFullYear(),week=i=>Math.floor((DG[i]+3)/7);

// regels: nummer = 1000*beweging + terugloop in promille + 10000 bij krappe stop; 20000+ = niveau zonder Fibonacci
const FIB=[.382,.5,.618,.786],uit=[];let mis=0;
const REGELS=z=>{const r=[];FIB.forEach((f,i)=>{r.push({id:z*2000+f*1000,f});if(i<3)r.push({id:100000+z*2000+f*1000,f,f2:FIB[i+1]});});if(z===1)for(let q=30;q<=90;q++)r.push({id:200000+q,f:q/100,los:true});return r.sort((x,y)=>x.f-y.f);};
function handel(id,i,k,inst,stop,vlag){
  const at=ATR[di[i]],r=k*(inst-stop);if(r<.1*at){mis++;return;}
  const doel=inst+k*DOEL*r;let j=i,u=2,x;
  if(k>0?L[i]<=stop:H[i]>=stop){u=0;x=stop;}
  else{const e=Math.min(n,i+MAX);for(j=i+1;j<e;j++){
    if(k>0?L[j]<=stop:H[j]>=stop){u=0;x=k>0?Math.min(stop,O[j]):Math.max(stop,O[j]);break;}
    if(k>0?H[j]>=doel:L[j]<=doel){u=1;x=doel;break;}}
    if(u===2){j=e-1;x=C[j];}}
  uit.push(id,T[i],jaar(T[i]),k,u,k*(x-inst)/r,inst/r,di[j]-di[i],trend(di[i])===k?1:0,vlag[0],vlag[1],week(i));
}
const g=new K.Geheugen(P);
function geheugen(p,k){ // ligt deze prijs op een sterk niveau of in een vers, sterk orderblock?
  const w=g.venster()*pip;let st=0;
  for(let q=Math.ceil((p-w)/pip/G-1e-9);q<=Math.floor((p+w)/pip/G+1e-9)&&!st;q++){const x=g.sterkte(q);if(x.z>=K.STERK&&x.n>=K.MINST)st=1;}
  return[st,g.blokken().some(z=>z.kant===k&&!z.n&&z.s>=1&&p>=z.l&&p<=z.h)?1:0];
}
// beweging van A naar B met draaipunten van z keer ATR; aan beide kanten staat een order klaar
class Beweging{
  constructor(z){this.z=z;this.r=0;this.k={1:null,[-1]:null};this.R=REGELS(z);}
  orders(i){const at=ATR[di[i]];if(!at||di[i]<60)return;
    for(const k of[1,-1]){const q=this.k[k];if(!q||q.i>=this.R.length)continue;
      const leg=k*(q.B-q.A),diep=k*(q.B-(k>0?L[i]:H[i]))/leg;let v=null,vf=-1;
      while(q.i<this.R.length&&diep>=this.R[q.i].f){const m=this.R[q.i++],p=q.B-k*m.f*leg,inst=k>0?Math.min(p,O[i]):Math.max(p,O[i]);
        if(m.los)v=[0,0];else if(vf!==m.f||!v){v=geheugen(p,k);vf=m.f;}
        handel(m.id,i,k,inst,(m.f2?q.B-k*m.f2*leg:q.A)-k*BUF*at,v);}}}
  stap(i){const at=ATR[di[i]],h=H[i],l=L[i],t=this.z*at;if(!at)return;
    if(!this.r){this.r=1;this.h=h;this.l=l;return;}
    if(this.r>0){if(h>=this.h)this.h=h;else if(this.h-l>=t){this.k[-1]={A:this.h,B:l,i:0};this.r=-1;this.l=l;}}
    else if(l<=this.l)this.l=l;else if(h-this.l>=t){this.k[1]={A:this.l,B:h,i:0};this.r=1;this.h=h;}
    if(this.k[1])this.k[1].B=Math.max(this.k[1].B,h);if(this.k[-1])this.k[-1].B=Math.min(this.k[-1].B,l);}
}
const BW=[.5,1,2].map(z=>new Beweging(z)),laatst=[],gedaan=new Set;let nu=0,ns=0,nb=0;
g.opBezoek=(k,r)=>{
  const at=ATR[di[nu]],p=k*G*pip;if(!at)return;const{sterk,blok}=g.aankomst(k,r),inst=r>0?Math.min(p,O[nu]):Math.max(p,O[nu]);
  const doe=id=>[.25,.5,1].forEach((x,q)=>handel(id+q,nu,r,inst,p-r*x*at,[sterk?1:0,blok?1:0]));
  if(sterk&&!laatst.some(x=>x[2]===r&&Math.abs(x[0]-k)<=4&&di[nu]-x[1]<=1)){laatst.push([k,di[nu],r]);while(laatst.length&&di[nu]-laatst[0][1]>1)laatst.shift();ns++;doe(300000);}
  if(blok){const s=blok.tf+blok.l+'_'+blok.h+r;if(!gedaan.has(s)){gedaan.add(s);nb++;doe(300010);}}
  if(!sterk&&!blok&&((k%7)+7)%7===3)doe(300020);
};
for(let i=0;i<n;i++){
  for(const w of BW)w.orders(i);
  nu=i;g.balk(DG[i]*K.DAG+(MI[i]+420)%1440*60,300,O[i],H[i],L[i],C[i]);
  for(const w of BW)w.stap(i);
}
fs.writeFileSync(`${UIT}/${P}${+NUL?'_nul'+NUL:''}.f64`,Buffer.from(new Float64Array(uit).buffer));
console.log(P,+NUL?'nul'+NUL:'echt',uit.length/12,'trades | sterke niveaus',ns,'| verse orderblocks',nb,'| overgeslagen door gat',mis);
