// Forex-geheugen: de grafieken. tekenGrafiek = het geheugen: links de koers door de tijd, rechts hoe vaak de prijs op elke hoogte draaide.
// tekenKaarsen = het kopje Koers: de laatste kaarsen met de niveaus erin. grafiekMuis = aanwijzen en kiezen, voor allebei.
(function(){'use strict';
const stap=(r,n)=>{const p=10**Math.floor(Math.log10(r/n));for(const m of[1,2,5,10])if(r/(p*m)<=n)return p*m;return p*10;};
const dat=d=>new Date(d*864e5),MND=['jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec'],DAGEN=['zo','ma','di','wo','do','vr','za'],n1=v=>v.toFixed(1);
let vorm=null,muis=null,toon=null;
const prijslijn=(B,R,y,t)=>`<line x1="0" x2="${B-R}" y1="${n1(y)}" y2="${n1(y)}" class="nu"/><rect x="${B-R+2}" y="${n1(y-11)}" width="${R-4}" height="22" rx="5" class="nuvak"/><text x="${B-R/2}" y="${n1(y+4)}" text-anchor="middle" class="nutekst">${t}</text>`;
const kruis=(B,R,Y0,Y1)=>`<line class="kruis" id="kx" y1="${Y0}" y2="${Y1}" visibility="hidden"/><line class="kruis" id="ky" x1="0" x2="${B-R}" visibility="hidden"/>`;
function klaar(svg,u,v,soort){svg.setAttribute('class',soort);svg.setAttribute('viewBox',`0 0 ${v.B} ${v.H}`);svg.innerHTML=u.join('');vorm=v;if(muis&&toon)toon();} // de muis blijft aanwijzen als de koers ververst
// d: reeks [[dag, hoog, laag, slot]], prijs, pip, zones, blokken, keus {lo,hi,naam,kort,van} in prijs, stippen [[prijs, dag, oud]], draai [[pip, dag]], tekst(prijs), tel(prijs, raak), kies(prijs, raak), datum(dag); raak = {zone} of {blok} onder de muis
window.tekenGrafiek=function(svg,tip,d){
  const B=svg.clientWidth,H=svg.clientHeight;if(!B||!d.reeks.length)return;
  const smal=B<620,R=smal?56:66,PB=smal?52:120,X1=B-R-PB-12,Y0=30,Y1=H-28,d0=d.reeks[0][0],d1=Math.max(d.reeks[d.reeks.length-1][0],d0+1);
  let top=Math.max(d.prijs,...d.reeks.map(x=>x[1])),bodem=Math.min(d.prijs,...d.reeks.map(x=>x[2])),ruim=.35*(top-bodem);
  const boven=d.zones.filter(z=>z.prijs>d.prijs).sort((a,b)=>a.prijs-b.prijs)[0],onder=d.zones.filter(z=>z.prijs<d.prijs).sort((a,b)=>b.prijs-a.prijs)[0];
  for(const z of[boven,onder,d.keus&&{prijs:(d.keus.lo+d.keus.hi)/2}])if(z&&z.prijs<top+ruim&&z.prijs>bodem-ruim){top=Math.max(top,z.prijs);bodem=Math.min(bodem,z.prijs);}
  const rand=.05*(top-bodem);top+=rand;bodem-=rand;
  const x=t=>4+(t-d0)/(d1-d0)*(X1-8),y=p=>Y0+(top-p)/(top-bodem)*(Y1-Y0),u=[];
  // rooster
  const s=stap(top-bodem,smal?5:7),prijsY=y(d.prijs);
  for(let p=Math.ceil(bodem/s)*s;p<top;p+=s){const q=y(p);u.push(`<line x1="0" x2="${B-R}" y1="${n1(q)}" y2="${n1(q)}" class="rooster"/>`);if(Math.abs(q-prijsY)>18)u.push(`<text x="${B-R+8}" y="${n1(q+4)}">${d.tekst(p,s)}</text>`);}
  const jaren=(d1-d0)/365.25,js=jaren>1.2?Math.max(1,Math.ceil(jaren/(smal?4:8))):0,js2=[1,2,5,10,20].find(q=>q>=js);let vx=-99;
  if(js)for(let j=dat(d0).getUTCFullYear()+1;j<=dat(d1).getUTCFullYear();j++){if(j%js2)continue;const q=x(Date.UTC(j,0,1)/864e5);if(q>X1-24||q<18||q-vx<34)continue;vx=q;u.push(`<line x1="${n1(q)}" x2="${n1(q)}" y1="${Y0}" y2="${Y1}" class="rooster"/><text x="${n1(q)}" y="${H-8}" text-anchor="middle">${j}</text>`);}
  else for(let j=dat(d0).getUTCFullYear()*12+dat(d0).getUTCMonth()+1,k=0;;j++,k++){const t=Date.UTC(Math.floor(j/12),j%12,1)/864e5;if(t>d1)break;const q=x(t);if(q-vx<(smal?52:62)||q>X1-14||q<(j%12?14:30))continue;vx=q;u.push(`<line x1="${n1(q)}" x2="${n1(q)}" y1="${Y0}" y2="${Y1}" class="rooster"/><text x="${n1(q)}" y="${H-8}" text-anchor="middle">${MND[j%12]}${j%12?'':' '+Math.floor(j/12)}</text>`);}
  // orderblocks en sterke niveaus
  const ziet=(l,h)=>h>bodem&&l<top,vak=(l,h)=>{const a=Math.max(Y0,y(h)),e=Math.min(Y1,y(l));return`y="${n1(a)}" height="${n1(Math.max(3,e-a))}"`;};
  for(const b of d.blokken)if(ziet(b.l,b.h)){const a=Math.max(0,x(Math.max(b.d,d0)));u.push(`<rect x="${n1(a)}" ${vak(b.l,b.h)} width="${n1(Math.max(6,X1-a))}" class="blok${b.gekozen?' gekozen':''}"/>`);}
  for(const z of d.zones)if(ziet(z.lo,z.hi))u.push(`<rect x="0" ${vak(z.lo,z.hi)} width="${B-R}" class="zone${z.gekozen?' gekozen':''}"/>`);
  if(d.keus&&!d.keus.zone&&ziet(d.keus.lo,d.keus.hi))u.push(`<rect x="0" ${vak(d.keus.lo,d.keus.hi)} width="${B-R}" class="los"/>`);
  // koers: vlak tussen hoog en laag met het slot als lijn
  const pt=(t,p)=>n1(x(t))+' '+n1(y(p));
  u.push(`<path class="bereik" d="M${d.reeks.map(r=>pt(r[0],r[1])).join('L')}L${[...d.reeks].reverse().map(r=>pt(r[0],r[2])).join('L')}Z"/><path class="slot" d="M${d.reeks.map(r=>pt(r[0],r[3])).join('L')}"/>`);
  // hoe vaak draaide de prijs op deze hoogte?
  const perPip=(Y1-Y0)/(top-bodem)*d.pip,bak=Math.max(5,Math.ceil(3.6/perPip/5)*5),tel=new Map;
  for(const[p]of d.draai){const q=Math.floor(p/bak);if((q+1)*bak*d.pip>bodem&&q*bak*d.pip<top)tel.set(q,(tel.get(q)||0)+1);}
  const mx=Math.max(1,...tel.values()),px=X1+12;
  for(const[q,n]of tel){const l=q*bak*d.pip,h=l+bak*d.pip,a=Math.max(Y0,y(h)),e=Math.min(Y1,y(l)),st=d.zones.some(z=>z.hi>=l&&z.lo<=h);if(e-a>1)u.push(`<rect x="${n1(px)}" y="${n1(a+.5)}" width="${n1(Math.max(2,n/mx*PB))}" height="${n1(Math.max(1.4,e-a-1))}" class="${st?'veel':'aantal'}"/>`);}
  u.push(`<text x="${n1(px)}" y="16">${smal?'Gedraaid':'Hoe vaak gedraaid'}</text>`);
  // stippen: hier draaide de prijs op het gekozen niveau
  for(const[p,t,oud]of d.stippen)if(t>=d0&&t<=d1&&p>bodem&&p<top)u.push(`<circle cx="${n1(x(t))}" cy="${n1(y(p))}" r="4.5" class="${oud?'stip oud':'stip'}"/>`);
  // het gekozen niveau krijgt altijd een naam, daarna de sterkste waar plaats is naast de koerslijn
  const bezet=[prijsY],lang=smal?48:176,naam=(a,q,t)=>u.push(`<text x="${n1(a)}" y="${n1(q)}" class="naam">${t}</text>`);
  // rustigste plek voor een tekst met onderkant q: [x, afstand tot de koerslijn]
  const plek=(q,van=8)=>{let b=van,m=-1;for(let a=van;a<=X1-lang-6;a+=Math.max(20,(X1-lang)/9)){let r=1e9;for(const v of d.reeks){const h=x(v[0]);if(h>=a-4&&h<=a+lang)r=Math.min(r,q-14>y(v[2])?q-14-y(v[2]):q<y(v[1])?y(v[1])-q:0);}if(r>m+4||m<0){m=r;b=a;}}return[b,m];};
  if(d.keus&&ziet(d.keus.lo,d.keus.hi)){
    const q=y((d.keus.lo+d.keus.hi)/2),bij=Math.abs(q-prijsY)<34,van=d.keus.van?Math.max(8,Math.min(X1-(smal?64:130),x(d.keus.van)+4)):8,ho=y(d.keus.hi)-5,la=y(d.keus.lo)+15,k=[];
    if(!(bij&&q>prijsY)&&ho>Y0+8)k.push([ho,...plek(ho+2,van)]);if(!(bij&&q<=prijsY)&&la<Y1-2)k.push([la,...plek(la+2,van)]);
    if(!k.length)k.push([Math.max(Y0+12,Math.min(Y1-4,q+4)),van,0]);k.sort((a,b)=>b[2]-a[2]);naam(k[0][1],k[0][0],smal?d.keus.kort:d.keus.naam);bezet.push(q,k[0][0]===la?la+5:q);
  }
  for(const z of d.zones.filter(z=>!z.gekozen).sort((a,b)=>b.z-a.z)){const q=y(z.prijs);if(!ziet(z.lo,z.hi)||q<Y0+12||bezet.some(b=>Math.abs(b-q)<17))continue;const[a,vrij]=plek(y(z.hi)-3);if(vrij<=0)continue;bezet.push(q);naam(a,y(z.hi)-5,d.tekst(z.prijs)+(smal?'':' · '+z.n+' keer gedraaid'));}
  u.push(prijslijn(B,R,prijsY,d.tekst(d.prijs)),kruis(B,R,Y0,Y1));
  const wijs=mx=>{ // de dag onder de muis
    const dag=d0+(mx-4)/(X1-8)*(d1-d0);let i=0,k=d.reeks.length-1;while(k-i>1){const m=(i+k)>>1;if(d.reeks[m][0]<dag)i=m;else k=m;}
    const b=Math.abs(d.reeks[i][0]-dag)<Math.abs(d.reeks[k][0]-dag)?d.reeks[i]:d.reeks[k];return[x(b[0]),`${d.datum(b[0])}: slot ${d.tekst(b[3])}`];
  };
  klaar(svg,u,{svg,tip,d,X1,Y0,Y1,top,bodem,B,H,R,y,x,wijs},'geheugen');
};
// d: balken [[t, open, hoog, laag, slot]] in servertijd, duur en na (servertijd min UTC) in seconden, prijs, pip, atr, zones, blokken,
// tekst(prijs, stap), fijn(prijs), pips(verschil), tel, kies en het gekozen niveau zoals bij tekenGrafiek
window.tekenKaarsen=function(svg,tip,d){
  const B=svg.clientWidth,H=svg.clientHeight;if(!B||!d.balken.length)return;
  const smal=B<620,R=smal?62:74,X1=B-R-4,Y0=smal?26:28,Y1=H-28,b=d.balken.slice(-Math.max(20,Math.floor((X1-8)/(smal?5.4:8)))),n=b.length,s=(X1-8)/n,x=i=>4+(i+.5)*s;
  let top=Math.max(d.prijs,...b.map(q=>q[2])),bodem=Math.min(d.prijs,...b.map(q=>q[3])),m=(top+bodem)/2;const min=.35*d.atr;if(top-bodem<min){top=m+min/2;bodem=m-min/2;}
  const ruim=.5*(top-bodem),dingen=[...d.zones.map(z=>({l:z.lo,h:z.hi,p:z.prijs,z})),...d.blokken.map(z=>({l:z.l,h:z.h,p:z.kant>0?z.h:z.l,b:z}))];
  const boven=dingen.filter(q=>q.l>d.prijs).sort((a,q)=>a.l-q.l)[0],onder=dingen.filter(q=>q.h<d.prijs).sort((a,q)=>q.h-a.h)[0];
  if(boven&&boven.p<top+ruim)top=Math.max(top,boven.p);if(onder&&onder.p>bodem-ruim)bodem=Math.min(bodem,onder.p);
  const rand=.07*(top-bodem);top+=rand;bodem-=rand;
  const y=p=>Y0+(top-p)/(top-bodem)*(Y1-Y0),u=[],prijsY=y(d.prijs),st=stap(top-bodem,smal?5:7);
  for(let p=Math.ceil(bodem/st)*st;p<top;p+=st){const q=y(p);u.push(`<line x1="0" x2="${B-R}" y1="${n1(q)}" y2="${n1(q)}" class="rooster"/>`);if(Math.abs(q-prijsY)>18)u.push(`<text x="${B-R+8}" y="${n1(q+4)}">${d.tekst(p,st)}</text>`);}
  // tijd: eerst de overgang naar een nieuwe dag of maand, dan hele uren waar plaats is
  const lang=d.duur>=14400,tijd=q=>new Date((lang?q[0]:q[0]-d.na)*1e3),vak=q=>{const t=tijd(q);return lang?(d.duur>14400?t.getUTCMonth():t.getUTCDate()):t.getDate();};
  const naam=q=>{const t=tijd(q);return lang?(d.duur>14400?MND[t.getUTCMonth()]+(t.getUTCMonth()?'':' '+t.getUTCFullYear()):t.getUTCDate()+' '+MND[t.getUTCMonth()]):DAGEN[t.getDay()]+' '+t.getDate()+' '+MND[t.getMonth()];};
  const uurnaam=t=>String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0'),bezetX=[],zetX=(i,t,ruimte)=>{const q=x(i);if(q<ruimte/2+2||q>X1-ruimte/2||bezetX.some(z=>Math.abs(z-q)<ruimte))return;bezetX.push(q);u.push(`<line x1="${n1(q)}" x2="${n1(q)}" y1="${Y0}" y2="${Y1}" class="rooster"/><text x="${n1(q)}" y="${H-8}" text-anchor="middle">${t}</text>`);};
  for(let i=1;i<n;i++)if(vak(b[i])!==vak(b[i-1])&&(lang||tijd(b[i]).getDay()))zetX(i,naam(b[i]),lang?52:76); // zondagavond opent de markt: de naam komt bij maandag
  if(!lang){const uren=[1,2,3,4,6,12].find(q=>q*3600/d.duur*s>=(smal?54:64))||12;for(let i=0;i<n;i++){const t=tijd(b[i]);if(!t.getMinutes()&&t.getHours()%uren===0)zetX(i,uurnaam(t),smal?54:64);}}
  // orderblocks en sterke niveaus achter de kaarsen
  const ziet=(l,h)=>h>bodem&&l<top,vlak=(l,h)=>{const a=Math.max(Y0,y(h)),e=Math.min(Y1,y(l));return`y="${n1(a)}" height="${n1(Math.max(3,e-a))}"`;};
  const begin=q=>{const i=b.findIndex(z=>Math.floor(z[0]/86400)>=q.d);return i<0?X1-6:Math.max(0,x(i)-s/2);}; // het blok begint waar het ontstond
  for(const q of d.blokken)if(ziet(q.l,q.h)){const a=begin(q);u.push(`<rect x="${n1(a)}" ${vlak(q.l,q.h)} width="${n1(B-R-a)}" class="blok${q.gekozen?' gekozen':''}"/>`);}
  for(const z of d.zones)if(ziet(z.lo,z.hi))u.push(`<rect x="0" ${vlak(z.lo,z.hi)} width="${B-R}" class="zone${z.gekozen?' gekozen':''}"/>`);
  if(d.keus&&!d.keus.zone&&ziet(d.keus.lo,d.keus.hi))u.push(`<rect x="0" ${vlak(d.keus.lo,d.keus.hi)} width="${B-R}" class="los"/>`);
  // kaarsen: licht = omhoog, donker = omlaag. Groen en blauw blijven zo alleen van het geheugen
  const w=Math.max(1,Math.round(s*.66)),pad={omhoog:'',omlaag:''};
  b.forEach((q,i)=>{const c=q[4]>=q[1]?'omhoog':'omlaag',a=x(i),t=y(Math.max(q[1],q[4])),e=y(Math.min(q[1],q[4]));pad[c]+=`M${n1(a-.6)} ${n1(y(q[2]))}h1.2V${n1(y(q[3]))}h-1.2zM${n1(a-w/2)} ${n1(t)}h${w}v${n1(Math.max(1.2,e-t))}h${-w}z`;});
  u.push(`<path class="omlaag" d="${pad.omlaag}"/><path class="omhoog" d="${pad.omhoog}"/>`);
  // namen: in de band, anders erboven of eronder. Het gekozen niveau en het dichtstbijzijnde gaan voor
  const bezet=[],schrijf=(q,t,a=8)=>u.push(`<text x="${n1(Math.min(a,B-R-6))}" y="${n1(q)}"${a>B-R-100?' text-anchor="end"':''} class="naam">${t}</text>`),vrij=q=>q>Y0+11&&q<Y1-3&&!bezet.some(z=>Math.abs(z-q)<17)&&Math.abs(q-4-prijsY)>10;
  const zetNaam=(l,h,t,links)=>{const a=y(h),e=y(l),k=[e-a>=15?(a+e)/2+4:null,a-5,e+14].find(q=>q!==null&&vrij(q));if(k){bezet.push(k);schrijf(k,t,links);}};
  const buiten=(q,a,t)=>{bezet.push(a);schrijf(a,`${t} ${q.z?d.tekst(q.p)+(smal?'':', '+q.z.n+' keer gedraaid'):q.b.tf+'-orderblock '+d.tekst(q.p)} · nog ${d.pips(q.p-d.prijs)} pips`);};
  const bij_=q=>q&&Math.abs(q.p-d.prijs)<8*d.atr;if(bij_(boven)&&boven.l>=top)buiten(boven,Y0+12,'↑');if(bij_(onder)&&onder.h<=bodem)buiten(onder,Y1-7,'↓'); // het eerste niveau buiten beeld
  if(d.keus&&!d.keus.zone&&ziet(d.keus.lo,d.keus.hi))zetNaam(d.keus.lo,d.keus.hi,smal?d.keus.kort:d.keus.naam);
  for(const q of dingen.filter(q=>ziet(q.l,q.h)).sort((a,z)=>!!(z.z||z.b).gekozen-!!(a.z||a.b).gekozen||Math.abs(a.p-d.prijs)-Math.abs(z.p-d.prijs)))zetNaam(q.l,q.h,q.z?`${d.tekst(q.p)} · ${q.z.n} keer${smal?'':' gedraaid'}`:q.b.tf+'-orderblock',q.b?begin(q.b)+8:8);
  u.push(prijslijn(B,R,prijsY,d.fijn(d.prijs)),kruis(B,R,Y0,Y1));
  const wijs=mx=>{const i=Math.max(0,Math.min(n-1,Math.floor((mx-4)/s))),q=b[i],t=new Date((q[0]-d.na)*1e3);
    return[x(i),`${d.duur<86400?`${DAGEN[t.getDay()]} ${t.getDate()} ${MND[t.getMonth()]} ${uurnaam(t)}`:d.datum(q[0]/86400)}: open ${d.fijn(q[1])}, hoog ${d.fijn(q[2])}, laag ${d.fijn(q[3])}, slot ${d.fijn(q[4])}`];};
  klaar(svg,u,{svg,tip,d,X1:B-R,Y0,Y1,top,bodem,B,H,R,y,x:()=>0,wijs},'kaarsen');
};
function bij(e){
  const v=vorm;if(!v)return null;const r=v.svg.getBoundingClientRect(),mx=e.x-r.left,my=e.y-r.top;
  if(my<v.Y0||my>v.Y1||mx>v.B-v.R||mx<0)return null;
  // dicht bij een sterk niveau of in een orderblock: pak precies dat
  const ver=z=>Math.abs(v.y(z.prijs)-my),zone=v.d.zones.filter(z=>ver(z)<=(e.pointerType==='touch'?12:5)||my>=v.y(z.hi)&&my<=v.y(z.lo)).sort((a,b)=>ver(a)-ver(b))[0],blok=v.d.blokken.find(b=>my>=v.y(b.h)-2&&my<=v.y(b.l)+2&&mx<=v.X1&&mx>=v.x(b.d));
  return{v,mx,my,prijs:v.top-(my-v.Y0)/(v.Y1-v.Y0)*(v.top-v.bodem),raak:zone?{zone}:blok?{blok}:null};
}
window.grafiekMuis=function(svg,tip){
  const weg=()=>{muis=null;tip.hidden=true;for(const i of['kx','ky'])svg.querySelector('#'+i)?.setAttribute('visibility','hidden');};
  toon=()=>{
    const q=bij(muis);if(!q)return weg();const{v,mx,my,prijs,raak}=q,kx=svg.querySelector('#kx'),ky=svg.querySelector('#ky'),regels=[];
    ky.setAttribute('y1',my);ky.setAttribute('y2',my);ky.setAttribute('visibility','visible');
    const t=v.d.tel(prijs,raak);regels.push(['b',t.kop],['span',t.sub]);
    if(mx<=v.X1){const[x,t]=v.wijs(mx);kx.setAttribute('x1',x);kx.setAttribute('x2',x);kx.setAttribute('visibility','visible');regels.push(['span',t]);}else kx.setAttribute('visibility','hidden');
    tip.replaceChildren(...regels.map(([el,s])=>{const n=document.createElement(el);n.textContent=s;return n;}));tip.hidden=false;
    tip.style.left=Math.min(v.B-tip.offsetWidth-6,Math.max(6,mx+14))+'px';tip.style.top=Math.max(4,my-tip.offsetHeight-12)+'px';
  };
  svg.addEventListener('pointermove',e=>{muis={x:e.clientX,y:e.clientY,pointerType:e.pointerType};toon();});
  svg.addEventListener('pointerleave',weg);
  svg.addEventListener('click',e=>{const q=bij({x:e.clientX,y:e.clientY,pointerType:e.pointerType});if(q){q.v.d.kies(q.prijs,q.raak);if(e.pointerType==='touch')weg();}});
};
})();
