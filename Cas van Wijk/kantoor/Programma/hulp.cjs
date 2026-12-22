'use strict';
// V27.45: noodstop, demo-meter en controle. Leest de MT5-gegevens van de brug en plaatst zelf nooit een order.
// Alles staat in de TvW-map van MT5 (kantoor-hulp), dus het blijft bewaard bij een nieuwe versie van het kantoor.
const fs=require('node:fs'), {createHash}=require('node:crypto');
const LIJN=require('./meterlijn.json'); // onderzoek/o2/p38.cjs, optie lijn: 244 starts van 1.3 in 2023-2026, hoge kosten
const DAG=864e5, UUR=36e5, map='kantoor-hulp';
const amsterdam=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Amsterdam',year:'numeric',month:'2-digit',day:'2-digit'});
const dag=t=>amsterdam.format(t);

module.exports=function({root,versie,status,optionalRead,writeAtomic,agenda,longGold,longBtc,koers,eva,sessie,annuleer}){
  // Een onleesbaar bestand telt als aan: bij twijfel geen nieuwe orders.
  let stop={aan:false};
  try{
    stop=JSON.parse(fs.readFileSync(root+'/'+map+'/noodstop.json','utf8'));
    if(typeof stop?.aan!=='boolean')throw Error('onleesbaar');
  }catch(e){if(e.code!=='ENOENT')stop={aan:true,sinds:Date.now(),fout:'Het bestand van de noodstop was onleesbaar. Voor de zekerheid staat hij aan.'};}
  const bewaken=()=>{if(stop.aan)throw Error('NOODSTOP staat aan: geen nieuwe orders. Zet hem uit bij Controle.');};
  // Aanzetten werkt direct. Het annuleren wacht op een order die net onderweg is (rij).
  async function noodstop(o,rij){
    if(typeof o.aan!=='boolean')throw Error('Kies aan of uit.');
    if(!o.aan){
      if(o.bevestigd!==true)throw Error('Bevestig dat de noodstop uit mag.');
      return rij(async()=>{
        await writeAtomic(map,'noodstop.json',JSON.stringify({aan:false,sinds:Date.now()}));
        stop={aan:false,sinds:Date.now()};return stop;
      });
    }
    if(!stop.aan)stop={aan:true,sinds:Date.now()};
    return rij(async()=>{
      const uit=await annuleer();
      if(!stop.aan)return stop;
      try{await writeAtomic(map,'noodstop.json',JSON.stringify({aan:true,sinds:stop.sinds}));}
      catch(e){return {...stop,...uit,fout:'De noodstop werkt nu, maar is niet bewaard: na opnieuw starten staat hij uit. '+e.message};}
      return {...stop,...uit};
    });
  }

  // Demo-meter
  const sleutel=t=>/^\d{1,20}$/.test(String(t.account))&&t.connected&&t.equity>0
    ?createHash('sha256').update(JSON.stringify([String(t.account),t.accountServer||'',t.demo])).digest('hex').slice(0,24):null;
  async function lees(k){
    const raw=await optionalRead(map,'meter-'+k+'.json');
    if(!raw)return {punten:[]};
    const d=JSON.parse(raw);
    return {instelling:d.instelling||null,punten:Array.isArray(d.punten)?d.punten.filter(p=>Array.isArray(p)&&p[1]>0):[]};
  }
  let meterRij=Promise.resolve();
  const inRij=f=>{const p=meterRij.then(f);meterRij=p.catch(()=>{});return p;};
  // Hooguit een punt per dag: het laatst gemeten vermogen van die dag.
  const meet=()=>inRij(async()=>{
    const t=await status(false),k=sleutel(t);
    if(!k)return;
    const d=await lees(k),nu=dag(Date.now()),i=d.punten.findIndex(p=>p[0]===nu);
    if(i>=0)d.punten[i]=[nu,t.equity];else d.punten.push([nu,t.equity]);
    d.punten=d.punten.slice(-800);
    await writeAtomic(map,'meter-'+k+'.json',JSON.stringify(d));
  });
  const datum=/^\d{4}-\d{2}-\d{2}$/;
  const instellen=o=>inRij(async()=>{
    const t=await status(false),k=sleutel(t);
    if(!k)throw Error('Verbind eerst MT5. De meter hoort bij de rekening die open staat.');
    if(o.account!==String(t.account))throw Error('De MT5-rekening is gewijzigd. Open Controle opnieuw.');
    if(!datum.test(o.start)||!Number.isFinite(Date.parse(o.start))||o.start>dag(Date.now())||o.start<'2020-01-01')throw Error('Kies een startdatum tot en met vandaag.');
    if(typeof o.saldo!=='number'||!(o.saldo>=1)||o.saldo>1e9)throw Error('Vul het startsaldo in.');
    if(![1,2].includes(o.fase))throw Error('Kies fase 1 of fase 2.');
    const d=await lees(k);
    d.instelling={start:o.start,saldo:o.saldo,fase:o.fase};
    await writeAtomic(map,'meter-'+k+'.json',JSON.stringify(d));
    return {bewaard:true};
  });
  // Rechte lijn tussen de meetdagen; dag 0 is het startsaldo.
  function norm(fase,n){
    const R=[[0,100,100,100,100,0,0,0],...LIJN[fase===2?5:10]];
    if(n>=R.at(-1)[0])return R.at(-1).slice(1);
    const i=R.findIndex(r=>r[0]>n),a=R[i-1],b=R[i],f=(n-a[0])/(b[0]-a[0]);
    return [1,2,3,4,5,6,7].map(j=>a[j]+(b[j]-a[j])*f);
  }
  async function meter(){
    const t=await status(false),k=sleutel(t);
    if(!k)return {verbonden:false,reden:t.reason||'MT5 is niet verbonden.'};
    const d=await inRij(()=>lees(k)),basis={verbonden:true,account:String(t.account),demo:t.demo,valuta:t.currency,vermogen:t.equity,vandaag:dag(Date.now())};
    if(!d.instelling)return {...basis,eerste:d.punten[0]||null};
    const {start,saldo,fase}=d.instelling,doel=fase===2?105:110,dagen=x=>Math.round((Date.parse(x)-Date.parse(start))/DAG);
    const n=dagen(basis.vandaag),stand=t.equity/saldo*100,[p2,p10,p50,p90,onder,weinig,midden]=norm(fase,n);
    const oordeel=stand>=doel?'doel':stand<=90?'kwijt':n<3?'kort':stand<p2?'ongewoon':stand<p10?'laag':'normaal';
    return {...basis,instelling:d.instelling,n,stand,doel,oordeel,norm:{p2,p10,p50,p90,onder,weinig,midden},buiten:n>90,lijn:LIJN[fase===2?5:10],
      punten:[...d.punten.filter(p=>p[0]>=start&&p[0]!==basis.vandaag).map(p=>[dagen(p[0]),p[1]/saldo*100]),[n,stand]]};
  }

  // Controle: elke regel is echt gemeten op het moment dat je klikt.
  async function controle(){
    const R=[],zet=(naam,stand,tekst,doe='')=>R.push({naam,stand,tekst,doe});
    const probeer=async(naam,f)=>{try{await f();}catch(e){zet(naam,'fout','Controle mislukt: '+e.message);}};
    const nu=Date.now(),t=await status(false);
    const geld=n=>new Intl.NumberFormat('nl-NL',{maximumFractionDigits:2}).format(n)+' '+t.currency;
    const wd=new Date(nu).getUTCDay(),uur=new Date(nu).getUTCHours();
    const goudDicht=wd===6||(wd===5&&uur>=21)||(wd===0&&uur<23)||(uur>=21&&uur<23);
    zet('Kantoor','goed',versie+' draait op deze pc.');
    zet('Noodstop',stop.aan?'let':'goed',stop.aan?'Staat aan. Er gaan geen nieuwe orders uit.':'Staat uit.',stop.aan?'Zet hem bovenaan uit als je weer wilt handelen.':'');
    if(!t.connected&&!t.binding)zet('MetaTrader 5','fout',t.reason||'Geen gegevens van MT5.','Open MetaTrader, zet TeamVanWijk op een grafiek met AlleenMeekijken op false en kijk bij Experts.');
    else{
      zet('MetaTrader 5',t.connected?'goed':'fout',t.connected?(t.demo?'Demo':'LIVE')+' bij '+t.broker+', vermogen '+geld(t.equity)+'.':'MT5 is niet verbonden met de broker.',t.connected?'':'Log opnieuw in via Bestand > Inloggen op handelsrekening.');
      zet('Orders plaatsen',t.ready?'goed':'fout',t.ready?'Algo Trading staat aan en de EA mag handelen.':t.reason,t.ready?'':'Zet in MetaTrader de knop Algo Trading aan.');
      if(!t.demo)zet('Rekeningsoort','let','Dit is een live-rekening met echt geld.','1.3 is nog niet bevestigd op een demo.');
      zet('Risicogrens in de EA',t.maxRisk>=.8&&t.maxRisk<=.9?'goed':'let','MaxRiskPct staat op '+t.maxRisk+'.',t.maxRisk<.8?'1.3 vraagt tot 0,80% per trade. Een lagere grens weigert orders. Zet hem op 0.9.':t.maxRisk>.9?'Zet hem op 0.9 bij de Inputs van TeamVanWijk.':'');
      for(const [m,naam] of [['XAUUSD','Koers goud'],['BTCUSD','Koers bitcoin']]){
        const q=t.quotes[m],oud=q?(nu-q.time)/1000:0;
        if(!q)zet(naam,'fout','MT5 geeft geen koers voor '+m+'.','Zet de markt in Marktoverzicht. Heet hij anders, vul dan SymbolMap in bij de EA.');
        else if(oud<=90)zet(naam,'goed',q.bid+' (nu)');
        else zet(naam,m==='XAUUSD'&&goudDicht?'goed':'let','Laatste koers is '+(oud<5400?Math.round(oud/60)+' minuten':Math.round(oud/3600)+' uur')+' oud.'+(m==='XAUUSD'&&goudDicht?' De goudmarkt is nu dicht.':''),m==='XAUUSD'&&goudDicht?'':'Bij een feestdag of pauze is dit normaal. Anders: controleer de verbinding.');
      }
    }
    for(const [naam,f,H,M] of [['Historie goud',longGold,5000,20000],['Historie bitcoin',longBtc,2500,9000]])await probeer(naam,async()=>{
      const L=await f();
      if(!L.H1.length)return zet(naam,'fout','Ontbreekt. Daardoor kan 1.3 niet goed rekenen.','Zet TeamVanWijk 2.23 op de grafiek en open de markt een keer op H1 en M15.');
      const eind=L.H1.at(-1).t+UUR,oud=(nu-eind)/UUR,dicht=naam==='Historie goud'&&(goudDicht||wd===1&&uur<2);
      const kort=L.H1.length<H||L.M15.length<M,laat=oud>3&&!dicht;
      zet(naam,kort||laat?'let':'goed',L.H1.length+' uur- en '+L.M15.length+' kwartiercandles, tot '+new Date(eind).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})+'.',
        kort?'Voor het filter van 1.3 zijn '+H+' uur- en '+M+' kwartiercandles nodig. Zolang dat er niet is, handelt 1.3 met half risico. Laat MT5 meer geschiedenis downloaden.':laat?'Loopt achter. Bij een feestdag is dat normaal, anders MT5 opnieuw starten.':'');
      if(naam==='Historie goud'&&parseFloat(L.version)<2.23)zet('Versie van de EA','fout','De EA is '+L.version+'.','Vervang hem door TeamVanWijk 2.23.');
    });
    await probeer('Nieuwsagenda',async()=>{
      try{const x=await agenda();if(!Array.isArray(x)||!x.length)throw Error('lege agenda');zet('Nieuwsagenda','goed','Opgehaald, '+x.length+(x.length===1?' bericht':' berichten')+' deze week.');}
      catch(e){zet('Nieuwsagenda','fout','Niet opgehaald ('+e.message+'). Zonder agenda plaatst het kantoor geen nieuwe orders.','Wacht een paar minuten en controleer opnieuw. Blijft het zo, kijk dan naar je internet.');}
    });
    await probeer('Live sessie',async()=>{
      const s=sessie(),aan=s&&s.end>nu;
      zet('Live sessie',aan?'goed':'let',aan?'Loopt tot '+new Date(s.end).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',weekday:'short',hour:'2-digit',minute:'2-digit'})+'.':'Er loopt geen automatische sessie. Er komen geen nieuwe trades en het kantoor schuift geen stops op.',aan?'':'Start hem bij Overzicht > Live.');
    });
    await probeer('Funded-bewaking',async()=>{
      const g=await eva.current();
      if(g.connected&&g.enabled)zet('Funded-bewaking','let',g.message||'Staat aan. Dan kan er maar één positie tegelijk open staan, terwijl 1.3 er meer nodig heeft.','Zet hem uit bij Funded als je 1.3 draait.');
      else zet('Funded-bewaking','goed','Staat uit. 1.3 gebruikt zijn eigen rem.');
    });
    await probeer('Koers',async()=>{const k=await koers.stand();zet('Koers',k.aan?'goed':'let',k.aan?'Het geheugen draait.':k.fout||'Het geheugen start nog op.','');});
    return {at:nu,regels:R};
  }
  const klok=setInterval(()=>meet().catch(()=>{}),6e5);klok.unref();
  setTimeout(()=>meet().catch(()=>{}),8000).unref();
  return {bewaken,noodstop,stand:()=>({noodstop:stop}),meter,instellen,meet,controle,norm};
};
