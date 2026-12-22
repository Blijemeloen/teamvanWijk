// Forex-geheugen: het kopje Koers. De live koers uit MT5 met het geheugen erin, en meekijken op de telefoon.
'use strict';
window.Koersblad=function(h){
  const K=window.Kern,$=i=>document.getElementById(i),{st,bew,g,koers,getal,naam,pips,zet,haal}=h;
  const TF={M5:'5 min',M15:'15 min',H1:'1 uur',H4:'4 uur',D1:'Dag'},kaars={},pijl={};
  let tf=TF[bew.lees('tf')]?bew.lees('tf'):'M15',bezig=false,klokje=0,versie=0,moet=false,vorige='',stil=true; // stil: de koers op het scherm loopt nu niet mee
  const seconde=t=>new Date(t).toLocaleTimeString('nl-NL'),moment=t=>new Date(t).toLocaleString('nl-NL',{weekday:'short',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'});
  const cijfers=p=>koers(p).cijfers||h.cijfers(p)+(koers(p).live?1:0),fijn=(p,x)=>getal(x,cijfers(p));

  // kaarsen: uit MT5, of zonder MT5 de dagkoersen uit het geheugen
  function balken(p){
    const k=kaars[p],m=g(p),s=m.s;if(k&&k.frames&&k.frames[tf])return{balken:k.frames[tf],duur:K.DUUR[tf],na:k.verschuiving,live:true};
    if(st.wacht||st.live&&!k)return null; // komt eraan
    return{balken:[...m.dagen,[s.dag,s.dop,s.dh,s.dl,s.dc]].map(x=>[x[0]*K.DAG,...x.slice(1)]),duur:K.DAG,na:0};
  }
  async function haalKaarsen(p){
    const q=await haal('kaarsen/'+p);kaars[p]=q.frames?q:{tijd:q.tijd};
  }
  function bijwerken(p){const k=kaars[p],q=koers(p);if(k&&k.frames&&q.live&&q.t)K.tik(k.frames,q.prijs,q.t/1000+k.verschuiving);}

  function zin(p){
    const d=h.dichtst(p);if(!d)return'Er is geen sterk niveau of vers orderblock in de buurt.';
    const af=`Nog ${getal(pips(p,d.ver))} pips ${d.ver>0?'omhoog':'omlaag'} tot `;
    if(d.z)return(d.op?`Staat nu op sterk niveau ${h.tekst(p,d.z.prijs)}. Hier`:`${af}sterk niveau ${h.tekst(p,d.z.prijs)}. Daar`)+` draaide de koers ${d.z.n} keer, gewoon is ${Math.round(d.z.o)}.`;
    return(d.op?'Staat nu in ':af)+`een vers ${d.b.tf}-orderblock van ${h.tekst(p,d.b.l)} tot ${h.tekst(p,d.b.h)}.`;
  }
  function teken(){
    const p=st.paar,m=g(p),k=koers(p),t=fijn(p,k.prijs),b=balken(p),D=kaars[p]?.frames?.D1,v=k.live&&D&&D.length>1?D[D.length-2][4]:0,dv=k.prijs-v,feit=[];
    $('lpaar').textContent=naam(p);zet($('lprijs'),cijfers(p)>h.cijfers(p)?`${t.slice(0,-1)}<sup>${t.slice(-1)}</sup>`:t);
    $('lpijl').textContent=!k.live||!pijl[p]?'':pijl[p]>0?'▲':'▼';$('lpijl').setAttribute('aria-label',!k.live||!pijl[p]?'':pijl[p]>0?'hoger dan daarnet':'lager dan daarnet');
    $('lsub').textContent=zin(p);$('live').classList.toggle('stil',stil);
    if(v)feit.push(['Vandaag',pips(p,dv)?`${dv>0?'▲':'▼'} ${getal(pips(p,dv))} pips (${dv>0?'+':'−'}${getal(Math.abs(dv)/v*100,2)}%)`:'0 pips']);
    if(k.laat)feit.push(['Spread',getal((k.laat-k.prijs)/m.pip,1)+' pips']);
    feit.push(['Gemiddelde dag',getal(m.s.at/m.pip)+' pips']);if(!k.live)feit.push(['Koers',k.wat]);
    zet($('lfeiten'),feit.map(([a,x])=>`<li>${a} <b>${h.esc(x)}</b></li>`).join(''));
    zet($('periode'),b&&!b.live?'':Object.entries(TF).map(([x,y])=>`<button type="button" data-tf="${x}" aria-pressed="${x===tf}">${y}</button>`).join(''));
    $('melding').textContent=st.wacht?'Live koers ophalen':b&&!b.live?(st.live?'Je ziet dagkoersen uit het geheugen. De grafiek loopt live mee zodra er koersen zijn.':'Hier zie je dagkoersen. Live volgen kan op je pc, onder Koers in Team van Wijk. Via de knop ‘Op je telefoon’ kijk je daar ook op je telefoon mee.'):'';
    if(!b){$('grafiek').innerHTML='';return;}
    window.tekenKaarsen($('grafiek'),$('tip'),{...h.basis(p),...b,atr:m.s.at,fijn:x=>fijn(p,x),pips:x=>getal(pips(p,x))});
    $('grafiek').setAttribute('aria-label',`Kaarsen van ${naam(p)}, ${TF[b.live?tf:'D1']}. ${zin(p)}`);
    if($('alarm').hidden)document.title=(stil?'':t+' ')+naam(p);
  }

  // stand van de verbinding, in gewone taal
  function bron(q){
    const laatste=Math.max(0,...Object.values(q.q).map(x=>x[3]*1000)),oud=q.nu-q.tijd>15000;let t,live=false;
    if(!q.tijd)t='Nog geen koersen uit MT5. Zet de EA TeamVanWijk aan met AlleenMeekijken op false.';
    else if(oud)t='Geen verbinding met MT5. Laatste koers '+moment(laatste||q.tijd);
    else if(!q.verbonden)t='MT5 heeft geen verbinding met je broker.';
    else if(!laatste)t='MT5 geeft nog geen koersen voor deze paren.';
    else if(q.nu-laatste>600000)t='Markt dicht. Laatste koers '+moment(laatste);
    else{t='Live '+seconde(q.tijd);live=true;}
    meld(t,live);
  }
  function meld(t,live){if($('bron').textContent!==t)$('bron').textContent=t;$('bron').className=live?'live':'';if(stil===live){stil=!live;vorige='';h.teken();}}
  async function ronde(){
    if(bezig)return;bezig=true;clearTimeout(klokje);
    try{
      const q=await haal('live'),p=st.paar,nu=JSON.stringify([q.q,q.kaarsen[p],q.versie,p]);st.live=true;st.wacht=false;
      for(const[x,[b,a,c,t]]of Object.entries(q.q)){const v=st.koers[x];if(v&&v.live&&v.prijs!==b)pijl[x]=b>v.prijs?1:-1;st.koers[x]={prijs:b,laat:a,cijfers:c,t:t*1000,live:true,wat:'MT5 om '+h.klok(t*1000)};}
      if(moet||q.versie!==versie){moet=false;await h.haalStand();versie=q.versie;}
      if(kaars[p]?.tijd!==q.kaarsen[p])await haalKaarsen(p);bijwerken(p);
      bron(q);if(nu!==vorige&&!weg()){vorige=nu;h.teken();}
    }catch(e){
      const eerst=st.wacht||!st.live;st.wacht=false;if(e.code===404){h.teken();return false;} // deze pagina staat ergens anders, zonder het programma
      if(eerst){st.live=true;h.teken();}
      meld(e.code===401?'De code klopt niet meer. Scan de QR-code op je pc opnieuw.':h.sleutel?'Geen contact met je pc. Staat het START-venster daar nog open?':'Geen contact met het programma. Staat het START-venster nog open?',false);
    }finally{bezig=false;}
    klokje=setTimeout(ronde,weg()?5000:1000);return true;
  }
  // niet in beeld: ander tabblad, of een ander kopje in het kantoor. Zodra je terug bent meteen weer de laatste koers
  function weg(){return document.hidden||!innerWidth;}
  let was=false;const terug=()=>{const w=weg();if(was&&!w&&st.live)ronde();was=w;};document.addEventListener('visibilitychange',terug);addEventListener('resize',terug);

  // meekijken op de telefoon: alleen op de pc zelf in te stellen
  async function mee(aan){
    let q;try{q=aan===undefined?await haal('telefoon'):await fetch('telefoon',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({aan})}).then(r=>{if(!r.ok)throw 0;return r.json();});}
    catch{$('mee').textContent='Dat lukte niet. Staat het START-venster nog open?';return;}
    const thuis=q.adressen.some(x=>x.soort==='thuis'),onderweg=q.adressen.some(x=>x.soort==='tailscale');
    $('mee').innerHTML=!q.aan?`<p>Je telefoon kijkt dan mee met dit programma: dezelfde live koers en hetzelfde geheugen. Hij ziet geen rekening, saldo of trades en kan niets veranderen.</p>
      <button type="button" class="hoofd" data-mee="1">Zet meekijken aan</button><p class="zacht">Vraagt Windows om toestemming voor Node.js? Kies dan Toestaan.</p>`:
      `${q.fout?`<p>${h.esc(q.fout)}</p>`:''}${!thuis?'<p>Er is geen thuisnetwerk gevonden. Verbind je pc met wifi of een kabel en open dit scherm opnieuw.</p>':''}
      <div class="codes">${q.adressen.map(x=>`<figure><figcaption><b>${x.soort==='thuis'?'Thuis':'Onderweg'}</b> ${x.soort==='thuis'?'via dezelfde wifi':'via Tailscale'}</figcaption><svg viewBox="-4 -4 45 45" shape-rendering="crispEdges" role="img" aria-label="QR-code voor je telefoon"><path d="${h.esc(x.qr)}"/></svg></figure>`).join('')}</div>
      <ol><li>Scan de code met de camera van je telefoon.</li><li>Zet de pagina via het browsermenu op je startscherm.</li><li>Laat dit programma en MT5 op de pc aan staan.</li></ol>
      ${thuis&&!onderweg?'<p class="zacht">Ook buiten de deur kijken? Zet Tailscale aan op je pc en je telefoon en open dit scherm opnieuw.</p>':''}
      <p class="zacht">Laadt de pagina niet? Sta Node.js toe in Windows Firewall en controleer of je telefoon op dezelfde wifi zit. Deel de code met niemand.</p>
      <button type="button" data-mee="0">Zet uit en maak de code ongeldig</button>`;
  }
  $('telefoon').onclick=()=>{$('mee').textContent='Even kijken';$('meekijk').showModal();mee();};
  $('meekijk').onclick=e=>{const b=e.target.closest('[data-mee]');if(b)mee(b.dataset.mee==='1');else if(e.target===$('meekijk'))$('meekijk').close();};
  $('meeweg').onclick=()=>$('meekijk').close();

  return{
    teken,opnieuw(){moet=true;vorige='';},
    kies(x){if(!TF[x])return;tf=x;bew.zet('tf',x);teken();},
    paar(){vorige='';const p=st.paar;if(st.live&&!kaars[p])haalKaarsen(p).then(()=>{bijwerken(p);h.teken();},()=>{});}, // meteen de kaarsen van het nieuwe paar
    async start(){const ok=await ronde();if(ok)$('telefoon').hidden=!!h.sleutel;return ok;},
  };
};
