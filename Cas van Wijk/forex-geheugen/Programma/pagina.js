// Forex-geheugen: de pagina. Werkt met de lokale server (live uit MT5), als los bestand en als pagina op de telefoon.
'use strict';
{
const K=window.Kern,PAREN='EURUSD USDJPY EURJPY GBPUSD GBPJPY AUDUSD NZDUSD USDCAD USDCHF EURGBP'.split(' '),$=i=>document.getElementById(i);
const PER={'3m':'3 maanden','1j':'1 jaar','5j':'5 jaar','05':'Vanaf 2005',alles:'Vanaf 1971'},KOPPEL='Alpha Vantage MCP Server';
const bew={lees(k,s){try{return JSON.parse(localStorage.getItem('fxgeheugen-'+k))??s;}catch{return s;}},zet(k,v){try{localStorage.setItem('fxgeheugen-'+k,JSON.stringify(v));}catch{}}};
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const naam=p=>p.slice(0,3)+'/'+p.slice(3),cijfers=p=>p.endsWith('JPY')?2:4,getal=(x,d=0)=>x.toLocaleString('nl-NL',{minimumFractionDigits:d,maximumFractionDigits:d});
const datum=(d,jaar=true)=>new Date(d*864e5).toLocaleDateString('nl-NL',{day:'numeric',month:'short',...(jaar?{year:'numeric'}:{}),timeZone:'UTC'}),klok=t=>new Date(t).toLocaleTimeString('nl-NL',{hour:'2-digit',minute:'2-digit'});
const st={paar:PAREN.includes(bew.lees('paar'))?bew.lees('paar'):'EURUSD',periode:PER[bew.lees('periode')]?bew.lees('periode'):'05',kop:bew.lees('kop')||(location.protocol==='http:'?'koers':'geheugen'),g:{},vast:{},koers:{},dag:{},zones:{},keus:{},log:[],live:false,wacht:location.protocol==='http:',mcp:null,gezien:new Set(bew.lees('gezien',[]))};
// alleen verversen als er iets verandert, en de toetsenbordfocus houden
const zet=(el,html)=>{
  if(el._h===html)return;const a=document.activeElement,s=el.contains(a)?['p','per','tf','kop','kies'].filter(k=>a.dataset[k]).map(k=>`[data-${k}="${a.dataset[k]}"]`)[0]:'';
  el.innerHTML=el._h=html;if(s)el.querySelector(s)?.focus({preventScroll:true});
};
// in het kantoor van Team van Wijk (kopje Koers) staan logo en naam al bovenin
const inKantoor=location.search==='?kantoor';if(inKantoor)document.documentElement.classList.add('inkantoor');
// op de telefoon staat de sleutel in de link van de QR-code. Hij blijft in het adres staan, zodat hij ook op je startscherm werkt
const sleutel=location.protocol==='http:'?(location.hash.match(/^#sleutel=([\w-]{32})$/)||[])[1]||bew.lees('sleutel',''):'';if(sleutel)bew.zet('sleutel',sleutel);
async function haal(route){const r=await fetch(route,{cache:'no-store',headers:sleutel?{Authorization:'Bearer '+sleutel}:{},signal:AbortSignal.timeout?.(6000)});if(!r.ok)throw Object.assign(Error(route),{code:r.status});return r.json();}
const g=p=>st.g[p],tekst=(p,x,s)=>getal(x,s&&s<g(p).pip*.999?cijfers(p)+1:cijfers(p));

// koers: uit MT5, opgehaald, zelf ingevuld of anders het laatste slot in het geheugen
function koers(p){
  const a=st.koers[p],m=g(p),slot={prijs:m.s.dc,wat:'Laatste slot in het geheugen, '+datum(m.s.dag),live:false};
  return a||slot;
}
function zones(p){ // alle sterke niveaus over de volle koersgeschiedenis sinds 2005
  const m=g(p),z=st.zones[p];if(z&&z.tot===m.s.tot&&z.n===m.draai.length)return z.lijst;
  let laag=Infinity,hoog=0;for(const x of m.draai){if(x[0]<laag)laag=x[0];if(x[0]>hoog)hoog=x[0];}
  const lijst=m.zones(laag*m.pip,hoog*m.pip).map(z=>({...z,prijs:z.k*K.G*m.pip,lo:z.lo*m.pip,hi:z.hi*m.pip}));
  st.zones[p]={tot:m.s.tot,n:m.draai.length,lijst};return lijst;
}
const blokken=p=>g(p).blokken().filter(b=>!b.n&&b.s>=1&&!(b.kant>0?koers(p).prijs<b.l:koers(p).prijs>b.h));
const pips=(p,x)=>Math.round(Math.abs(x)/g(p).pip);
const bijNiveau=(p,k)=>zones(p).map(z=>({z,op:k>=z.lo&&k<=z.hi,ver:z.prijs-k})),bijBlok=(p,k)=>blokken(p).map(b=>({b,op:k>=b.l&&k<=b.h,ver:k>b.h?b.h-k:k<b.l?b.l-k:0}));
function dichtst(p){ // dichtstbijzijnde sterke niveau of verse orderblock; waar de prijs nu op staat gaat voor
  const k=koers(p).prijs;return[...bijNiveau(p,k),...bijBlok(p,k)].sort((a,b)=>b.op-a.op||(a.op?!a.z-!b.z:Math.abs(a.ver)-Math.abs(b.ver)))[0]||null;
}

function tekenParen(){
  zet($('paren'),PAREN.map(p=>{
    if(!g(p))return`<button type="button" disabled><b>${naam(p)}</b><span>…</span><small>laden</small></button>`;
    const d=dichtst(p);
    return`<button type="button" data-p="${p}" aria-pressed="${p===st.paar}"${d&&d.op?' class="op"':''}><b>${naam(p)}</b><span>${tekst(p,koers(p).prijs)}</span><small>${!d?'geen niveau':d.op?(d.z?'op niveau '+tekst(p,d.z.prijs):'in vers '+d.b.tf+'-orderblock'):getal(pips(p,d.ver))+' pips tot '+(d.z?tekst(p,d.z.prijs):d.b.tf+'-orderblock')}</small></button>`;}).join(''));
}
function reeks(p){
  const m=g(p),d=m.dagen.map(x=>[x[0],x[2],x[3],x[4]]),q=m.s,nu=st.dag[p]; // plus de laatste dag uit het geheugen en de dag van nu
  for(const x of[[q.dag,q.dh,q.dl,q.dc],nu&&[nu[0],nu[2],nu[3],nu[4]]])if(x&&x[1]>=x[2]&&x[0]>=d[d.length-1][0]){if(x[0]===d[d.length-1][0])d.pop();d.push(x);}
  if(st.periode==='3m')return d.slice(-65);if(st.periode==='1j')return d.slice(-260);
  const w=m.weken.map(x=>[...x]),e=w[w.length-1][0],wk=t=>Math.floor((t+3)/7);
  for(const x of d)if(x[0]>e){const z=w[w.length-1];if(wk(z[0])===wk(x[0])){z[0]=x[0];z[1]=Math.max(z[1],x[1]);z[2]=Math.min(z[2],x[2]);z[3]=x[3];}else w.push([...x]);}
  const van=st.periode==='5j'?w[w.length-1][0]-1827:st.periode==='05'?12784:-1e9;return w.filter(x=>x[0]>=van);
}
const rand=(p,b)=>b.kant>0?Math.floor(b.h/g(p).pip/K.G):Math.ceil(b.l/g(p).pip/K.G); // eerste niveau van het blok waar de prijs aankomt
function keuze(p){ // gekozen niveau of orderblock, anders het dichtstbijzijnde sterke niveau
  const c=st.keus[p],z=zones(p);
  if(c&&c.blok){const b=blokken(p).find(b=>b.l===c.blok.l&&b.h===c.blok.h);if(b)return{blok:b,k:rand(p,b)};}
  if(c&&c.k!==undefined){const s=z.find(q=>c.k>=q.k1-1&&c.k<=q.k2+1);return s?{zone:s,k:s.k}:{k:c.k};}
  const d=dichtst(p);return!d?{k:Math.round(koers(p).prijs/g(p).pip/K.G)}:d.z?{zone:d.z,k:d.z.k}:{blok:d.b,k:rand(p,d.b)};
}
// wat beide grafieken nodig hebben: de niveaus, het gekozen niveau en wat er gebeurt als je wijst of tikt
function basis(p){
  const m=g(p),c=keuze(p),q=m.sterkte(c.k),pr=c.k*K.G*m.pip;
  return{prijs:koers(p).prijs,pip:m.pip,zones:zones(p).map(z=>({...z,gekozen:z===c.zone})),blokken:blokken(p).map(b=>({...b,gekozen:b.l===c.blok?.l&&b.h===c.blok?.h})),
    keus:c.blok?{lo:c.blok.l,hi:c.blok.h,zone:true,van:c.blok.d,naam:`Vers ${c.blok.tf}-orderblock`,kort:c.blok.tf+'-blok'}:{lo:q.lo*m.pip,hi:q.hi*m.pip,zone:!!c.zone,naam:`${tekst(p,pr)} · ${q.n} keer gedraaid`,kort:tekst(p,pr)},
    tekst:(x,s)=>tekst(p,x,s),datum,kies:(x,r)=>{st.keus[p]=r&&r.zone?{k:r.zone.k}:r&&r.blok?{blok:r.blok}:{k:Math.round(x/m.pip/K.G)};teken();},
    tel:(x,r)=>{if(r&&r.blok)return{kop:`Vers ${r.blok.tf}-orderblock`,sub:`${tekst(p,r.blok.l)} – ${tekst(p,r.blok.h)}`};const n=r&&r.zone?r.zone.k:Math.round(x/m.pip/K.G),s=m.sterkte(n);return{kop:`${tekst(p,n*K.G*m.pip)}: ${s.n} keer gedraaid`,sub:`${r?'Sterk niveau, g':'G'}ewoon is ${getal(s.o,s.o<3?1:0)}`};}};
}
function tekenKaart(){
  const p=st.paar,m=g(p),k=koers(p),d=dichtst(p),c=keuze(p),q=m.sterkte(c.k);
  const kant=d&&d.ver>0?'onder':'boven',n=d&&(d.z||bijNiveau(p,k.prijs).sort((a,b)=>Math.abs(a.ver)-Math.abs(b.ver))[0]?.z);
  $('kop').textContent=naam(p)+(!d?' heeft geen sterk niveau':d.z?(d.op?` staat op sterk niveau ${tekst(p,d.z.prijs)}`:` staat ${getal(pips(p,d.ver))} pips ${kant} sterk niveau ${tekst(p,d.z.prijs)}`):d.op?` staat in een vers ${d.b.tf}-orderblock`:` staat ${getal(pips(p,d.ver))} pips ${kant} een vers ${d.b.tf}-orderblock`);
  $('sub').textContent=(d&&d.b?`Het blok loopt van ${tekst(p,d.b.l)} tot ${tekst(p,d.b.h)} en is van ${datum(d.b.d)}. `:'')+(n?`${d.b?`Het dichtstbijzijnde sterke niveau is ${tekst(p,n.prijs)}: daar`:'Daar'} draaide de prijs ${n.n} keer sinds 2005. Voor een prijs in die buurt is ${Math.round(n.o)} keer gewoon. `:'')+`${k.wat}: ${tekst(p,k.prijs)}.`;
  zet($('periode'),Object.entries(PER).filter(([x])=>x!=='alles'||m.oud.length).map(([x,t])=>`<button type="button" data-per="${x}" aria-label="${t}" aria-pressed="${x===st.periode}">${t.replace('Vanaf ','<span>Vanaf </span>')}</button>`).join(''));
  const w=m.venster(),in_=(x,f)=>Math.abs(x-c.k*K.G)<=f*w;
  window.tekenGrafiek($('grafiek'),$('tip'),{...basis(p),reeks:reeks(p),draai:m.draai,
    stippen:c.blok?[]:[...m.oud.filter(x=>in_(x[0],3)).map(x=>[x[0]*m.pip,x[1],true]),...m.draai.filter(x=>x[0]>=q.lo&&x[0]<=q.hi).map(x=>[x[0]*m.pip,x[1],false])]});
  $('grafiek').setAttribute('aria-label',`Koers van ${naam(p)} met ${zones(p).length} sterke niveaus. De tabel ernaast noemt de dichtstbijzijnde.`);
}
function tekenLadder(){
  const p=st.paar,m=g(p),k=koers(p).prijs,c=keuze(p),z=zones(p),rijen=[],mx=Math.max(1,...z.map(x=>x.n));
  for(const x of[...z.filter(x=>x.prijs>k).sort((a,b)=>a.prijs-b.prijs).slice(0,4),...z.filter(x=>x.prijs<=k).sort((a,b)=>b.prijs-a.prijs).slice(0,4)])rijen.push({p:x.prijs,v:x.prijs-k,op:k>=x.lo&&k<=x.hi,n:x.n,kies:'z'+x.k,aan:c.zone&&c.zone.k===x.k});
  for(const{b,ver:v}of[-1,0,1].flatMap(r=>bijBlok(p,k).filter(x=>Math.sign(x.ver)===r&&Math.abs(x.ver)<8*m.s.at).sort((x,y)=>Math.abs(x.ver)-Math.abs(y.ver)).slice(0,r?2:9))){rijen.push({p:v>0?b.l:v<0?b.h:(b.l+b.h)/2,v,op:!v,b,kies:'b'+b.l+'_'+b.h,aan:c.blok&&c.blok.l===b.l&&c.blok.h===b.h});}
  $('gedraaid').innerHTML=`<b>Gedraaid</b> betekent: de koers maakte hier een top of bodem en liep daarna minstens een gemiddelde dag terug. Voor ${naam(p)} is dat nu ${getal(m.s.at/m.pip)} pips.`;
  rijen.push({p:k,nu:true});rijen.sort((a,b)=>b.p-a.p||(a.nu?1:-1));
  zet($('ladder').tBodies[0],rijen.map(r=>r.nu?`<tr class="koers"><td colspan="2">Koers nu</td><td>${tekst(p,k)}</td></tr>`:
    `<tr${r.aan?' class="gekozen"':''}><td><button type="button" data-kies="${r.kies}">${r.b?`${tekst(p,r.b.l)} – ${tekst(p,r.b.h)}<small>${r.b.tf}-orderblock</small>`:tekst(p,r.p)}</button></td><td>${r.b?'<small>nog niet geraakt</small>':`<div class="meter"><i style="width:${(r.n/mx*78).toFixed(0)}px"></i>${r.n}</div>`}</td><td>${r.op?'hier':getal(pips(p,r.v))+' pips'}</td></tr>`).join(''));
}
const UIT={D:'↩ draaide',B:'→ brak door',O:'? onduidelijk',X:'· geen van beide'};
function tekenNiveau(){
  const p=st.paar,m=g(p),c=keuze(p),q=m.sterkte(c.k),pr=c.k*K.G*m.pip,w=m.venster(),bz=m.bez.filter(b=>b[0]===c.k).sort((a,b)=>b[1]-a[1]),n=t=>bz.filter(b=>b[3]===t).length,D=n('D'),B=n('B'),O=bz.length-D-B;
  const oud=m.oud.filter(x=>Math.abs(x[0]-c.k*K.G)<=3*w).length,kop=c.blok?`${tekst(p,c.blok.l)} – ${tekst(p,c.blok.h)}`:tekst(p,pr),hier=blokken(p).filter(b=>pr>=b.l&&pr<=b.h);
  const soort=c.blok?`Vers ${c.blok.tf}-orderblock van ${datum(c.blok.d)}. De uitbraak was ${getal(c.blok.s,1)} dagbeweging groot. De cijfers hieronder gaan over de rand op ${tekst(p,pr)}.`:c.zone?'Sterk niveau':q.n>q.o+.5?'Gewoon niveau, iets vaker gedraaid dan de buurt':'Gewoon niveau';
  zet($('niveau'),`<h2>${naam(p)} op ${kop}</h2><p class="zacht">${soort}${!c.blok&&hier.length?`, in een vers ${hier[0].tf}-orderblock`:''}</p>
  <dl><div><dt>keer gedraaid sinds 2005, binnen ${getal(w,w<4?1:0)} pips</dt><dd>${q.n}</dd></div><div><dt>keer is gewoon in deze buurt</dt><dd>${getal(q.o,q.o<3?1:0)}</dd></div>${m.oud.length?`<div><dt>keer gedraaid van 1971 tot 2005, ruwer gemeten</dt><dd>${oud}</dd></div>`:''}</dl>
  ${bz.length?`<p><b>${bz.length} keer aangekomen sinds 2005</b></p><div class="deel" role="img" aria-label="${D} keer gedraaid, ${B} keer doorgebroken, ${O} keer onduidelijk">${[['d',D],['b',B],['o',O]].filter(x=>x[1]).map(([k,x])=>`<span class="${k}" style="flex:${x} 1 0">${x/bz.length>.08?x:''}</span>`).join('')}</div>
  <div class="uitleg"><span style="--k:var(--niveau)">Draaide: ging eerst ${getal(.5*m.s.at/m.pip)} pips terug</span><span style="--k:#566a7c">Brak door: ging eerst ${getal(.5*m.s.at/m.pip)} pips verder</span>${O?`<span style="--k:#34424f">Onduidelijk (${O})</span>`:''}</div>
  <table><thead><tr><th scope="col">Laatste aankomsten</th><th scope="col">Kwam van</th><th scope="col">Wat gebeurde er</th></tr></thead><tbody>${bz.slice(0,8).map(b=>`<tr><td>${datum(b[1])}</td><td>${b[2]>0?'boven':'onder'}</td><td>${UIT[b[3]]}</td></tr>`).join('')}</tbody></table>`:'<p>Hier kwam de prijs sinds 2005 nog niet van minstens één dagbeweging ver aan.</p>'}`);
}
function tekenKans(){
  const N='2023-2026',V='2005-2022',k=window.KANSEN,R=[['gewoon','Gewoon niveau',''],['sterk','Sterk niveau','sterk'],['rond','Rond getal','rond'],['blok','Vers orderblock','blok_']];
  $('kans').innerHTML=`<h2>Een sterk niveau is geen instapsignaal</h2><p>Van de 100 keer dat de prijs sinds 2023 bij een sterk niveau aankwam, draaide hij er ${Math.round(k.sterk[N][0])} keer. Een muntje opgooien geeft 50.</p>
  <div class="kansen">${R.map(([x,t,c])=>`<div class="${c}"><span>${t}</span><div class="baan"><i style="width:${k[x][N][0]}%"></i><s></s><u style="left:${k[x][V][0]}%"></u></div><b>${Math.round(k[x][N][0])}</b></div>`).join('')}</div>
  <div class="uitleg"><span style="--k:#566a7c">Balk: draaide per 100 keer, 2023 tot en met 2026</span><span style="--k:var(--ink)">Stip: 2005 tot en met 2022</span><span style="--k:var(--zacht)">Streep: 50</span></div>
  <p>Ook niet met Fibonacci en een doel van 3 keer je inzet: sinds 2023 raakten 24 van de 100 trades het doel, en er waren er 27 tot 28 nodig om uit de kosten te komen.</p>
  <p>Orderblocks deden het sinds 2023 beter (${Math.round(k.blok[N][0])}), maar in de achttien jaar ervoor niet (${Math.round(k.blok[V][0])}). Reken er dus niet op.</p>
  <p class="zacht">Gemeten op ${getal(Object.keys(k).length?k.gewoon[V][2]+k.gewoon[N][2]+k.sterk[V][2]+k.sterk[N][2]:0)} aankomsten bij gewone en sterke niveaus van tien paren. Na spread en commissie hield geen van deze vier groepen in beide periodes winst over.</p>`;
}
function tekenBoek(){
  const l=[...st.log].filter(e=>st.live||e.paar===st.paar).sort((a,b)=>b.t-a.t),klaar=l.filter(e=>e.uit==='D'||e.uit==='B'),D=klaar.filter(e=>e.uit==='D').length;
  zet($('boek'),`<h2>Logboek</h2>`+(l.length?`<p>${klaar.length?`${D} keer gedraaid en ${klaar.length-D} keer doorgebroken bij ${klaar.length} afgeronde aankomsten sinds het vaste geheugen van 10 december 2026.`:'Nog geen afgeronde aankomst.'}</p>
  <table><thead><tr><th scope="col">Wanneer</th><th scope="col">Paar</th><th scope="col">Waar</th><th scope="col">Uitkomst</th></tr></thead><tbody>${l.slice(0,25).map(e=>`<tr><td>${datum(e.dag,false)}${e.live?' '+klok(e.t):''}</td><td>${naam(e.paar)}</td><td>${e.soort==='niveau'?'niveau '+tekst(e.paar,e.k*K.G*K.pipVan(e.paar)):esc(e.tf)+'-orderblock '+tekst(e.paar,e.kant>0?e.h:e.l)}</td><td>${UIT[e.uit]||'loopt nog'}</td></tr>`).join('')}</tbody></table>`:
  `<p class="zacht">Elke aankomst op een sterk niveau of vers orderblock komt hier te staan, met wat er daarna gebeurde. ${st.live||g(st.paar).s.tot>st.vast[st.paar].s.tot?'Er was er nog geen.':'Dat begint zodra er nieuwe koersen binnenkomen.'}</p>`));
}
let druk=0,later=false; // niets verversen onder een vinger of muisknop: anders gaat een tik verloren
const los=()=>setTimeout(()=>{druk=0;if(later)teken();},0);
addEventListener('pointerdown',()=>druk=Date.now(),true);for(const x of['pointerup','pointercancel','dragend'])addEventListener(x,los,true);
const LEGENDA={koers:'<li><i style="background:#e6eef3"></i>Omhoog</li><li><i style="background:#7d93a7"></i>Omlaag</li>',geheugen:'<li><i style="background:var(--mint);width:10px;height:10px;border-radius:50%"></i>Draaide op het gekozen niveau</li>'};
function teken(){
  if(!innerWidth)return; // staat in het kantoor achter een ander kopje
  if(Date.now()-druk<2000){later=true;return;}later=false;tekenParen();
  const live=st.kop==='koers';$('live').hidden=!live;$('kop').hidden=$('sub').hidden=live;
  zet($('kopjes'),[['koers','Koers'],['geheugen','Geheugen']].map(([x,t])=>`<button type="button" data-kop="${x}" aria-pressed="${x===st.kop}">${t}</button>`).join(''));
  if(!g(st.paar))return;
  $('koersform').hidden=koers(st.paar).live||st.wacht;if(!st.live&&!st.wacht)$('bron').textContent='Geheugen tot en met '+datum(g(st.paar).s.dag);
  if(live)blad.teken();else{$('melding').textContent='';tekenKaart();if($('alarm').hidden)document.title='Forex-geheugen';}
  zet($('legenda'),LEGENDA[live?'koers':'geheugen']+'<li><i style="background:var(--niveau)"></i>Sterk niveau</li><li><i style="background:var(--blok)"></i>Vers, sterk orderblock</li><li>Tik in de grafiek om een prijs te kiezen</li>');
  tekenLadder();tekenNiveau();tekenBoek();if(document.activeElement!==$('koers'))$('koers').value=tekst(st.paar,koers(st.paar).prijs);
}

// melding
let geluid=null;
function piep(){if(!geluid)return;const t=geluid.currentTime+.02;for(const[i,f]of[[0,660],[.2,880]]){const o=geluid.createOscillator(),v=geluid.createGain();o.frequency.value=f;o.connect(v).connect(geluid.destination);v.gain.setValueAtTime(.0001,t+i);v.gain.exponentialRampToValueAtTime(.3,t+i+.02);v.gain.exponentialRampToValueAtTime(.0001,t+i+.18);o.start(t+i);o.stop(t+i+.2);}}
function alarm(e){
  const z=e.soort==='niveau'&&zones(e.paar).find(z=>e.k>=z.k1-1&&e.k<=z.k2+1),waar=e.soort==='niveau'?`sterk niveau ${tekst(e.paar,z?z.prijs:e.k*K.G*K.pipVan(e.paar))}: hier draaide de prijs ${z?z.n:+e.n} keer`:`een vers ${esc(e.tf)}-orderblock op ${tekst(e.paar,e.l)} – ${tekst(e.paar,e.h)}`;
  $('alarmtekst').textContent=`${klok(e.t)} ${naam(e.paar)} raakt ${waar}`;$('alarm').hidden=false;$('alarmkijk').onclick=()=>{st.keus[e.paar]=e.soort==='niveau'?{k:e.k}:{blok:{l:e.l,h:e.h}};kiesPaar(e.paar);$('alarm').hidden=true;teken();};
  document.title='● '+naam(e.paar)+' op niveau';piep();
  if(inKantoor)parent.postMessage({koersmelding:$('alarmtekst').textContent},'http://127.0.0.1:18764');
  if('Notification'in window&&Notification.permission==='granted')try{new Notification(naam(e.paar)+' op niveau',{body:$('alarmtekst').textContent});}catch{}
}
$('alarmweg').onclick=()=>{$('alarm').hidden=true;teken();};
$('geluid').onclick=()=>{
  if(geluid){geluid.close();geluid=null;}else{geluid=new(window.AudioContext||window.webkitAudioContext)();piep();if('Notification'in window&&Notification.permission==='default')Notification.requestPermission();}
  $('geluid').querySelector('span').textContent=geluid?'Geluid uitzetten':'Geluid aanzetten';$('geluid').setAttribute('aria-pressed',!!geluid);
};

// het geheugen en logboek van de lokale server: alleen wat deze pagina nog niet heeft. De koers zelf komt via koers.js
async function haalStand(){
  const q=await haal('stand?'+PAREN.filter(g).map(p=>p+'='+g(p).s.tot).join('&'));st.log=q.log;
  for(const p of PAREN){const x=q.paren[p];if(!x||!st.vast[p])continue;if(x.groei)st.g[p]=K.Geheugen.van(st.vast[p],x.groei);if(x.dag)st.dag[p]=x.dag;}
  $('geluid').hidden=false;const nieuw=q.log.filter(e=>e.live&&q.nu-e.t<900000&&!st.gezien.has(e.id));
  for(const e of nieuw){st.gezien.add(e.id);alarm(e);}if(nieuw.length)bew.zet('gezien',[...st.gezien].slice(-200));
  return true;
}
// op de telefoon: koers en laatste dagen via de eigen Alpha Vantage-koppeling (gratis sleutel: 25 aanvragen per dag)
const wacht=ms=>new Promise(r=>setTimeout(r,ms));
async function vraag(tool,input){
  const r=await st.mcp.callTool(KOPPEL,tool,input);let p=r.payload;if(typeof p==='string')try{p=JSON.parse(p);}catch{}
  if(p&&p.error)throw p.error;return p;
}
function dagenErbij(p,rijen){
  const m=g(p),nu=Math.floor(Date.now()/864e5),F=rijen.filter(x=>x[0]<nu&&(x[0]+3)%7<5).map(x=>[x[0]*K.DAG,...x.slice(1)]);
  m.opBezoek=(k,r,ts)=>K.noteer(st.log,m,k,r,ts*1000,Math.floor(ts/K.DAG),false);for(const b of K.keten({D1:F},m.s.tot,nu*K.DAG))m.balk(...b);m.opBezoek=null;K.uitslagen(st.log,m);
}
$('haal').onclick=async()=>{
  const p=st.paar,van=p.slice(0,3),naar=p.slice(3);$('haal').disabled=true;$('fout').textContent='Koers ophalen';
  try{
    const q=await vraag('CURRENCY_EXCHANGE_RATE',{from_currency:van,to_currency:naar,datatype:'json'}),x=+q['Realtime Currency Exchange Rate']['5. Exchange Rate'];if(!(x>0))throw{};
    st.koers[p]={prijs:x,wat:'Opgehaald om '+klok(Date.now())};bew.zet('koers-'+p,{prijs:x,t:Date.now()});teken();
    const vandaag=Math.floor(Date.now()/864e5);if((bew.lees('dagen-'+p,{}).op||0)<vandaag){
      await wacht(1400);const d=await vraag('FX_DAILY',{from_symbol:van,to_symbol:naar,outputsize:'compact',datatype:'csv'});
      const rijen=String(d.result||d).trim().split(/\r?\n/).slice(1).map(r=>r.split(',')).map(r=>[Date.parse(r[0])/864e5,...r.slice(1,5).map(Number)]).filter(r=>r.length===5&&r.every(Number.isFinite)&&r[2]>=r[3]).sort((a,b)=>a[0]-b[0]);
      if(rijen.length){dagenErbij(p,rijen);bew.zet('dagen-'+p,{op:vandaag,rijen:rijen.slice(-100)});}
    }
    $('fout').textContent='';teken();
  }catch(e){const t=e?String(e.type||'')+String(e.code||'')+String(e.message||''):'';
    $('fout').textContent=/rate.?limit/i.test(t)?'Alpha Vantage zit aan zijn limiet. Probeer het later of vul de koers zelf in.':/not_connected|reauth|manifest|policy/.test(t)?'Alpha Vantage is niet gekoppeld of niet toegestaan. Vul de koers zelf in.':'Ophalen lukte niet. Vul de koers zelf in.';}
  finally{$('haal').disabled=false;}
};
$('koersform').onsubmit=e=>{
  e.preventDefault();const p=st.paar,x=+$('koers').value.trim().replace(/\s/g,'').replace(',','.'),s=g(p).s.dc;
  if(!(x>s/3&&x<s*3)){$('fout').textContent=`Vul een koers in zoals ${tekst(p,s)}.`;return;}
  $('fout').textContent='';st.koers[p]={prijs:x,wat:'Zelf ingevuld'};bew.zet('koers-'+p,{prijs:x,t:Date.now(),zelf:true});$('koers').blur();teken();
};

const blad=window.Koersblad({st,bew,g,koers,dichtst,basis,tekst,naam,cijfers,getal,pips,klok,esc,zet,haal,haalStand,teken,sleutel});
function kiesPaar(p){st.paar=p;bew.zet('paar',p);$('fout').textContent='';blad.paar();teken();document.querySelector(`#paren [data-p="${p}"]`)?.scrollIntoView({block:'nearest',inline:'nearest'});}
$('paren').onclick=e=>{const b=e.target.closest('[data-p]');if(b)kiesPaar(b.dataset.p);};
$('periode').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.tf)return blad.kies(b.dataset.tf);st.periode=b.dataset.per;bew.zet('periode',st.periode);tekenKaart();};
$('kopjes').onclick=e=>{const b=e.target.closest('[data-kop]');if(b){st.kop=b.dataset.kop;bew.zet('kop',st.kop);teken();}};
$('ladder').onclick=e=>{const b=e.target.closest('[data-kies]');if(!b)return;const s=b.dataset.kies,p=st.paar;st.keus[p]=s[0]==='z'?{k:+s.slice(1)}:{blok:(([l,h])=>({l,h}))(s.slice(1).split('_').map(Number))};teken();};
window.grafiekMuis($('grafiek'),$('tip'));new ResizeObserver(()=>{if(g(st.paar))teken();}).observe($('vak'));

const script=s=>new Promise((ok,nee)=>{const e=document.createElement('script');e.src=s;e.onload=ok;e.onerror=()=>nee(Error(s));document.head.append(e);});
async function laad(p){
  await script('geheugen/'+p+'.js');st.vast[p]=window.GEHEUGEN[p];st.g[p]=K.Geheugen.van(st.vast[p]);
  const d=bew.lees('dagen-'+p,null),k=bew.lees('koers-'+p,null);if(d&&Array.isArray(d.rijen))dagenErbij(p,d.rijen);
  if(k&&k.prijs>0&&Date.now()-k.t<864e5)st.koers[p]={prijs:k.prijs,wat:(k.zelf?'Zelf ingevuld om ':'Opgehaald om ')+klok(k.t)};
}
const start=async d=>{
  if(d&&d.keus)Object.assign(st.keus,d.keus); // keuzes van voor een nieuwe versie van de pagina
  tekenKans();teken();
  try{
    await laad(st.paar);teken();const live=location.protocol==='http:'&&await blad.start();
    for(const p of PAREN)if(p!==st.paar&&!g(p)){await laad(p);tekenParen();}
    if(live)return void blad.opnieuw(); // nu alle paren er zijn: ook hun groei ophalen
  }catch{$('kop').hidden=$('sub').hidden=false;$('live').hidden=true;$('kop').textContent='Het geheugen laadt niet';$('sub').textContent='Pak de hele map uit en laat Programma naast START.cmd staan.';return;}
  teken();const m=window.claude&&window.claude.use?await Promise.resolve(window.claude.use('mcp')).catch(()=>null):null;if(m){st.mcp=m;$('haal').hidden=false;}
};
const hot=window.claude&&window.claude.hot;
if(hot&&hot.snapshot)hot.snapshot(()=>({keus:st.keus}));
if(hot&&hot.ready)hot.ready(start);else start(hot&&hot.data);
}
