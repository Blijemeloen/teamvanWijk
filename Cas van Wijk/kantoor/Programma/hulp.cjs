'use strict';
// Noodstop, demo-meter en controle (V27.45), stilstand (V27.46), meter voor Challenge halen en Funded houden en kosten (V27.58). Leest de MT5-gegevens van de brug en plaatst zelf nooit een order.
// Alles staat in de TvW-map van MT5 (kantoor-hulp), dus het blijft bewaard bij een nieuwe versie van het kantoor.
const fs=require('node:fs'), os=require('node:os'), {createHash}=require('node:crypto');
const kostendeel=require('./kosten.cjs');
// "h10" is Challenge halen fase 1 (976 starts, 180 dagen), "h5" fase 2 (de 789 starts die fase 1 haalden, 120 dagen) en "f" Funded houden (976 starts, een jaar). 2023-2026, echte robotcode met FTMO-kosten (onderzoek ronde 159)
const LIJN=require('./meterlijn.json'); // onderzoek/o2/p38.cjs, optie lijn: 244 starts in 2023-2026, hoge kosten. "5" en "10" zijn 1.3 (90 dagen), "r5" en "r10" de rustige trend (180 dagen), "s5" en "s10" de snelle versie en "p5" en "p10" 1.3 Plus (90 dagen)
const lijnVan=(fase,tactiek)=>tactiek==='funded'?LIJN.f:LIJN[({rustig:'r',snel:'s',plus:'p',halen:'h'}[tactiek]||'')+(fase===2?5:10)];
// Het oordeel van de meter in gewone woorden, voor het kantoor en de telefoon: kleur, kop, uitleg.
const OORDEEL={
  normaal:['goed','Normaal','Je demo loopt zoals de test. Laat hem lopen.'],
  laag:['let','Laag, maar komt voor','In de test stond 1 op de 10 starts op deze dag zo laag of lager. Nog geen reden om te stoppen.'],
  ongewoon:['fout','Ongewoon laag','Maar 1 op de 50 starts stond op deze dag zo laag. Controleer de spread, gemiste trades en of er geen andere tactiek op deze rekening draait.'],
  kort:['goed','Te vroeg om te oordelen','Kijk na ongeveer een week nog eens.'],
  doel:['goed','Doel gehaald','Voor de volgende fase: open een nieuwe demo of vul hieronder een nieuw startsaldo en fase 2 in.'],
  kwijt:['fout','Onder de verliesgrens','Bij FTMO zou deze rekening nu gesloten zijn (min 10%).'],
};
// De snelle versie en 1.3 Plus regelen de volgende fase of challenge zelf. De meter gaat dan vanzelf mee.
const VERDER='Het kantoor sluit alles en gaat zelf verder met de volgende fase. De meter gaat mee.';
const ANDERS={snel:{doel:VERDER,kwijt:'Deze challenge is verloren. Is er nog een tweede, dan begint die morgen vanzelf en gaat de meter mee.'},plus:{doel:VERDER,kwijt:'Deze challenge is verloren. Opnieuw beginnen kan bij Funded.'},
  halen:{doel:'Deze fase is klaar. Het kantoor sluit alles en opent niets nieuws. Begin de volgende fase op de nieuwe rekening van FTMO.',kwijt:'Deze challenge is verloren. Klik bij Overzicht > Live op Nieuwe ronde beginnen voor een nieuwe.'},funded:{kwijt:'Deze rekening is verloren. Bij FTMO begin je dan weer met een challenge.'}};
const zeg=(tactiek,o)=>{const [kleur,titel,uitleg]=OORDEEL[o];return {kleur,titel,uitleg:ANDERS[tactiek]?.[o]||uitleg};};
const DAG=864e5, UUR=36e5, map='kantoor-hulp';
const amsterdam=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Amsterdam',year:'numeric',month:'2-digit',day:'2-digit'});
const dag=t=>amsterdam.format(t);

