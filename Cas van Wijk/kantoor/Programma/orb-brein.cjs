'use strict'
// Brein van TVW-ORB: beantwoordt vaste vragen over alle uitbraken, bedenkt zelf nieuwe regels, toetst die op de historie
// en volgt de beste op uitbraken die er bij het bedenken nog niet waren. Pas dan kan een regel 'gevalideerd' worden. Plaatst geen orders.
const {DOELEN,doelNaam}=require('./orb-motor.cjs'),{OPZET}=require('./orb-boek.cjs')
const D1=DOELEN.findIndex(d=>d.soort==='rr'&&d.waarde===1)
const PERIODEN={training:[20070101,20190101],validatie:[20190101,20230101],test:[20230101,99999999]}
// Eisen. Historie kiest alleen wat gevolgd wordt; het oordeel valt op nieuwe uitbraken.
// Er zijn maar drie keurmomenten, want wie na elke trade kijkt vindt vanzelf een keer toeval. t 3 op drie momenten, bij tien regels: samen ongeveer 4% kans op een toevalstreffer.
const EIS={training:300,later:75,winstfactor:1.1,volgen:10,keuring:[60,120,240],nieuwFactor:1.2,nieuwT:3}
const GETAL=['minutenNa','rangeBp','rangeX','rangeAtr','atrX','volX','deel'],KEUZE=['richting','weekdag','ema','h1','h4','nieuws']
const DAGEN=['zondag','maandag','dinsdag','woensdag','donderdag','vrijdag','zaterdag']
const nl=(x,n=2)=>x==null||!Number.isFinite(x)?'–':(x>0?'+':'')+x.toFixed(n).replace('.',','),pct=x=>x==null||!Number.isFinite(x)?'–':(x*100).toFixed(0)+'%'
const weekdag=d=>new Date(Date.UTC(Math.floor(d/1e4),Math.floor(d/100)%100-1,d%100)).getUTCDay()
function kolommen(boek){
 const n=boek.length,k={n,dag:Int32Array.from(boek,r=>r.dag),maand:Int32Array.from(boek,r=>Math.floor(r.dag/1e4)*12+Math.floor(r.dag/100)%100),opzet:Int8Array.from(boek,r=>r.opzet),extra:Float64Array.from(boek,r=>r.extra),R:DOELEN.map((_,j)=>Float64Array.from(boek,r=>r.R[j]))}
 for(const f of [...GETAL,'range','ema','h1','h4','nieuws','vals','gedraaid','mfe','mae','richting'])k[f]=Float64Array.from(boek,r=>r[f]==null?NaN:r[f])
 k.weekdag=Float64Array.from(boek,r=>weekdag(r.dag));return k
}
// Gemiddelde, winstfactor en t over maandtotalen (trades in dezelfde maand hangen samen).
function cijfer(k,j,mag,hoog=false){
 const R=k.R[j];let n=0,s=0,w=0,plus=0,min=0,m=-1,ms=0,M=0,a=0,b=0;const sluit=()=>{if(m>=0){M++;a+=ms;b+=ms*ms}ms=0}
 for(let i=0;i<k.n;i++){if(!mag(i))continue;const x=R[i]-(hoog?k.extra[i]:0);if(k.maand[i]!==m){sluit();m=k.maand[i]}ms+=x;n++;s+=x;if(x>0){w++;plus+=x}else min-=x}
 sluit();const g=a/M,sd=M>1?Math.sqrt((b-M*g*g)/(M-1)):NaN
 return {n,m:n?s/n:null,win:n?w/n:null,pf:min>0?plus/min:n?Infinity:null,t:M>1&&sd>0?g/(sd/Math.sqrt(M)):null}
}
const in_=(k,p)=>i=>k.dag[i]>=PERIODEN[p][0]&&k.dag[i]<PERIODEN[p][1]
// ---- vaste vragen. nieuwVanaf: eerste dag die na het onderzoek is bijgekomen.
function vragen(boek,j=D1,nieuwVanaf=99999999){
 // Totalen gaan over de vier gewone sessies. 'Azië een uur later' staat er apart bij en telt niet dubbel mee.
 const k=kolommen(boek),P=Object.keys(PERIODEN),deel=(naam,test0,los=false)=>{const test=los?test0:i=>k.opzet[i]<4&&test0(i);const c=P.map(p=>{const q=in_(k,p);return cijfer(k,j,i=>q(i)&&test(i))}),n=cijfer(k,j,i=>k.dag[i]>=nieuwVanaf&&test(i));return {naam,c,nieuw:n}}
 const rij=x=>[x.naam,x.c.reduce((a,c)=>a+c.n,0),...x.c.map(c=>nl(c.m,3)),x.nieuw.n?nl(x.nieuw.m,3)+' ('+x.nieuw.n+')':'–'],kop=['','uitbraken','2007-2018','2019-2022','2023 tot nu','nieuw']
 const alle=i=>k.opzet[i]<4,uit=[],zet=(id,vraag,zin,kopjes,rijen)=>uit.push({id,vraag,zin,kop:kopjes,rijen})
 const altijd=L=>L.filter(x=>x.c.every(c=>c.m>0)),lijst=(id,vraag,L,wat)=>{const goed=altijd(L),best=[...L].sort((a,b)=>Math.min(...b.c.map(c=>c.m))-Math.min(...a.c.map(c=>c.m)))[0]
  zet(id,vraag,goed.length?goed.map(x=>x.naam).join(', ')+' '+(goed.length>1?'zijn':'is')+' in alle drie de perioden positief na kosten.':'Geen enkele '+wat+' is in alle drie de perioden positief na kosten. Het minst slecht is '+best.naam+'.',kop,L.map(rij))}
 lijst('sessie','Welke sessie presteert het best?',OPZET.map((o,n)=>deel(o.naam,i=>k.opzet[i]===n,true)),'sessie')
 lijst('dag','Welke dagen presteren het best?',[1,2,3,4,5].map(d=>deel(DAGEN[d],i=>k.weekdag[i]===d)),'dag')
 lijst('range','Welke rangegrootte is het meest geschikt?',[[0,.5,'tot 0,5x normaal'],[.5,.75,'0,5 tot 0,75x'],[.75,1,'0,75 tot 1x'],[1,1.5,'1 tot 1,5x'],[1.5,99,'meer dan 1,5x normaal']].map(([a,b,n])=>deel(n,i=>k.rangeX[i]>=a&&k.rangeX[i]<b)),'rangegrootte')
 {const L=DOELEN.map((d,q)=>{const c=P.map(p=>{const w=in_(k,p);return cijfer(k,q,i=>w(i)&&alle(i))});return {naam:doelNaam(d),c,nieuw:cijfer(k,q,i=>k.dag[i]>=nieuwVanaf&&alle(i))}});lijst('doel','Welke take-profit werkt het best?',L,'take-profit')}
 const deel1=(f,test)=>{let n=0,s=0;for(let i=0;i<k.n;i++)if(test(i)&&!Number.isNaN(f[i])){n++;s+=f[i]}return n?s/n:null}
 {const r=OPZET.map((o,n)=>[o.naam,...P.flatMap(p=>{const q=in_(k,p);return [pct(deel1(k.vals,i=>q(i)&&k.opzet[i]===n))]}),pct(deel1(k.gedraaid,i=>k.opzet[i]===n))]);zet('vals','Hoe vaak is een uitbraak vals?','Binnen een uur sluit '+pct(deel1(k.vals,alle))+' van de uitbraken weer in de range. '+pct(deel1(k.gedraaid,alle))+' raakt daarna zelfs de andere kant voor het einde van de sessie.',['','vals 2007-2018','vals 2019-2022','vals 2023 tot nu','andere kant geraakt'],r)}
 {const med=(f,test)=>{const a=[];for(let i=0;i<k.n;i++)if(test(i))a.push(f[i]);return a.length?a.sort((x,y)=>x-y)[a.length>>1]:null},haalt=(x,test)=>deel1(k.mfe.map(m=>m>=x?1:0),test),A=[...OPZET.map((o,n)=>[o.naam,i=>k.opzet[i]===n]),['Alles',alle]]
  zet('door','Hoe ver loopt de prijs door?','Gemiddeld loopt de prijs '+nl(deel1(k.mfe,alle)).replace('+','')+'x de stopafstand door. Hij haalt 1x in '+pct(haalt(1,alle))+' en 2x in '+pct(haalt(2,alle))+' van de gevallen, voor de stop of het einde van de sessie.',['','gemiddeld','midden','haalt 1x','haalt 2x','haalt 3x'],A.map(([n,t])=>[n,nl(deel1(k.mfe,t)).replace('+',''),nl(med(k.mfe,t)).replace('+',''),pct(haalt(1,t)),pct(haalt(2,t)),pct(haalt(3,t))]))
  const w=i=>k.mfe[i]>=1;zet('tegen','Hoe ver gaat de prijs eerst tegen de positie in?','Uitbraken die later 1x de stopafstand halen, gaan eerst gemiddeld '+nl(deel1(k.mae,w)).replace('+','')+'x tegen de positie in. Een kortere stop raakt dus ook veel winnaars.',['','alle uitbraken','die later 1x halen','die later 2x halen'],A.map(([n,t])=>[n,nl(deel1(k.mae,t)).replace('+',''),nl(deel1(k.mae,i=>t(i)&&w(i))).replace('+',''),nl(deel1(k.mae,i=>t(i)&&k.mfe[i]>=2)).replace('+','')]))}
 {const L=[['met de trend EMA50/200 mee',i=>k.ema[i]===1],['tegen de trend EMA50/200 in',i=>k.ema[i]===-1],['met H1 mee',i=>k.h1[i]===1],['tegen H1 in',i=>k.h1[i]===-1],['met H4 mee',i=>k.h4[i]===1],['tegen H4 in',i=>k.h4[i]===-1],['drukke markt (ATR ≥ 1,25x)',i=>k.atrX[i]>=1.25],['rustige markt (ATR < 0,75x)',i=>k.atrX[i]<.75],['volume ≥ 1,5x',i=>k.volX[i]>=1.5],['volume < 1x',i=>k.volX[i]<1],['groot nieuws rond de instap',i=>k.nieuws[i]===1],['kaars ≥ 50% buiten de range',i=>k.deel[i]>=.5],['uitbraak binnen een kwartier',i=>k.minutenNa[i]<=15],['uitbraak na meer dan twee uur',i=>k.minutenNa[i]>120]].map(([n,t])=>deel(n,t)),basis=deel('alles',alle),slecht=L.filter(x=>x.c.every((c,q)=>c.m<basis.c[q].m)),goed=L.filter(x=>x.c.every((c,q)=>c.m>basis.c[q].m))
  zet('omstandigheden','Welke omstandigheden veroorzaken verlies?','In alle drie de perioden slechter dan gemiddeld: '+(slecht.map(x=>x.naam).join(', ')||'geen')+'. Steeds beter dan gemiddeld: '+(goed.map(x=>x.naam).join(', ')||'geen')+(altijd(L).length?'.':'. Winstgevend na kosten is geen van alle.'),kop,[basis,...L].map(rij))}
 {const regels=[20,60,120].map(N=>{const aan=new Uint8Array(k.n),h=OPZET.map(()=>[]);for(let i=0;i<k.n;i++){const q=h[k.opzet[i]];aan[i]=q.length>=N&&q.slice(-N).reduce((a,x)=>a+x,0)>0?1:0;q.push(k.R[j][i])}return {N,aan}}),L=regels.flatMap(r=>[deel('aan: laatste '+r.N+' in de plus',i=>r.aan[i]===1),deel('uit: laatste '+r.N+' in de min',i=>r.aan[i]===0)]),helpt=[0,2,4].filter(q=>L[q].c.every((c,p)=>c.m>L[q+1].c[p].m))
  const nu=OPZET.map((o,n)=>{const q=[];for(let i=k.n-1;i>=0&&q.length<60;i--)if(k.opzet[i]===n)q.push(k.R[j][i]);return [o.naam,q.length?q.reduce((a,x)=>a+x,0)/q.length:null]})
  zet('uit','Wanneer kan de strategie beter uit?',(altijd(L).length?altijd(L).map(x=>x.naam).join(' en ')+' is in alle drie de perioden positief.':'Uitzetten na een slechte reeks redt de strategie niet: ook dan blijft hij niet in alle perioden positief.')+(helpt.length?' Wel is het verlies kleiner als de laatste '+helpt.map(q=>[20,60,120][q/2]).join(' of ')+' uitbraken samen winst gaven.':'')+' Laatste 60 per sessie: '+nu.map(x=>x[0]+' '+nl(x[1],2)+'R').join(', ')+'.',kop,L.map(rij))}
 lijst('richting','Geeft BUY of SELL betere resultaten?',[deel('BUY',i=>k.richting[i]===1),deel('SELL',i=>k.richting[i]===-1)],'richting')
 return uit
}
// ---- zelf regels bedenken: {o: opzet of -1, j: doel, v: [[kenmerk, '<'|'>'|'=', waarde], ...]}
const sleutel=h=>h.o+'/'+h.j+'/'+h.v.map(x=>x.join('')).sort().join('&')
const test1=(k,[f,op,w])=>{const c=k[f];return op==='='?i=>c[i]===w:op==='<'?i=>c[i]<=w:i=>c[i]>=w}
const hash=s=>{let x=2166136261;for(let i=0;i<s.length;i++)x=Math.imul(x^s.charCodeAt(i),16777619);return x>>>0}
const past=(k,h)=>{const T=h.v.map(x=>test1(k,x));return i=>(h.o<0?k.opzet[i]<4:k.opzet[i]===h.o)&&T.every(t=>t(i))}
const WOORD={richting:x=>x>0?'alleen BUY':'alleen SELL',weekdag:x=>'op '+DAGEN[x],ema:x=>['tegen de EMA50/200-trend','EMA50/200 zonder richting','met de EMA50/200-trend'][x+1],h1:x=>x>0?'met H1 mee':'tegen H1 in',h4:x=>x>0?'met H4 mee':'tegen H4 in',nieuws:x=>x?'rond groot nieuws':'zonder groot nieuws'},MAAT={minutenNa:'minuten na de range',rangeBp:'range in honderdste procenten',rangeX:'range t.o.v. normaal',rangeAtr:'range in ATR',atrX:'ATR t.o.v. normaal',volX:'volume t.o.v. normaal',deel:'deel van de kaars buiten de range'}
const tekst=h=>(h.o<0?'Alle sessies':OPZET[h.o].naam)+', doel '+doelNaam(DOELEN[h.j])+(h.v.length?', '+h.v.map(([f,op,w])=>op==='='?WOORD[f](w):MAAT[f]+(op==='<'?' ≤ ':' ≥ ')+String(w).replace('.',',')).join(', '):'')
function Zoeker(boek,stand={}){
 const k=kolommen(boek),tr=in_(k,'training'),va=in_(k,'validatie'),te=in_(k,'test');let z=(stand.zaad||108)>>>0;const kans=()=>{z=(Math.imul(z,1664525)+1013904223)>>>0;return z/4294967296},kies=a=>a[Math.floor(kans()*a.length)]
 // Grenzen komen uit de training: elke 5% van de verdeling.
 const grens=Object.fromEntries(GETAL.map(f=>{const a=[];for(let i=0;i<k.n;i++)if(tr(i)&&!Number.isNaN(k[f][i]))a.push(k[f][i]);a.sort((x,y)=>x-y);return [f,[...new Set(Array.from({length:19},(_,q)=>a[Math.floor(a.length*(q+1)/20)]))]]}))
 const waarden={richting:[1,-1],weekdag:[1,2,3,4,5],ema:[1,-1],h1:[1,-1],h4:[1,-1],nieuws:[0,1]},nieuw=()=>{const f=kies([...GETAL,...KEUZE]);return waarden[f]?[f,'=',kies(waarden[f])]:[f,kies(['<','>']),kies(grens[f])]}
 const gezien=new Set(stand.gezien||[]);// hashes van alle geteste regels, zodat het brein niets dubbel test
let top=(stand.top||[]).slice(),getest=stand.getest||gezien.size,door=stand.door||[0,0,0],kruis=stand.kruis||[0,0,0,0]
 // Een nieuwe regel is helemaal nieuw, of een aanpassing van een van de vijftig beste op de training.
 function bedenk(){const basis=top.length&&kans()<.6?kies(top):null;if(!basis)return {o:Math.floor(kans()*6)-1,j:Math.floor(kans()*DOELEN.length),v:Array.from({length:1+Math.floor(kans()*2)},nieuw)}
  const h={o:basis.h.o,j:basis.h.j,v:basis.h.v.map(x=>[...x])},w=kans()
  if(w<.2)h.j=Math.floor(kans()*DOELEN.length);else if(w<.35)h.o=Math.floor(kans()*6)-1;else if(w<.6&&h.v.length<3)h.v.push(nieuw());else if(w<.7&&h.v.length>1)h.v.splice(Math.floor(kans()*h.v.length),1);else{const q=Math.floor(kans()*h.v.length),x=h.v[q];if(x[1]==='=')h.v[q]=nieuw();else{const g=grens[x[0]],p=g.indexOf(x[2]);x[2]=g[Math.max(0,Math.min(g.length-1,p+(kans()<.5?-1:1)))]}}
  return h}
 const geldig=h=>{const f=h.v.map(x=>x[0]+(x[1]==='='?'':x[1]));return new Set(f).size===f.length}
 // Eén ronde langs de uitbraken, bij hoge kosten. Per periode: aantal, gemiddelde, winstfactor en t over maandtotalen.
 const per=Int8Array.from({length:k.n},(_,i)=>tr(i)?0:va(i)?1:te(i)?2:-1),rijen=[-1,0,1,2,3,4].map(o=>{const L=[];for(let i=0;i<k.n;i++)if(per[i]>=0&&(o<0?k.opzet[i]<4:k.opzet[i]===o))L.push(i);return Int32Array.from(L)})
 function toets(h){const R=k.R[h.j],E=k.extra,L=rijen[h.o+1],C=h.v.map(x=>k[x[0]]),op=h.v.map(x=>x[1]==='='?0:x[1]==='<'?1:2),W=h.v.map(x=>x[2]),nv=C.length
  const S=[0,1,2].map(()=>({n:0,s:0,w:0,plus:0,min:0,M:0,a:0,b:0}));let m=-1,ms=0,vorig=-1;const sluit=()=>{if(m>=0){const q=S[vorig];q.M++;q.a+=ms;q.b+=ms*ms}ms=0}
  for(let y=0;y<L.length;y++){const i=L[y];let ok=true;for(let c=0;c<nv;c++){const x=C[c][i];if(op[c]===0?x!==W[c]:op[c]===1?!(x<=W[c]):!(x>=W[c])){ok=false;break}}if(!ok)continue
   if(k.maand[i]!==m){sluit();m=k.maand[i];vorig=per[i]}const x=R[i]-E[i],q=S[per[i]];ms+=x;q.n++;q.s+=x;if(x>0){q.w++;q.plus+=x}else q.min-=x}
  sluit();const [a,b,c]=S.map(q=>{const g=q.a/q.M,sd=q.M>1?Math.sqrt((q.b-q.M*g*g)/(q.M-1)):NaN;return {n:q.n,m:q.n?q.s/q.n:null,win:q.n?q.w/q.n:null,pf:q.min>0?q.plus/q.min:q.n?Infinity:null,t:sd>0?g/(sd/Math.sqrt(q.M)):null}})
  if(a.n<EIS.training)return null
  const goed=x=>x.n>=EIS.later&&x.m>0&&x.pf>=EIS.winstfactor;return {h,training:a,validatie:b,test:c,goed:[a.m>0&&a.pf>=EIS.winstfactor,goed(b),goed(c)],telt:b.n>=EIS.later&&c.n>=EIS.later,stap:!(a.m>0&&a.pf>=EIS.winstfactor)?0:!goed(b)?1:!goed(c)?2:3}}
 function stap(aantal,meld){let pogingen=0;for(let q=0;q<aantal&&pogingen<aantal*20;pogingen++){const h=bedenk();if(!geldig(h))continue;const s=sleutel(h),g=hash(s);if(gezien.has(g))continue;gezien.add(g);const r=toets(h);if(!r)continue;q++;getest++;for(let n=0;n<3;n++)if(r.stap>n)door[n]++
   if(r.stap&&r.telt){const g=r.goed[1]?0:2;kruis[g]++;if(r.goed[2])kruis[g+1]++}
   if(meld)meld(s,r);if(r.training.t!=null&&(top.length<50||r.training.t>top.at(-1).t)){top.push({h,t:r.training.t});top.sort((x,y)=>y.t-x.t);top.length=Math.min(50,top.length)}}
  return stand_()}
 const stand_=()=>({zaad:z,getest,door:[...door],kruis:[...kruis],top:[...top]})
 // Kans dat de beste t op de training toeval is, streng gecorrigeerd voor het aantal geteste regels.
 const toeval=t=>Math.min(1,getest*staart(t))
 return {k,stap,toets,stand:stand_,gezien,toeval}
}
function staart(t){if(!(t>0))return .5;const x=1/(1+.2316419*t);return Math.exp(-t*t/2)/2.506628274631*x*(.31938153+x*(-.356563782+x*(1.781477937+x*(-1.821255978+x*1.330274429))))}
// Overlap van twee regels: deel van de kleinste groep uitbraken dat ook in de andere zit.
function overlap(k,a,b){const p=past(k,a),q=past(k,b);let x=0,y=0,s=0;for(let i=0;i<k.n;i++){const u=p(i),v=q(i);if(u)x++;if(v)y++;if(u&&v)s++}return s/Math.max(1,Math.min(x,y))}
// Kies wat gevolgd wordt: in alle perioden goed bij hoge kosten, sterkste over alle jaren eerst, niet te veel dezelfde uitbraken.
function kiesVolgers(k,goede,al=[],max=EIS.volgen){const uit=[...al];for(const g of goede.map(r=>({h:r.h,alles:cijfer(k,r.h.j,past(k,r.h),true)})).sort((a,b)=>b.alles.t-a.alles.t)){if(uit.length>=max)break;if(uit.every(u=>sleutel(u.h)!==sleutel(g.h)&&overlap(k,u.h,g.h)<.6))uit.push(g)}return uit.slice(al.length)}
// Oordeel over een gevolgde regel, alleen op uitbraken na de dag waarop hij is vastgelegd en alleen op de drie keurmomenten.
function oordeel(k,v){const mag=past(k,v.h),X=[];for(let i=0;i<k.n;i++)if(k.dag[i]>v.vastgelegd&&mag(i))X.push(k.R[v.h.j][i]-k.extra[i])
 const maat=a=>{const n=a.length,m=n?a.reduce((p,x)=>p+x,0)/n:null,plus=a.reduce((p,x)=>p+Math.max(0,x),0),min=a.reduce((p,x)=>p+Math.max(0,-x),0),sd=n>1?Math.sqrt(a.reduce((p,x)=>p+(x-m)**2,0)/(n-1)):NaN;return {n,m,pf:min>0?plus/min:n?Infinity:null,t:sd>0?m/(sd/Math.sqrt(n)):null}}
 let stand='in proef';for(const [q,n] of EIS.keuring.entries()){if(X.length<n)break;const c=maat(X.slice(0,n));if(c.m>0&&c.pf>=EIS.nieuwFactor&&c.t>=EIS.nieuwT){stand='gevalideerd';break}if(c.m<=0||q===EIS.keuring.length-1){stand='afgewezen';break}}
 return {...maat(X),stand,volgende:stand==='in proef'?EIS.keuring.find(n=>n>X.length):null}}
module.exports={hash,DAGEN,PERIODEN,EIS,GETAL,KEUZE,D1,kolommen,cijfer,vragen,Zoeker,sleutel,tekst,past,kiesVolgers,oordeel,overlap,nl,pct}
