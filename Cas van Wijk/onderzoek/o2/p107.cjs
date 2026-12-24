// Ronde 107. A: wat FTMO nu vraagt (risico per idee, marge). B: BTC in een dalende fase. C: meer pogingen binnen dezelfde 90 dagen.
const fs=require('fs'),{donH}=require('./stratH.cjs'),DAY=864e5,HR=36e5;

// A. Een idee = alle posities in één markt en één richting; opnieuw instappen binnen een uur telt door.
// Uitslag = gesloten plus open resultaat in procenten van het startsaldo, op het slechtste punt van elke kwartierkaars.
// max: grens per idee. Een nieuwe positie wordt zo klein dat het idee, als alles nu op zijn stop gaat, niet onder -max komt; blijft er minder dan een kwart over, dan geen instap.
// hef: hefboom per markt, bijvoorbeeld {XAU:50,BTC5:3.33}; marge = nodige marge in delen van het vermogen. weiger: geen instap als de marge boven het vermogen komt, zoals MT5 doet.
function meter({max,hef,weiger}={}){const I=new Map(),T={diep:[],marge:0,nee:0},sl=(mi,d)=>mi*2+(d>0?1:0),leeft=(q,t)=>q&&(q.open>0||q.laatst+HR>t);
 const som=(q,prijs)=>q.ps.reduce((s,p)=>s+p.net+p.u*((p.tc!=null?p.close:prijs(p))-p.e)*p.d,0);
 return {T,past(waarde,naam,pos,bal,markets,koers){if(!weiger)return true;const eq=bal+pos.reduce((s,p)=>s+p.u*(koers(p)-p.e)*p.d,0),m=waarde/hef[naam]+pos.reduce((s,p)=>s+p.u*koers(p)/hef[markets[p.m].name],0);if(m<=eq)return true;T.nee++;return false},
  ruimte(mi,d,t,rk){if(!max)return rk;const q=I.get(sl(mi,d)),r=max+(leeft(q,t)?som(q,p=>p.sl):0);T.over=r;return r<rk*.25?0:Math.min(rk,r)},
  open(p,mi,t){const k=sl(mi,p.d);let q=I.get(k);if(!leeft(q,t)){q={ps:[],laag:0,open:0,laatst:0};I.set(k,q);T.diep.push(q)}q.ps.push(p);q.open++},
  bar(t,pos,slechtst,vermogen,markets,koers){for(const q of I.values()){if(!leeft(q,t))continue;let n=0;for(const p of q.ps)if(p.tc!=null)q.laatst=Math.max(q.laatst,p.tc);else n++;q.open=n;q.laag=Math.min(q.laag,som(q,slechtst))}
   if(hef&&pos.length)T.marge=Math.max(T.marge,pos.reduce((s,p)=>s+p.u*koers(p)/hef[markets[p.m].name],0)/vermogen)},
  slechtste(){return T.diep.reduce((m,q)=>Math.min(m,q.laag),0)}}}

// B. Fase van BTC: -1 = dalend, 1 = niet. H = maand 18 tot 30 na een halvering. M, F en S komen uit fase.csv (map via TVW_FASE, gemaakt door crypto/fase107.py): dag,M,F,S.
const HALF=[Date.UTC(2012,10,28),Date.UTC(2016,6,9),Date.UTC(2020,4,11),Date.UTC(2024,3,20)];
const maanden=(t,m)=>{const d=new Date(t);return Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+m,d.getUTCDate())};
function fase(n){if(n==='H'){const R=HALF.map(h=>[maanden(h,18),maanden(h,30)]);return t=>R.some(([a,b])=>t>=a&&t<b)?-1:1}
 const [kop,...rij]=fs.readFileSync(process.env.TVW_FASE+'/fase.csv','utf8').trim().split('\n').map(l=>l.split(',')),i=kop.indexOf(n);if(i<1)throw Error('fase '+n);
 const M=new Map(rij.filter(r=>r[i]!=='').map(r=>[+r[0],+r[i]]));return t=>M.get(Math.floor(t/DAY))??1}
// btcfase = 'H','M','F','S': in de dalende fase alleen short (zelfde regel gespiegeld), anders alleen long. Met een 0 erachter ('H0'): in de dalende fase niets.
function btcfase(naam,p){const uit=naam.endsWith('0'),f=fase(naam.replace('0','')),b=donH({...p,both:true});
 return {...b,orders(B,i,c,a){const r=f(B[i].t);if(r<0&&uit)return [];return (b.orders.call(this,B,i,c,a)||[]).filter(o=>o.dir===r)}}}

