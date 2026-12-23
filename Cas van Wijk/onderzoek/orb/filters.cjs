// Ronde 108, stap 2: helpt een filter? Verschil in R per trade met de basis over 4 sessies (gewone starttijd) x 19 doelen, hoge kosten; onzekerheid uit maanden opnieuw trekken.
// node orb/filters.cjs <map met uitkomsten> <voorvoegsel> [uit.json]
const C=require('./cijfers.cjs'),fs=require('fs');const [map,voor,uit]=process.argv.slice(2),D=C.lees(map,voor),{veld}=C;const SE=[2,7,12,17];
let zaad=108;const kans=()=>{zaad=(zaad*1664525+1013904223)>>>0;return zaad/4294967296};
const mnd=t=>{const d=new Date(t*1000);return d.getUTCFullYear()*12+d.getUTCMonth()};
// nieuwskalender ontbreekt van 8 april t/m december 2025: die maanden tellen bij dat filter aan beide kanten niet mee
const gat=t=>t>=C.T(2025,3,8)&&t<C.T(2026);
function som(c,s,[a,z],zonder){const m0=mnd(a),n=mnd(z-1)-m0+1,S=new Float64Array(n*19),N=new Float64Array(n*19);for(let j=0;j<19;j++){const v=D.get(c,s,j);if(!v)continue;for(let r=C.zoek(v,a);r<v.n&&veld.in(v,r)<z;r++){const t=veld.in(v,r);if(zonder&&gat(t))continue;const k=(mnd(t)-m0)*19+j;S[k]+=veld.netto(v,r)/veld.risico(v,r);N[k]++}}return {S,N,n}}
// gemiddelde over de 19 doelen van (som R / aantal), met gewicht w per maand
function gem(x,w){let g=0,k=0;for(let j=0;j<19;j++){let s=0,n=0;for(let m=0;m<x.n;m++){const q=w?w[m]:1;if(q){s+=q*x.S[m*19+j];n+=q*x.N[m*19+j]}}if(n){g+=s/n;k++}}return k?g/k:0}
const f=x=>(x>=0?'+':'')+x.toFixed(3),U=[];
for(let s=1;s<C.NS;s++){const r={soort:C.SOORT[s],s};for(const p in C.PER){const per=C.PER[p],z=s===10,B=SE.map(c=>som(c,0,per,z)),F=SE.map(c=>som(c,s,per,z)),d=SE.map((_,i)=>gem(F[i])-gem(B[i])),n=B[0].n;const tr=(X)=>X.reduce((q,x)=>q+x.N.reduce((a,b)=>a+b,0),0)/19;
  const boot=[];for(let q=0;q<1000;q++){const w=new Uint8Array(n);for(let i=0;i<n;i++)w[Math.floor(kans()*n)]++;boot.push(SE.reduce((a,_,i)=>a+gem(F[i],w)-gem(B[i],w),0)/4)}boot.sort((a,b)=>a-b);
  r[p]={verschil:d.reduce((a,b)=>a+b,0)/4,per:d,laag:boot[9],hoog:boot[989],plus:d.filter(x=>x>0).length,niveau:F.reduce((a,x)=>a+gem(x),0)/4,trades:tr(F)/tr(B)}}
 r.helpt=r.training.verschil>0&&r.validatie.verschil>0&&r.training.plus>=3&&r.validatie.plus>=3&&r.training.laag>0;U.push(r);
 console.log(r.soort.padEnd(20),'verschil training',f(r.training.verschil),'[99% vanaf',f(r.training.laag)+']',r.training.plus+'/4','| validatie',f(r.validatie.verschil),r.validatie.plus+'/4','| test',f(r.test.verschil),r.test.plus+'/4','| niveau',f(r.training.niveau),f(r.validatie.niveau),f(r.test.niveau),'| trades',(r.training.trades*100).toFixed(0)+'%',r.helpt?'  HELPT':'')}
if(uit)fs.writeFileSync(uit,JSON.stringify(U));
