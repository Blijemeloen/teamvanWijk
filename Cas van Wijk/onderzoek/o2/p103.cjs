// Ronde 103. A: risicostuur met dynamisch programmeren. B: elke trendeenheid een eigen kanaallengte.
// Stuurtabel: per fase (1/2), resterende dagen, stand en resultaatlijn (0 = uit vorm, 1 = in vorm) het beste risico als factor van fase 1.
const fs=require('fs'),{donH}=require('./stratH.cjs'),DAY=864e5;
const F=[0,.1,.25,.5,.75,1,1.25],ST=.5;
const nE=target=>Math.round((10+target)/ST)+1; // standen 90 t/m 100+doel
// Dagresultaten van het pakket op risicofactor 1, met de stand van de resultaatlijn aan het begin van die dag.
function dagen({P,phase,sh,k0,tEnd,opts}){const o={...opts,noLimit:true,rec:[]};phase(P,k0,tEnd,1e9,o);const e=o.rec,x=[];
 for(let i=1;i+1<e.length;i++)x.push({d:e[i][0],s:sh.get(e[i][0])===0?0:1,s2:sh.get(e[i+1][0])===0?0:1,ret:e[i+1][1]/e[i][1]-1,dip:Math.min(0,e[i+1][2]/e[i][1]-1)});return x}
// Terugrekenen vanaf de laatste dag. L = straf per verloren rekening, in geslaagde starts.
// later = a: wie na D dagen nog leeft krijgt a × de kans om binnen H dagen alsnog te slagen; na dag D geldt het plan voor H dagen.
function leer(X,{L=1,D=90,later=0,H=365}={}){const S=[0,1].map(s=>X.filter(x=>x.s===s));if(S.some(s=>s.length<30))throw Error('te weinig dagen per stand van de resultaatlijn');
 const stap=(target,V0,win,D)=>{const n=nE(target),V=[V0],A=[];for(let d=1;d<=D;d++){const v=[new Float64Array(n),new Float64Array(n)],a=[new Uint8Array(n),new Uint8Array(n)],prev=V[d-1],w=win(d-1);
   for(let s=0;s<2;s++)for(let i=1;i<n-1;i++){const e=90+i*ST;let best=-1e9,bi=0;for(let f=0;f<F.length;f++){let q=0;for(const x of S[s]){const lo=e*(1+x.dip*F[f]);if(lo<=90||lo<=e-5){q-=L;continue}const y=e*(1+x.ret*F[f]);if(y>=100+target){q+=w[x.s2];continue}const g=(y-90)/ST,j=Math.min(n-2,Math.floor(g)),r=Math.min(1,g-j),p=prev[x.s2],hi=j+1>=n-1?w[x.s2]:p[j+1];q+=(j<=0?-L*(1-r):p[j]*(1-r))+hi*r}q/=S[s].length;if(q>best+1e-9){best=q;bi=f}}v[s][i]=best;a[s][i]=bi}
   V.push(v);A.push(a)}return {V,A}};
 const nul=t=>[new Float64Array(nE(t)),new Float64Array(nE(t))],i0=Math.round(10/ST),kaal=x=>x.A.map(a=>a.map(q=>[...q]));
 const paar=(D,e1,e2)=>{const f2=stap(5,e2,()=>[1,1],D),f1=stap(10,e1,d=>[f2.V[d][0][i0],f2.V[d][1][i0]],D);return {f1,f2}};
 const lang=later?paar(H,nul(10),nul(5)):null,rest=(f,t)=>later?f.V[H-D].map(v=>v.map(q=>q*later)):nul(t);
 const kort=paar(D,rest(lang?.f1,10),rest(lang?.f2,5)),u={F,ST,D,L,f1:kaal(kort.f1),f2:kaal(kort.f2),waarde:[0,1].map(q=>kort.f1.V[D][q][i0])};
 if(later)Object.assign(u,{later,H,g1:kaal(lang.f1).slice(0,H-D),g2:kaal(lang.f2).slice(0,H-D)});return u}
function stuur(bestand){const P=JSON.parse(fs.readFileSync(bestand,'utf8'));return ({eq,target,left,s,el})=>{const na=P.later&&el>=P.D,A=na?(target===5?P.g2:P.g1):target===5?P.f2:P.f1,n=nE(target===5?5:10),d=Math.max(0,Math.min(A.length-1,Math.ceil(P.later?(na?P.H:P.D)-el:left)-1));const i=Math.max(1,Math.min(n-2,Math.round((eq-90)/P.ST)));return P.F[A[d][s][i]]}}
// Vuistregel die de geleerde tabel in gewone stappen navolgt. b = basis, w1/w2 = wachten buiten vorm zolang er meer dagen over zijn (fase 1/2), doel=false zet het gas terug vlak voor het doel uit, v = vloer zoveel punten hoger (daaronder 0,05 om te kunnen herstellen).
// Ronde 128: uv = risico buiten vorm zodra het wachten voorbij is (1 = zoals in vorm).
const regel=({b=.75,w1=60,w2=30,doel=true,v=0,uv=1}={})=>({eq,target,left,s})=>{if(!s&&left>(target===5?w2:w1))return 0;const x=eq-v;let f=x<91?(v?.05:0):x<92?.1:x<93?.25:x<94?.5:b;if(!s)f*=uv;const rest=100+target-eq;if(doel)f=Math.min(f,rest<1?.25:rest<2.5?.5:b);return f};
// B: per kanaallengte één eenheid, eigen naam zodat ze elkaar niet tellen als bijkoop.
const snelheden=(Ns,tag,p={})=>Ns.map(N=>donH({N,X:24,sk:3,U:1,step:1,tf:0,both:false,tag:tag+N,...p}));
module.exports={dagen,leer,stuur,regel,snelheden};
// Jaar eruit: leer per testjaar op alle andere jaren, zonder dat jaar en het jaar erna. node o2/p103.cjs <uitvoer> <L> <later> dagen1.json dagen2.json ...
// Ronde 128: met ZELF=1 leert hij juist op het testjaar zelf en de D dagen erna. Dat is alleen een bovengrens, nooit een keuze. Ronde 129: D=180 in de omgeving = een half jaar (standaard 90).
if(require.main===module){const [uit,L,later,...B]=process.argv.slice(2),X=B.flatMap(b=>JSON.parse(fs.readFileSync(b,'utf8'))),jr=x=>new Date(x.d*DAY).getUTCFullYear(),D=+(process.env.D||90);
 for(let y=2018;y<=2026;y++){const a=Date.UTC(y,0,1)/DAY,e=Date.UTC(y+1,0,1)/DAY+D,Z=X.filter(process.env.ZELF?x=>x.d>=a&&x.d<e:x=>jr(x)!==y&&jr(x)!==y+1);fs.writeFileSync(uit+'-'+y+'.json',JSON.stringify(leer(Z,{L:+L,later:+later,D})));console.log(y,'dagen',Z.length)}}