module.exports=function({root,versie,status,optionalRead,writeAtomic,agenda,agendaStand,longGold,longBtc,koers,eva,orb,sessie,annuleer,inloggen,portfolio}){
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

  // Stilstand van een doorlopende sessie: gaten van meer dan 5 minuten tussen twee levenstekens. Zelf stoppen telt niet mee.
  let hart={laatst:0,stil:[]},hartOp=0;
  try{
    const h=JSON.parse(fs.readFileSync(root+'/'+map+'/hartslag.json','utf8'));
    if(h.laatst>0&&h.laatst<=Date.now())hart.laatst=h.laatst;
    if(Array.isArray(h.stil))hart.stil=h.stil.filter(x=>Array.isArray(x)&&x[0]>0&&x[1]>x[0]);
  }catch{}
  function hartslag(gestopt=false){
    const nu=Date.now();
    if(hart.laatst&&nu-hart.laatst>3e5)hart.stil.push([hart.laatst,nu]);
    hart={laatst:gestopt?0:nu,stil:hart.stil.filter(x=>x[1]>nu-30*DAG).slice(-300)};
    if(!gestopt&&nu-hartOp<6e4)return;
    hartOp=nu;
    writeAtomic(map,'hartslag.json',JSON.stringify(hart)).catch(()=>{});
  }
  function stilstand(nu=Date.now(),dagen=7){
    const van=nu-dagen*DAG,rij=[...hart.stil,...(hart.laatst&&nu-hart.laatst>3e5?[[hart.laatst,nu]]:[])].filter(x=>x[1]>van).map(x=>[Math.max(x[0],van),x[1]]);
    return {gemeten:hart.laatst>0||hart.stil.length>0,uren:rij.reduce((a,x)=>a+x[1]-x[0],0)/UUR,langst:rij.reduce((a,x)=>!a||x[1]-x[0]>a[1]-a[0]?x:a,null)};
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
    if(![undefined,'1.3','rustig','snel','plus','halen','funded'].includes(o.tactiek))throw Error('Kies de tactiek: Challenge halen, Funded houden, 1.3, 1.3 Plus, de rustige trend of de snelle versie.');
    const d=await lees(k);
    d.instelling={start:o.start,saldo:o.saldo,fase:o.fase,tactiek:o.tactiek||'1.3'};
    await writeAtomic(map,'meter-'+k+'.json',JSON.stringify(d));
    return {bewaard:true};
  });
  // Rechte lijn tussen de meetdagen; dag 0 is het startsaldo.
  function norm(fase,n,tactiek){
    const R=[[0,100,100,100,100,0,0,0],...lijnVan(fase,tactiek)];
    if(n>=R.at(-1)[0])return R.at(-1).slice(1);
    const i=R.findIndex(r=>r[0]>n),a=R[i-1],b=R[i],f=(n-a[0])/(b[0]-a[0]);
    return [1,2,3,4,5,6,7].map(j=>a[j]==null||b[j]==null?null:a[j]+(b[j]-a[j])*f); // null: te weinig lopende starts in de test
  }
  async function meter(){
    const t=await status(false),k=sleutel(t);
    if(!k)return {verbonden:false,reden:t.reason||'MT5 is niet verbonden.'};
    const d=await inRij(()=>lees(k)),basis={verbonden:true,account:String(t.account),demo:t.demo,valuta:t.currency,vermogen:t.equity,vandaag:dag(Date.now())};
    if(!d.instelling)return {...basis,eerste:d.punten[0]||null};
    const {start,saldo,fase}=d.instelling,tactiek=d.instelling.tactiek||'1.3',lijn=lijnVan(fase,tactiek),laatste=lijn.at(-1)[0],doel=tactiek==='funded'?null:fase===2?105:110,dagen=x=>Math.round((Date.parse(x)-Date.parse(start))/DAG);
    const n=dagen(basis.vandaag),stand=t.equity/saldo*100,[p2,p10,p50,p90,onder,weinig,midden]=norm(fase,n,tactiek);
    const oordeel=doel&&stand>=doel?'doel':stand<=90?'kwijt':n<3?'kort':stand<p2?'ongewoon':stand<p10?'laag':'normaal';
    return {...basis,instelling:d.instelling,tactiek,n,stand,doel,oordeel,...zeg(tactiek,oordeel),norm:{p2,p10,p50,p90,onder,weinig,midden},laatste,buiten:n>laatste,lijn,
      punten:[...d.punten.filter(p=>p[0]>=start&&p[0]!==basis.vandaag).map(p=>[dagen(p[0]),p[1]/saldo*100]),[n,stand]]};
  }

  // Controle: elke regel is echt gemeten op het moment dat je klikt.
  async function controle(){
    const R=[],zet=(naam,stand,tekst,doe='')=>R.push({naam,stand,tekst,doe});
    const probeer=async(naam,f)=>{try{await f();}catch(e){zet(naam,'fout','Controle mislukt: '+e.message);}};
    const nu=Date.now(),t=await status(false);
    const geld=n=>new Intl.NumberFormat('nl-NL',{maximumFractionDigits:2}).format(n)+' '+t.currency;
    const wd=new Date(nu).getUTCDay(),uur=new Date(nu).getUTCHours();
    const moment=t=>new Date(t).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',weekday:'short',hour:'2-digit',minute:'2-digit'});
    const goudDicht=wd===6||(wd===5&&uur>=21)||(wd===0&&uur<23)||(uur>=21&&uur<23);
    zet('Kantoor','goed',versie+' draait op deze pc.');
    await probeer('Computer',async()=>{
      const gb=n=>new Intl.NumberFormat('nl-NL',{maximumFractionDigits:1}).format(n/2**30)+' GB',vrij=os.freemem(),schijf=await fs.promises.statfs(root).then(x=>x.bavail*x.bsize),op=nu-os.uptime()*1000,krap=vrij<4e8,vol=schijf<5e9;
      zet('Computer',krap||vol?'let':'goed',gb(vrij)+' geheugen vrij van '+gb(os.totalmem())+', '+gb(schijf)+' schijf vrij. Aan sinds '+new Date(op).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})+'.',
        krap?'Sluit andere programma\'s en grafieken die je niet gebruikt.':vol?'Maak ruimte op de schijf. Als die vol is, kan het kantoor niets bewaren.':'');
    });
    // Alleen op een VPS: komt het kantoor na een herstart van Windows vanzelf terug? null = niet te meten.
    if(inloggen)await probeer('Na een herstart',async()=>{
      const x=await inloggen();
      if(x!==null)zet('Na een herstart',x?'goed':'let',x?'Windows logt vanzelf in. Daarna start het kantoor.':'Start Windows opnieuw op, dan staat alles stil tot jij inlogt.',x?'':'Voor echt 24/7: zie AUTOMATISCH INLOGGEN in LEESMIJ.txt.');
    });
    zet('Noodstop',stop.aan?'let':'goed',stop.aan?'Staat aan. Er gaan geen nieuwe orders uit.':'Staat uit.',stop.aan?'Zet hem bovenaan uit als je weer wilt handelen.':'');
    if(!t.connected&&!t.binding)zet('MetaTrader 5','fout',t.reason||'Geen gegevens van MT5.','Open MetaTrader, zet TeamVanWijk op een grafiek met AlleenMeekijken op false en kijk bij Experts.');
    else{
      zet('MetaTrader 5',t.connected?'goed':'fout',t.connected?(t.demo?'Demo':'LIVE')+' bij '+t.broker+', vermogen '+geld(t.equity)+'.':'MT5 is niet verbonden met de broker.',t.connected?'':'Log opnieuw in via Bestand > Inloggen op handelsrekening.');
      zet('Orders plaatsen',t.ready?'goed':'fout',t.ready?'Algo Trading staat aan en de EA mag handelen.':t.reason,t.ready?'':'Zet in MetaTrader de knop Algo Trading aan.');
      if(!t.demo)zet('Rekeningsoort','let','Dit is een live-rekening met echt geld.','1.3 is nog niet bevestigd op een demo. De rustige trend, de snelle versie en 1.3 Plus werken alleen op een demo.');
      zet('Risicogrens in de EA',t.maxRisk>=.8&&t.maxRisk<=.9?'goed':'let','MaxRiskPct staat op '+t.maxRisk+'.',t.maxRisk<.8?'1.3 vraagt tot 0,80% per trade en de rustige trend, de snelle versie en 1.3 Plus tot 0,90%. Een lagere grens weigert orders. Zet hem op 0.9.':t.maxRisk>.9?'Zet hem op 0.9 bij de Inputs van TeamVanWijk.':'');
      for(const [m,naam] of [['XAUUSD','Koers goud'],['BTCUSD','Koers bitcoin']]){
        const q=t.quotes[m],oud=q?(nu-q.time)/1000:0;
        if(!q)zet(naam,'fout','MT5 geeft geen koers voor '+m+'.','Zet de markt in Marktoverzicht. Heet hij anders, vul dan SymbolMap in bij de EA.');
        else if(oud<=90)zet(naam,'goed',q.bid+' (nu)');
        else zet(naam,m==='XAUUSD'&&goudDicht?'goed':'let','Laatste koers is '+(oud<5400?Math.round(oud/60)+' minuten':Math.round(oud/3600)+' uur')+' oud.'+(m==='XAUUSD'&&goudDicht?' De goudmarkt is nu dicht.':''),m==='XAUUSD'&&goudDicht?'':'Bij een feestdag of pauze is dit normaal. Anders: controleer de verbinding.');
      }
    }
    for(const x of kosten?.regels(t)||[])R.push(x);
    for(const [naam,f,H,M] of [['Historie goud',longGold,5000,20000],['Historie bitcoin',longBtc,2500,9000]])await probeer(naam,async()=>{
      const L=await f();
      if(!L.H1.length)return zet(naam,'fout','Ontbreekt. Daardoor kunnen 1.3, 1.3 Plus, de rustige trend en de snelle versie niet goed rekenen.','Zet TeamVanWijk 2.23 op de grafiek en open de markt een keer op H1 en M15.');
      const eind=L.H1.at(-1).t+UUR,oud=(nu-eind)/UUR,dicht=naam==='Historie goud'&&(goudDicht||wd===1&&uur<2);
      const kort=L.H1.length<H||L.M15.length<M,laat=oud>3&&!dicht;
      zet(naam,kort||laat?'let':'goed',L.H1.length+' uur- en '+L.M15.length+' kwartiercandles, tot '+new Date(eind).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})+'.',
        kort?'Voor het filter zijn '+H+' uur- en '+M+' kwartiercandles nodig. Zolang dat er niet is, handelen 1.3, 1.3 Plus en de rustige trend met half risico. De snelle versie heeft dit filter niet. Laat MT5 meer geschiedenis downloaden.':laat?'Loopt achter. Bij een feestdag is dat normaal, anders MT5 opnieuw starten.':'');
      if(naam==='Historie goud'&&parseFloat(L.version)<2.23)zet('Versie van de EA','fout','De EA is '+L.version+'.','Vervang hem door TeamVanWijk 2.23.');
    });
    await probeer('Nieuwsagenda',async()=>{
      try{
        const x=await agenda(),{at,fout}=agendaStand(),aantal=x.length+(x.length===1?' bericht':' berichten')+' deze week.';
        if(fout)zet('Nieuwsagenda','let','Vernieuwen lukt nu niet ('+fout+'). Het kantoor gebruikt de lijst van '+moment(at)+', '+aantal,'Je hoeft niets te doen. Het kantoor probeert het vanzelf opnieuw.');
        else zet('Nieuwsagenda','goed','Opgehaald, '+aantal);
      }
      catch(e){zet('Nieuwsagenda','fout','Niet opgehaald ('+e.message+'). Zonder agenda plaatst het kantoor geen nieuwe orders.','Wacht een paar minuten en controleer opnieuw. Blijft het zo, kijk dan naar je internet.');}
    });
    await probeer('Live sessie',async()=>{
      const s=sessie(),aan=s&&s.end>nu;
      if(aan&&nu-s.beat>6e5)zet('Live sessie','fout','De sessie geeft sinds '+moment(s.beat)+' geen teken meer.','Laat het kantoor open staan in je browser en zet de slaapstand van je pc uit.');
      else zet('Live sessie',aan?'goed':'let',aan?s.rolling?'Loopt 24/7 door tot jij stopt.':'Loopt tot '+moment(s.end)+'.':'Er loopt geen automatische sessie. Er komen geen nieuwe trades en het kantoor schuift geen stops op.',aan?'':'Start hem bij Overzicht > Live.');
    });
    await probeer('Stilstand',async()=>{
      const {gemeten,uren,langst}=stilstand(nu);
      if(!gemeten)return zet('Stilstand','goed','Nog niet gemeten. Dat begint zodra je een doorlopende sessie start.');
      const duur=u=>u<1?Math.round(u*60)+' minuten':new Intl.NumberFormat('nl-NL',{maximumFractionDigits:1}).format(u)+' uur';
      zet('Stilstand',uren<2?'goed':'let',uren?'De sessie stond de laatste 7 dagen '+duur(uren)+' stil. Het langst: '+duur((langst[1]-langst[0])/UUR)+' vanaf '+moment(langst[0])+'.':'De sessie stond de laatste 7 dagen niet stil.',
        uren<2?'':'De tactieken zijn getest zonder stilstand. Bij 1.3 scheelt elke nacht uit een derde van de kans. Zet de slaapstand van je pc uit en laat MT5 en het kantoor open. Zet 127.0.0.1 in je browser bij de sites die altijd actief blijven.');
    });
    await probeer('Funded-bewaking',async()=>{
      const g=await eva.current();
      if(g.connected&&g.enabled)zet('Funded-bewaking','let',g.message||'Staat aan. Dan kan er maar één positie tegelijk open staan, terwijl 1.3, 1.3 Plus, de rustige trend en de snelle versie er meer nodig hebben.','Zet hem uit bij Funded als je een van die tactieken draait.');
      else zet('Funded-bewaking','goed','Staat uit. 1.3 en de rustige trend gebruiken hun eigen rem, de snelle versie en 1.3 Plus hun eigen ronde.');
    });
    await probeer('TVW-ORB',async()=>{const x=await orb.controle();zet(x.naam,x.stand,x.tekst,x.doe);});
    await probeer('Koers',async()=>{const k=await koers.stand();zet('Koers',k.aan?'goed':'let',k.aan?'Het geheugen draait.':k.fout||'Het geheugen start nog op.','');});
    return {at:nu,regels:R};
  }
  const kosten=portfolio?kostendeel({status,portfolio,sleutel,optionalRead,writeAtomic,map}):null;
  if(kosten)setInterval(()=>kosten.meet().catch(()=>{}),15e3).unref();
  const klok=setInterval(()=>meet().catch(()=>{}),6e5);klok.unref();
  setTimeout(()=>meet().catch(()=>{}),8000).unref();
  // laatst = wanneer het team voor het laatst alles kon doen (0 = zelf gestopt), stil = het laatste gat van meer dan 5 minuten.
  return {bewaken,hartslag,stilstand,hart:()=>({laatst:hart.laatst,stil:hart.stil.at(-1)||null}),kosten,noodstop,stand:()=>({noodstop:stop}),meter,instellen,meet,controle,norm};
};
