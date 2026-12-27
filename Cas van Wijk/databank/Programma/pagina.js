'use strict';
const $=id=>document.getElementById(id),maak=(t,k,x)=>{const e=document.createElement(t);if(k)e.className=k;if(x!=null)e.textContent=x;return e;};
let D={reeksen:[],koersen:[]},tab='reeksen',thema='',kies='',jaren=2,dagen={},agenda=[],punten=[],vraag=0;
const toon=w=>w==null?'–':w.toLocaleString('nl-NL',{maximumFractionDigits:Math.abs(w)>=1000?0:Math.abs(w)>=10?2:3});
const nl=d=>d?d.split('-').reverse().join('-'):'–',oud=r=>r.datum?(Date.now()-Date.parse(r.datum))/864e5:0;
const gewoon=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const past=(...x)=>{const t=gewoon(x.join(' '));return gewoon($('zoek').value).split(/\s+/).every(w=>t.includes(w));};
const zoekt=r=>past(r.naam,r.uitleg,r.thema,r.bron,r.id,r.getest);
const krijg=async u=>{const r=await fetch(u);if(!r.ok)throw Error('Ophalen lukte niet.');return r.json();};
function tabel(vak,kop,rijen,leeg){vak.replaceChildren();if(!rijen.length){vak.append(maak('p','zacht',leeg));return;}const t=maak('table'),h=maak('tr');for(const k of kop)h.append(maak('th','',k));t.append(maak('thead'));t.tHead.append(h);const b=maak('tbody');for(const r of rijen){const e=maak('tr');r.forEach(x=>e.append(typeof x==='number'?maak('td','g',toon(x)):maak('td','',x)));b.append(e);}t.append(b);vak.append(t);}
function lijst(){
  const T=[...new Set(D.reeksen.map(r=>r.thema))];$('themas').replaceChildren(...['',...T].map(t=>{const b=maak('button','',t||'Alles');b.setAttribute('aria-pressed',t===thema);b.onclick=()=>{thema=t;lijst();};return b;}));
  const R=D.reeksen.filter(r=>(!thema||r.thema===thema)&&zoekt(r));
  $('lijst').replaceChildren(...R.map(r=>{const b=maak('button','kaart'),v=r.waarde!=null&&r.vorige?r.waarde-r.vorige:null;b.setAttribute('aria-pressed',r.id===kies);b.append(maak('span','',r.naam),maak('span','w',toon(r.waarde)),maak('span','klein',r.aantal?`${r.thema} · ${nl(r.datum)}`:`${r.thema} · nog niet opgehaald`),maak('span','klein w',v==null?r.eenheid:`${v>0?'+':''}${toon(v)}`));b.onclick=()=>open(r.id);return b;}));
  if(!R.length)$('lijst').append(maak('p','zacht','Niets gevonden. Probeer een ander woord, zoals goud, rente of angst.'));
}
async function open(id){kies=id;lijst();const n=++vraag,x=(await krijg('/api/reeks?id='+encodeURIComponent(id))).punten;if(n!==vraag)return;punten=x;detail();}
function detail(){
  const r=D.reeksen.find(x=>x.id===kies),d=$('detail');if(!r)return;
  d.replaceChildren(maak('h2','',r.naam),maak('p','',r.uitleg));
  if(r.getest)d.append(maak('p','klein','In onze tests: '+r.getest+'.'));
  if(!r.aantal){d.append(maak('p','let',r.fout?'Ophalen lukte niet: '+r.fout:'Nog niet opgehaald. Druk op Alles bijwerken.'));return;}
  const b=maak('div','rij');for(const[j,t]of[[1,'1 jaar'],[2,'2 jaar'],[5,'5 jaar'],[10,'10 jaar'],[0,'Alles']]){const k=maak('button','',t);k.setAttribute('aria-pressed',j===jaren);k.onclick=()=>{jaren=j;detail();};b.append(k);}
  const lees=maak('p','zacht',`${toon(r.waarde)} ${r.eenheid} op ${nl(r.datum)}`),g=maak('div');d.append(b,lees,g);grafiek(g,lees,r);
  if(oud(r)>r.na+r.rust)d.append(maak('p','let','Let op: de bron geeft sinds '+nl(r.datum)+' niets nieuws.'));if(r.fout)d.append(maak('p','let','Laatste keer ophalen lukte niet: '+r.fout));
  const i=maak('p','klein',`${r.aantal.toLocaleString('nl-NL')} getallen vanaf ${nl(r.vanaf)}${r.herzien?`, ${r.herzien} later aangepast door de bron (het oude getal is bewaard)`:''}. Bron: `);if(r.site){const a=maak('a','',r.bron);a.href=r.site;a.target='_blank';a.rel='noreferrer';i.append(a);}else i.append(r.bron);
  const c=maak('a','','Download als CSV');c.href='/reeks.csv?id='+encodeURIComponent(r.id);d.append(i,c);
}
function grafiek(vak,lees,r){
  const van=jaren?new Date(Date.parse(r.datum)-jaren*365.25*864e5).toISOString().slice(0,10):'',P=punten.filter(p=>p[0]>=van).map(p=>[Date.parse(p[0]),p[1],p[0]]);if(P.length<2){vak.append(maak('p','zacht','Te weinig getallen in deze periode voor een lijn.'));return;}
  const B=Math.max(300,vak.clientWidth||600),H=300,l=64,o=26,t0=P[0][0],t1=P[P.length-1][0];let a=Infinity,z=-Infinity;for(const p of P){a=Math.min(a,p[1]);z=Math.max(z,p[1]);}if(a===z){a-=1;z+=1;}
  const x=t=>l+(t-t0)/(t1-t0)*(B-l-10),y=w=>10+(z-w)/(z-a)*(H-o-10),N='http://www.w3.org/2000/svg',e=(n,k,tx)=>{const q=document.createElementNS(N,n);for(const i in k)q.setAttribute(i,k[i]);if(tx!=null)q.textContent=tx;return q;},s=e('svg',{viewBox:`0 0 ${B} ${H}`,role:'img','aria-label':r.naam+' als lijn'});
  for(let i=0;i<=4;i++){const w=a+(z-a)*i/4;s.append(e('line',{x1:l,x2:B-10,y1:y(w),y2:y(w),stroke:'var(--rooster)'}),e('text',{x:l-8,y:y(w)+4,'text-anchor':'end'},toon(w)));}
  const n=B<500?3:5;for(let i=0;i<=n;i++){const t=t0+(t1-t0)*i/n;s.append(e('text',{x:x(t),y:H-6,'text-anchor':i?i===n?'end':'middle':'start'},new Date(t).toLocaleDateString('nl-NL',{month:'short',year:'numeric',timeZone:'UTC'})));}
  // hoogstens twee punten per beeldpunt: het hoogste en het laagste
  const M=new Map();for(const p of P){const k=Math.round(x(p[0]));const m=M.get(k);if(!m)M.set(k,[p,p]);else{if(p[1]<m[0][1])m[0]=p;if(p[1]>m[1][1])m[1]=p;}}
  const L=[...M.values()].flatMap(m=>m[0]===m[1]?[m[0]]:m[0][0]<m[1][0]?m:[m[1],m[0]]);
  s.append(e('path',{d:'M'+L.map(p=>x(p[0]).toFixed(1)+' '+y(p[1]).toFixed(1)).join('L'),fill:'none',stroke:'var(--reeks)','stroke-width':2,'stroke-linejoin':'round'}));
  const v=e('line',{y1:10,y2:H-o,stroke:'var(--zacht)',visibility:'hidden'}),c=e('circle',{r:5,fill:'var(--reeks)',stroke:'var(--vlak)','stroke-width':2,visibility:'hidden'});s.append(v,c);
  s.onpointermove=ev=>{const k=s.getBoundingClientRect(),t=t0+((ev.clientX-k.left)/k.width*B-l)/(B-l-10)*(t1-t0);let i=0,j=P.length-1;while(i<j){const m=(i+j)>>1;P[m][0]<t?i=m+1:j=m;}if(i&&t-P[i-1][0]<P[i][0]-t)i--;const p=P[i];v.setAttribute('x1',x(p[0]));v.setAttribute('x2',x(p[0]));c.setAttribute('cx',x(p[0]));c.setAttribute('cy',y(p[1]));for(const q of[v,c])q.setAttribute('visibility','visible');lees.textContent=`${toon(p[1])} ${r.eenheid} op ${nl(p[2])}`;};
  s.onpointerleave=()=>{for(const q of[v,c])q.setAttribute('visibility','hidden');lees.textContent=`${toon(r.waarde)} ${r.eenheid} op ${nl(r.datum)}`;};vak.append(s);
}
const dagtabel=()=>tabel($('dagtabel'),['Wat','Stand','Eenheid','Van'],D.reeksen.filter(r=>zoekt(r)&&dagen[r.id]).map(r=>[r.naam,dagen[r.id].waarde,r.eenheid,nl(dagen[r.id].datum)]),'Niets bekend op deze dag.');
const agendatabel=()=>tabel($('agendatabel'),['Tijd','Land','Zwaarte','Nieuws','Verwacht','Vorige'],agenda.filter(a=>past(...a)).slice().reverse().slice(0,500).map(a=>[new Date(a[0].replace(' ','T')+'Z').toLocaleString('nl-NL',{dateStyle:'short',timeStyle:'short'}),a[1],({High:'zwaar',Medium:'middel',Low:'licht',Holiday:'vrije dag'})[a[2]]||a[2],a[3],a[4],a[5]]),'Geen nieuws gevonden. Druk op Alles bijwerken.');
const koerstabel=()=>tabel($('koerstabel'),['Markt','Per','Van','Tot','Bestand','MB'],D.koersen.filter(k=>past(k.markt,k.tijd,k.bestand)).map(k=>[k.markt,k.tijd,nl(k.van),nl(k.tot),k.bestand,k.mb]),'Geen koersbestanden gevonden.');
async function haalDag(){if(!$('dag').value)return;dagen=await krijg('/api/dag?d='+$('dag').value);dagtabel();}
function teken(){for(const b of document.querySelectorAll('[role=tab]'))b.setAttribute('aria-selected',b.dataset.t===tab);for(const t of['reeksen','dag','agenda','koersen'])$('v-'+t).hidden=t!==tab;$('zoek').placeholder=({reeksen:'Zoek, bijvoorbeeld: goud, rente, angst, bitcoin',dag:'Zoek in deze dag',agenda:'Zoek nieuws, bijvoorbeeld: CPI of USD',koersen:'Zoek een markt, bijvoorbeeld: XAUUSD'})[tab];({reeksen:lijst,dag:dagtabel,agenda:agendatabel,koersen:koerstabel})[tab]();}
function melding(b,u){$('bij').disabled=!!b;$('melding').textContent=b?`Bezig met ophalen: ${b.klaar} van ${b.totaal}${b.nu?' ('+b.nu+')':''}`:u?`${u.erbij.toLocaleString('nl-NL')} nieuwe getallen${u.herzien?`, ${u.herzien} aangepast door de bron`:''}.${u.fout?` ${u.fout} ${u.fout===1?'bron lukte':'bronnen lukten'} niet: ${u.fouten.join('; ')}`:''}`:'';}
async function laad(){D=await krijg('/api/lijst');agenda=await krijg('/api/agenda');const n=D.reeksen.filter(r=>r.aantal);$('kop').textContent=`${D.reeksen.length} reeksen, ${n.reduce((s,r)=>s+r.aantal,0).toLocaleString('nl-NL')} getallen op deze computer`;melding(D.bezig,D.uitslag);teken();if(D.bezig)volg();const eerst=kies||(D.reeksen.find(r=>r.id==='reele_rente_10j')||D.reeksen[0])?.id;if(eerst)await open(eerst);if($('dag').value)await haalDag();}
async function volg(){for(;;){await new Promise(k=>setTimeout(k,700));const s=await krijg('/api/stand');melding(s.bezig,s.uitslag);if(!s.bezig)break;}await laad();}
const fout=e=>{$('melding').textContent='Er ging iets mis: '+e.message;};
$('bij').onclick=async()=>{try{await fetch('/api/bijwerken',{method:'POST',headers:{'X-Databank':'1'}});await volg();}catch(e){fout(e);}};
$('zoek').oninput=teken;$('dag').onchange=()=>haalDag().catch(fout);for(const b of document.querySelectorAll('[role=tab]'))b.onclick=()=>{tab=b.dataset.t;$('zoek').value='';teken();};
$('dag').value=new Date().toISOString().slice(0,10);let w;addEventListener('resize',()=>{clearTimeout(w);w=setTimeout(()=>{if(tab==='reeksen')detail();},150);});laad().catch(fout);