// C. Plan met herstart. Zelfde rekenwijze als o2/p103.cjs (leer), met het aantal extra pogingen k erbij.
// Een verloren rekening is met k>0 een nieuwe start op de volgende dag, min lam; bij k=0 -L. Keuze OP = zelf opgeven en dezelfde dag opnieuw beginnen.
const F=[0,.1,.25,.5,.75,1,1.25],OP=F.length,ST=.5,nE=doel=>Math.round((10+doel)/ST)+1,i0=Math.round(10/ST);
function leer(X,{K=1,lam=.05,L=2,D=90,wacht=0}={}){const S=[0,1].map(s=>X.filter(x=>x.s===s));if(S.some(s=>s.length<30))throw Error('te weinig dagen per stand van de resultaatlijn');const W=[],plan=[];
 for(let k=0;k<K;k++){const weg=k?(d,s)=>W[k-1][d][s]-lam:()=>-L;
  const stap=(doel,win)=>{const n=nE(doel),V=[[new Float64Array(n),new Float64Array(n)]],A=[];
   for(let d=1;d<=D;d++){const v=[new Float64Array(n),new Float64Array(n)],a=[new Array(n).fill(0),new Array(n).fill(0)],w=win(d-1),kw=[weg(d-1,0),weg(d-1,1)],P=V[d-1];
    for(let s=0;s<2;s++)for(let i=1;i<n-1;i++){const e=90+i*ST;let best=-1e9,bi=0;
     for(let f=0;f<F.length;f++){let q=0;for(const x of S[s]){const lo=e*(1+x.dip*F[f]);if(lo<=90||lo<=e-5){q+=kw[x.s2];continue}const y=e*(1+x.ret*F[f]);if(y>=100+doel){q+=w[x.s2];continue}
       const g=(y-90)/ST,j=Math.min(n-2,Math.floor(g)),r=Math.min(1,g-j),p=P[x.s2];q+=(j<=0?kw[x.s2]:p[j])*(1-r)+(j+1>=n-1?w[x.s2]:p[j+1])*r}q/=S[s].length;if(q>best+1e-9){best=q;bi=f}}
     if(k&&W[k-1][d][s]-lam>best+1e-9){best=W[k-1][d][s]-lam;bi=OP}v[s][i]=best;a[s][i]=bi}
    V.push(v);A.push(a)}return {V,A}};
  const f2=stap(5,()=>[1,1]),f1=stap(10,d=>d-wacht>0?[f2.V[d-wacht][0][i0],f2.V[d-wacht][1][i0]]:[0,0]);W.push(f1.V.map(v=>[v[0][i0],v[1][i0]]));plan.push({f1:f1.A,f2:f2.A})}
 return {F,ST,D,K,lam,L,plan,waarde:W.map(w=>w[D])}}
// Stuur uit een bestand. Antwoord: risicofactor of 'op'. k = pogingen die er na deze nog zijn.
function stuur(bestand){const P=JSON.parse(fs.readFileSync(bestand,'utf8'));return ({eq,target,left,s,k=0})=>{const A=P.plan[Math.min(k,P.K-1)][target===5?'f2':'f1'],n=nE(target===5?5:10),d=Math.max(0,Math.min(A.length-1,Math.ceil(left)-1)),i=Math.max(1,Math.min(n-2,Math.round((eq-90)/P.ST))),a=A[d][s][i];return a===OP?'op':P.F[a]}}
// D. Ronde 130: plan zonder klok. stil = de kolom "d dagen over" uit een geleerd plan voor alle dagen, onder de start nooit meer risico dan op de start.
function stil(P,d=120){const kol=A=>[[0,1].map(s=>{const r=A[Math.min(d,A.length)-1][s];if(r.slice(1,-1).includes(OP))throw Error('opgeven kan niet in een plan zonder klok');return r.map((a,i)=>i<i0&&P.F[a]>P.F[r[i0]]?r[i0]:a)})];
 return {...P,plan:P.plan.map(p=>({f1:kol(p.f1),f2:kol(p.f2)}))}}
// hand = een handvol getallen: {een:{f1:[[8,.5],[-99,1.25]],f2:[...]},twee:{...},uit:0}. [grens,factor] = factor vanaf zoveel procent boven de start, hoogste grens eerst; uit = keer deze factor als de resultaatlijn uit vorm is.
function hand({een,twee,uit=0}){const F=[0],nr=f=>{const i=F.indexOf(f);if(i>=0)return i;if(F.length===OP)F.push(null);return F.push(f)-1},kol=(L,doel)=>[[uit,1].map(m=>Array.from({length:nE(doel)},(_,i)=>nr(m*L.find(([g])=>i*ST-10>=g)[1])))];
 return {ST,K:2,plan:[twee,een].map(p=>({f1:kol(p.f1,10),f2:kol(p.f2,5)})),F}}
module.exports={meter,fase,btcfase,leer,stuur,stil,hand};
// node o2/p107.cjs <uitvoer.json> '{"K":3,"lam":0.05,"L":2,"zonder":[2019,2020]}' dagen.json [...]
// node o2/p107.cjs <uitvoer.json> '{"stil":120}' <geleerd plan.json>   en   node o2/p107.cjs <uitvoer.json> '{"hand":{...}}'
if(require.main===module){const [uit,o,...B]=process.argv.slice(2),{zonder=[],...p}=JSON.parse(o);
 if(p.stil||p.hand){fs.writeFileSync(uit,JSON.stringify(p.hand?hand(p.hand):stil(JSON.parse(fs.readFileSync(B[0],'utf8')),p.stil)));process.exit()}
 const X=B.flatMap(b=>JSON.parse(fs.readFileSync(b,'utf8'))).filter(x=>!zonder.includes(new Date(x.d*DAY).getUTCFullYear())),t=leer(X,p);
 fs.writeFileSync(uit,JSON.stringify(t));console.log(uit.split('/').pop(),'dagen',X.length,'waarde uit/in vorm',t.waarde.map(w=>w.map(v=>v.toFixed(3)).join('/')).join(' | '))}
