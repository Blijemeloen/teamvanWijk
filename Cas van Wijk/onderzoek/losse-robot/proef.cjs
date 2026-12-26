// Proeven op de echte code van TVW-Plus.mq5 (1.3 Plus als losse robot), op de koersen van MT5 en met de kosten van FTMO.
// node losse-robot/proef.cjs <werkmap> [alles]        61 starts per jaar en alle storingen. Met "alles" 183 starts per jaar, ook met top en bodem van elke candle andersom, met extra glijden en met een heel jaar de tijd. Uitgang 0 = alles goed.
// node losse-robot/proef.cjs <werkmap> tikken <map>    10 starts per jaar op echte goudtikken (jjjj-mm.bin: per tik UTC in ms als int64, bied en laat in duizendsten als int32), een paar minuten.
// TVW_OUD=<map> node losse-robot/proef.cjs <werkmap> oud    alleen de starts van 2018-2022 op de oude koersen (zie oud/laad.cjs), ook met een heel jaar de tijd.
// Met TVW_KLOK=15, 30 of 45 ervoor schuiven alle koersen zoveel minuten en komen er nieuwe uurcandles (ronde 133). Met "candles" (of TVW_ALLEEN=1 bij oud) alleen de koersbestanden en het filter, voor sim starten.
// De werkmap krijgt candles, code en uitkomsten en hoort buiten de repo. Nodig: g++ met C++20.
const fs=require('fs'),path=require('path'),{execFileSync,spawn}=require('child_process');
const [W,wat='',TIK]=process.argv.slice(2);if(!W)throw Error('geef een werkmap');
const O=path.join(__dirname,'..','o2')+'/',DATA=path.join(__dirname,'..','..','marktdata-mt5')+'/',OUD=wat==='oud',WM=OUD?W+'/oud':W;fs.mkdirSync(WM,{recursive:true});
const {MK}=require(O+'mkt.cjs');let goed=0,mis=0;const eis=(ok,tekst)=>{ok?goed++:mis++;console.log((ok?'goed  ':'FOUT  ')+tekst)};

// 1. Candles naar bestanden van zes getallen: tijd, open, hoog, laag, slot, spread in punten
const candles=(naam,B)=>{const F=new Float64Array(B.length*6);B.forEach((b,i)=>F.set([b.t/1000,b.o,b.h,b.l,b.c,b.sp||0],i*6));fs.writeFileSync(WM+'/'+naam+'.bin',Buffer.from(F.buffer))};
const m5=()=>fs.readFileSync(DATA+fs.readdirSync(DATA).find(x=>/^XAUUSD.*_M5_/.test(x)),'latin1').split(/\r?\n/).slice(1).filter(Boolean).map(r=>{const x=r.split('\t'),[j,m,d]=x[0].split('.').map(Number),[u,n]=x[1].split(':').map(Number);return{t:Date.UTC(j,m-1,d,u,n),o:+x[2],h:+x[3],l:+x[4],c:+x[5],sp:+x[8]}});
const KL=(+process.env.TVW_KLOK||0)*6e4,schuif=B=>KL?B.map(b=>({...b,t:b.t-KL})):B;
const uren=(H,M)=>{if(!KL)return H;const U=schuif(H).filter(b=>b.t<M[0].t);let u=null;for(const b of M){const t=Math.floor(b.t/36e5)*36e5;if(!u||u.t!==t)U.push(u={...b,t});else{u.h=Math.max(u.h,b.h);u.l=Math.min(u.l,b.l);u.c=b.c}}return U};
if(OUD){const L=require('../oud/laad.cjs').laad(MK,2018,2022);candles('0K',schuif(L.G()))}else candles('0K',schuif(m5()));
const XM=schuif(MK.XAU.M()),BM=schuif(MK.BTC5.M()),XH=uren(MK.XAU.H(),XM),BH=uren(MK.BTC5.H(),BM);candles('0H',XH);candles('0M',XM);candles('1H',BH);candles('1M',BM);

// 2. MQL5 naar C++: eigenschappen en invoer weg, rijen zonder maat worden Arr<>
function omzetten(){
 const T='string|double|long|int|bool|ulong|Kaars|Markt|Dag|Keus|Proef|Opdracht|Trade|MqlRates|MqlCalendarValue';let s=fs.readFileSync(path.join(__dirname,'..','..','kantoor','TVW-Plus.mq5'),'utf8').replace(/^#(property|include).*$/gm,'').replace(/^input (?=\w)/gm,'').replace('double Rem(){','int SPRINT=0;double SNEL=0,REM1[5]={0},REM2[5]={0};double Rem(){if(SNEL>0)return SNEL;if(SPRINT>0&&fase==1&&!Funded()&&ArraySize(T)>0&&PraagDag((long)TimeTradeServer())-PraagDag(T[0].van)>=SPRINT)return 1;const double*w=fase==2?REM2:REM1;if(w[0]>0){const double b=AccountInfoDouble(ACCOUNT_BALANCE)/start*100;return w[b<94?4:b<96?3:b<98?2:b<99.5?1:0];}');s=s.replace('GEWICHT[deel]*Rem()*filter*(Funded()?KLEINER:1)','(fase==2&&GEW2[deel]>0?GEW2[deel]:GEW1[deel]>=0?GEW1[deel]:GEWICHT[deel])*Rem()*(fase==2&&VRIJ2?1:filter)*(Funded()?(GEWF[deel]>=0?GEWF[deel]/GEWICHT[deel]:KLEINER)*Opbouw():1)').replace('double Rem(){','double GEW2[3]={0},HELL=0,TOP=1;bool VRIJ2=false;double Opbouw(){const double b=AccountInfoDouble(ACCOUNT_BALANCE)/start;return HELL>0&&b>1?MathMin(TOP,1+(b-1)*HELL):1;}double Rem(){');s=s.replace('*(Funded()?Rem():1);','*(Funded()?Rem():1),top=Funded()&&DAGRUIM>0?MathMin(top0,MathMax(start*0.005,start*DAGRUIM/100+MathMin(0,vandaag))):top0;').replace('const double top=0.045*','const double top0=0.045*').replace('double GEW2','double GEWF[3]={-1,-1,-1},GEW1[3]={-1,-1,-1},DAGRUIM=0,GEW2');s=s.replace('wil>=(Funded()?0.5:0.25)*per','wil>=(Funded()?(AccountInfoDouble(ACCOUNT_BALANCE)<start*KLEINVAN/100?0.5:KLEINLOT):0.25)*per').replace('double GEWF','double KLEINLOT=0.5,KLEINVAN=0,GEWF');if(!s.includes('KLEINLOT):0.25'))throw Error('kleinste lot niet gevonden');if(!s.includes('top0;'))throw Error('plafond niet gevonden');if(!s.includes('Opbouw():1'))throw Error('risico niet gevonden');if(!s.includes('SNEL'))throw Error('Rem niet gevonden'); // SNEL: alleen in de proefbank, de snelle versie zonder rem, en een andere rem in fase 1 of 2 (ronde 137)
 // EIGEN (ronde 144): eigen account zonder FTMO-regels, alleen in de proefbank. Inzet = K x gewicht x buffer boven de vloer / 10%, vloer = 90% van het hoogste saldo (1), van de inleg (2), of het hoogste van 90% van de inleg en EIGENTERUG x het hoogste saldo (3).
 const vervang=(a,n)=>{if(s.split(a).length!==2)throw Error('eigen account: niet gevonden: '+a);s=s.replace(a,()=>n)};
 vervang('double Rem(){','double EIGENK=0,EIGENMAX=3,EIGENTERUG=0.8,TOPSALDO=0;int EIGENVLOER=1;bool EIGENDICHT=false;double Basis(){const double s=AccountInfoDouble(ACCOUNT_BALANCE);if(EIGENK<=0)return s;const double b=MathMin(s,AccountInfoDouble(ACCOUNT_EQUITY));TOPSALDO=MathMax(TOPSALDO,s);return b>0?s*MathMax(0.,MathMin(EIGENMAX,EIGENK*(b-(EIGENVLOER==3?MathMax(0.9*start,EIGENTERUG*TOPSALDO):0.9*(EIGENVLOER==1?TOPSALDO:start)))/(0.1*b))):0;}double Rem(){if(EIGENK>0)return 1;');
 vervang('(Funded()?(GEWF[deel]>=0','(EIGENK>0?(GEWF[deel]>=0?GEWF[deel]/GEWICHT[deel]:1):Funded()?(GEWF[deel]>=0');vervang('ver=(prijs-stop)*d,saldo=AccountInfoDouble(ACCOUNT_BALANCE)','ver=(prijs-stop)*d,saldo=Basis()');vervang('ruimte=start*0.02+','ruimte=(EIGENK>0?saldo:start)*0.02+');
 vervang('top0=0.045*AccountInfoDouble(ACCOUNT_EQUITY)','top0=0.045*(EIGENK>0?Basis():AccountInfoDouble(ACCOUNT_EQUITY))');vervang('||vandaag<=-start*0.05)','||(EIGENK<=0&&vandaag<=-start*0.05))');vervang('||vandaag+vermogen-saldo<=-start*0.05','||(EIGENK<=0&&vandaag+vermogen-saldo<=-start*0.05)');vervang('if(!Funded())return "";\n  if(m==1)','if(!Funded()||(EIGENK>0&&!EIGENDICHT))return "";\n  if(m==1)');
 s=s.replace(new RegExp('(const )?\\b('+T+') &(\\w+)\\[\\]','g'),(_,c,t,n)=>(c||'')+'Arr<'+t+'> &'+n);
 return s.replace(new RegExp('((?:^|(?<=[;{(\\n]))\\s*)('+T+') ([^;()=]*\\w\\[\\][^;()]*|[^;()]*,\\w+\\[\\][^;()]*);','g'),(_,wit,t,rest)=>{const d=[];let diep=0,cur='';for(const c of rest){if('({['.includes(c))diep++;if(')}]'.includes(c))diep--;if(c===','&&!diep){d.push(cur);cur=''}else cur+=c}d.push(cur);
  const rij=d.map(x=>x.trim()).filter(x=>x.endsWith('[]')).map(x=>x.slice(0,-2)),rest2=d.filter(x=>!x.trim().endsWith('[]'));return wit+(rest2.length?t+' '+rest2.join(',')+';':'')+'Arr<'+t+'> '+rij.join(',')+';'});
}
fs.writeFileSync(W+'/robot.inc',omzetten());for(const f of ['mt5.hpp','sim.cpp'])fs.copyFileSync(path.join(__dirname,f),W+'/'+f);
execFileSync('g++',['-O3','-march=native','-std=c++20','-Wall','-Wno-unused','-o',W+'/sim',W+'/sim.cpp'],{stdio:'inherit'});

// Hoogstens vier programma's tegelijk
let bezig=0;const rij=[];const volgende=()=>{while(bezig<4&&rij.length){const [a,klaar]=rij.shift();bezig++;const k=spawn(W+'/sim',a);let u='',f='';k.stdout.on('data',x=>u+=x);k.stderr.on('data',x=>f+=x);k.on('close',code=>{bezig--;klaar({u:u.split('\n').filter(Boolean),f:f.trim(),code});volgende()})}};
const sim=(...a)=>new Promise(r=>{rij.push([a.map(String),r]);volgende()});
const starten=async(jaar,opties)=>{const r=await sim('starten',WM,jaar,...opties),j=r.u.find(x=>x.startsWith('J;'))?.split(';')||[];return{S:r.u.filter(x=>x.startsWith('S;')).map(x=>x.split(';')),T:r.u.filter(x=>x.startsWith('T;')),n:+j[2],ok:+j[3],F:r.u.filter(x=>x.startsWith('F;')).map(x=>x.split(';').map(Number)),weg:+j[4],trades:+j[5],laag:+j[6],dag:+j[7],fouten:+j[8],adv:+j[11],vul:+j[12],f:r.f}};
const stukken=async(soort,van,tot)=>{const s=Math.ceil((tot-van)/16),d=await Promise.all([...Array(16).keys()].map(i=>sim(soort,WM,van+i*s,Math.min(tot,van+(i+1)*s))));return d.flatMap(x=>x.u).map(x=>x.split(' '))};

(async()=>{
 const DAG=864e5,van=Math.floor((OUD?Date.UTC(2018,0,1):XM[0].t)/DAG),tot=Math.floor(XM.at(-1).t/DAG)+1;
 // 3. Signalen naast de testmotor: keuze van het Azie-deel en stand van het filter, met alleen de geschiedenis die de robot live opvraagt
 const {prep,phase}=require(O+'engP.cjs'),{donH,combo}=require(O+'stratH.cjs'),{gptA}=require(O+'stratA.cjs'),{wrap}=require(O+'cand2.cjs');
 const [K,L]=[await stukken('keus',van,tot),await stukken('lijn',van,tot)];
 const c=gptA({M:XM,N:120,thr:2}).init(XH),eigen=new Map(K.map(x=>[+x[0],x]));let zelfde=0,anders=0;
 for(const [d,k] of c.pick){const x=eigen.get(d);if(!x||+x[4]<200||d<van)continue;const s=c.sig.get(d);(+x[1]===k*s.dir&&Math.abs(x[3]-Math.max(2.5,.15*s.typical))<.0002)?zelfde++:anders++}
 eis(zelfde>500&&anders===0,`keuze van het Azie-deel gelijk aan de testmotor op ${zelfde} dagen, anders op ${anders}`);
 const P=prep([{name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},{name:'BTC5',H:BH,M:BM,cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}]);
 const o={r:1,cost:'high',noLimit:true,rec:[],eqCap:4.5/.7};phase(P,0,XM.at(-1).t,1e9,o);
 const motor=new Map(o.rec.map((x,k)=>[x[0],k<60?1:x&&o.rec[k-1][1]>=o.rec.slice(k-60,k).reduce((s,y)=>s+y[1],0)/60?1:0])),stand=new Map(L.map(x=>[+x[0],+x[1]]));zelfde=anders=0;
 for(const [d,s] of motor)if(stand.get(d)>=0)s===stand.get(d)?zelfde++:anders++;
 eis(zelfde>500&&anders<=(OUD?.02*zelfde:0),`stand van het filter gelijk aan de testmotor op ${zelfde} dagen, anders op ${anders}`);
 const F=WM+'/filter.txt';fs.writeFileSync(F,[...motor].map(([d,s])=>d+' '+(stand.get(d)>=0?stand.get(d):s)).join('\n')); // zolang er te weinig geschiedenis is telt de testmotor
 if(wat==='candles'||process.env.TVW_ALLEEN)return;
 const basis=['filter='+F,'saldo=10000','fijn=1','sluitslip=0.0001','comuit=0.5'];

 if(wat==='tikken'){ // 4a. Echte tikken naast de candles uit dezelfde tikken
  execFileSync(W+'/sim',['tikcandles',TIK,W],{stdio:'inherit'});const J=[2023,2024,2025,2026],q=(j,i)=>j===2026?4*i:5+19*i,B=['filter='+F,'saldo=10000','tester=1','handel=1'];
  const R=await Promise.all(J.flatMap(j=>[...Array(10).keys()].map(i=>Promise.all([['tik='+TIK],['tikcandles=1','fijn=1']].map(x=>starten(j,[...B,'eerste='+q(j,i),'laatste='+q(j,i),...x]))))));
  J.forEach((j,k)=>{const r=R.slice(10*k,10*k+10);console.log(`${j}: gehaald op tikken ${r.filter(x=>x[0].ok).length}/10, op candles ${r.filter(x=>x[1].ok).length}/10, laagste ${Math.min(...r.map(x=>x[0].laag))}%, slechtste dag ${Math.min(...r.map(x=>x[0].dag))}%`)});
  eis(R.every(x=>x[0].fouten===0&&x[0].trades>0),'eigen controles op echte tikken: elke trade een stop, hoogstens 0,90% risico, stops alleen strakker');
  return}

 // 4b. De starts van elk jaar
 const jaren=OUD?[2018,2019,2020,2021,2022]:[2023,2024,2025,2026],veel=wat==='alles'||OUD,R=[];
 const lijst=[['90 dagen','elke='+(veel?1:3)],...(veel?[['90 dagen, top en bodem van elke candle in omgekeerde volgorde','elke=1','omkeer=1'],['90 dagen, 2 bp glijden per kant in plaats van 0,6','elke=1','slip=0.0002'],['een heel jaar de tijd, top en bodem in omgekeerde volgorde','elke=3','omkeer=1','dagen=365']]:[]),...(OUD?[['een half jaar de tijd, en na halen of verlies nog 30 dagen door','elke=3','omkeer=1','dagen=180','door=30']]:[])];
 for(const [naam,...x] of lijst){const jj=x.includes('dagen=365')?jaren.slice(0,-1):jaren,r=await Promise.all(jj.map(j=>starten(j,[...basis,...x]))); // het laatste jaar heeft nog geen heel jaar koersen erna
  console.log(naam+':');jj.forEach((j,i)=>console.log(`  ${j}: ${r[i].ok} van ${r[i].n} gehaald (${Math.round(r[i].ok/r[i].n*100)}%), kwijt ${r[i].weg}, trades per start ${r[i].trades}, laagste ${r[i].laag}%, slechtste dag ${r[i].dag}%`));if(!x.includes('slip=0.0002'))R.push(...r)}
 eis(R.every(r=>r.fouten===0&&r.n>=61),'eigen controles: elke trade een stop, hoogstens 0,90% risico, stops alleen strakker, het advies op de goede ochtenden en na het einde stil');
 eis(R.reduce((s,r)=>s+r.adv,0)>100,`advies voor een nieuwe challenge: ${R.reduce((s,r)=>s+r.adv,0)} ochtenden in ${R.reduce((s,r)=>s+r.n,0)} starts`);
 if(OUD)return;
 // 5. Storingen: tien starts in 2024 en 2025
 const proef=async(...x)=>{const r=await Promise.all([2024,2025].map(j=>starten(j,[...basis,'handel=1','elke=40',...x])));return{T:r.flatMap(y=>y.T),n:r.reduce((s,y)=>s+(y.n||0),0),fouten:r.reduce((s,y)=>s+(y.fouten||0),0),f:r.map(y=>y.f).join(' ').trim()}};
 const ref=await proef(),deel=(a,b)=>{const s=new Set(b);return a.filter(x=>s.has(x)).length/a.length};
 const mag=[['herstart gemiddeld elke 6 uur',.99,'herstart=6'],['herstart gemiddeld elk uur',.99,'herstart=1','zaad=5'],['berichten naar de telefoon aan',1,'meld=1'],['na halen of verlies nog 10 dagen door',1,'door=10'],['een op vijf orders geweigerd',0,'weiger=0.2'],['een op twee orders geweigerd',0,'weiger=0.5'],['handelsgeschiedenis komt later binnen',0,'verberg=3'],['5.000 gestort na 20 dagen',0,'stort=5000'],['alleen fase 2',0,'fase=2'],['MT5 laat een nieuwe trade 3 tikken later zien',.8,'traag=3'],['robot op twee grafieken tegelijk',1,'dubbel=1'],['eigen filter live berekend',1,'filter=robot']];
 const niet=[['geen rekeningnummer ingevuld','demo=0'],['rekening met echt geld','modus=2'],['wedstrijdrekening','modus=1'],['andere demo ingelogd','login=5002'],['Algo Trading uit','algo=0'],['rekening zonder losse trades naast elkaar','marge=0'],['servertijd een uur voor','klok=3600'],['servertijd een uur achter','klok=-3600'],['order van iets anders op de rekening','wachtend=1']];
 const [A,B]=await Promise.all([Promise.all(mag.map(x=>proef(...x.slice(2)))),Promise.all(niet.map(x=>proef(...x.slice(1))))]);
 // Saldo komt later binnen: hij wacht. Elke start die daarna met dezelfde trade begint moet verder precies gelijk zijn.
 const groep=T=>{const g=new Map();for(const x of T){const t=x.split(';')[1];g.set(t,[...(g.get(t)||[]),x].sort((a,b)=>a.split(';')[5]-b.split(';')[5]))}return g},laat=await proef('leeg=200'),g0=groep(ref.T),g1=groep(laat.T),gelijk=[...g0].filter(([t,x])=>x[0]===g1.get(t)?.[0]);
 eis(gelijk.length>=5&&laat.fouten===0&&gelijk.every(([t,x])=>x.length===g1.get(t).length&&deel(x,g1.get(t))===1),`saldo pas na 200 tikken binnen: geen order zonder saldo, ${gelijk.length} van ${g0.size} starts met dezelfde eerste trade en die zijn verder precies gelijk, ${laat.fouten} fouten ${laat.f.slice(0,120)}`);
 mag.forEach(([naam,min],i)=>{const r=A[i],d=r.T.length?deel(r.T,ref.T):0;eis(r.T.length>50&&r.fouten===0&&d>=min,`${naam}: ${r.T.length} trades (gewoon ${ref.T.length}), ${Math.round(d*1000)/10}% precies gelijk, ${r.fouten} fouten ${r.f.slice(0,120)}`)});
 // 6. De challenge-stand: fase 2 op een eigen rekening, na elke fase stil, 4 echte handelsdagen, en alleen bij FTMO op het ingevulde nummer
 const CH=['echt=5001','firma=FTMO','modus=2'],loop=async(...x)=>{const r=await Promise.all(jaren.map(j=>starten(j,[...basis,...x,...(veel?['elke=3']:['elke=10'])])));const som=k=>r.reduce((s,y)=>s+(y[k]||0),0);return{ok:som('ok'),n:som('n'),fouten:som('fouten'),vul:som('vul'),f:r.map(y=>y.f).join(' ').trim()}};
 const H=['dagen=180','tweede=60','omkeer=1','apart=1'],goedC=[['challenge-stand, beide fases, half jaar, hoogstens twee',...CH,...H],['challenge-stand, herstart gemiddeld elk uur',...CH,...H,'herstart=1','zaad=5'],['challenge-stand, een op vijf orders geweigerd',...CH,...H,'weiger=0.2'],['challenge-stand, geschiedenis komt later binnen',...CH,...H,'verberg=3'],['challenge-stand, na fase 1 nog 30 dagen door',...CH,'dagen=180','door=30','meld=1'],['challenge-stand, alleen fase 2, nog 30 dagen door',...CH,'dagen=180','door=30','fase=2']];
 const nietC=[['challenge-stand buiten FTMO','echt=5001'],['challenge-stand, ander nummer','echt=5002','firma=FTMO'],['demo en challenge allebei ingevuld','demo=5001',...CH],['challenge met TelVanaf','telvanaf=5',...CH],['challenge zonder losse trades naast elkaar','marge=0',...CH],['challenge met Algo Trading uit','algo=0',...CH]];
 const [ref2,GC,NC]=await Promise.all([loop(...H),Promise.all(goedC.map(x=>loop(...x.slice(1)))),Promise.all(nietC.map(x=>proef(...x.slice(1))))]);
 console.log(`  demo-stand met fase 2 apart: ${ref2.ok} van ${ref2.n}`);GC.forEach((r,i)=>eis(r.fouten===0&&r.ok>.4*r.n&&r.vul>0,`${goedC[i][0]}: ${r.ok} van ${r.n} gehaald, ${r.vul} kleine trades voor een handelsdag, ${r.fouten} fouten ${r.f.slice(0,120)}`));
 nietC.forEach(([naam],i)=>eis(NC[i].T.length===0&&NC[i].n>0,`${naam}: ${NC[i].T.length} trades in ${NC[i].n} starts`));
 const NU='=1/0.7/0.4/0.25/0.1',VOL='=1/1/1/1/1',[RT,RU,RV]=await Promise.all([loop(...CH,...H,'rem1'+NU,'rem2'+VOL),loop(...CH,...H,'reminfase2=1'),loop(...CH,...H,'rem1'+NU,'rem2'+NU)]);
 eis(RT.fouten===0&&RT.ok===GC[0].ok&&RT.vul===GC[0].vul,`Challenge halen: de robot zelf en de proefbank zonder rem in fase 2 geven dezelfde uitkomst (${GC[0].ok} en ${RT.ok} van ${RT.n})`);
 eis(RU.fouten===0&&RV.ok===RU.ok&&RV.vul===RU.vul,`RemInFase2 aan: de robot zelf en de proefbank met de rem in beide fases geven dezelfde uitkomst (${RU.ok} en ${RV.ok} van ${RU.n})`);
 // 7. De funded-stand (tactiek 1.0): geen doel, elke 14 dagen uitbetalen, goud nooit binnen 2 minuten van groot nieuws, in het weekend alles dicht. Het nieuws staat hier op vaste dagen: eerste vrijdag en twaalfde om 15:30, derde woensdag om 21:00.
 const nieuws=[];for(let d=van;d<=tot;d++){const x=new Date(d*DAG),w=x.getUTCDay(),m=x.getUTCDate();if((w===5&&m<8)||(m===12&&w%6))nieuws.push(d*86400+55800);if(w===3&&m>14&&m<22)nieuws.push(d*86400+75600)}fs.writeFileSync(W+'/nieuws.txt',nieuws.join('\n')+'\n');
 const FU=['funded=5001','nieuws='+W+'/nieuws.txt','starts=61','omkeer=1','dagen=365'],FF=['firma=FTMO','modus=2'],fun=async(...x)=>{const r=await Promise.all(jaren.map(j=>starten(j,[...basis,...FU,veel?'elke=10':'elke=30',...x]))),F=r.flatMap(y=>y.F),k=i=>F.reduce((s,y)=>s+y[i],0);return{n:F.length,weg:k(3),uit:k(5)/F.length,nieuws:k(7),pauze:k(8),weekend:k(9),fouten:r.reduce((s,y)=>s+(y.fouten||0),0),f:r.map(y=>y.f).join(' ').trim()}};
 const goedF=[['funded-stand bij FTMO',...FF],['funded-stand oefenen op een demo'],['funded-stand, herstart gemiddeld elk uur',...FF,'herstart=1','zaad=5'],['funded-stand, een op vijf orders geweigerd',...FF,'weiger=0.2','fijn=8'],['funded-stand, geschiedenis komt later binnen',...FF,'verberg=3'],['funded-stand, nieuwsagenda werkt de helft van de keren',...FF,'agenda=0.5'],['funded-stand, nieuwsagenda werkt nooit',...FF,'agenda=0'],['funded-stand, berichten aan',...FF,'meld=1']];
 const nietF=[['funded-stand met echt geld buiten FTMO','modus=2'],['funded-stand, ander nummer','login=5002',...FF],['funded en challenge allebei ingevuld','echt=5001',...FF],['funded en demo allebei ingevuld','demo=5001',...FF],['funded met TelVanaf','telvanaf=5',...FF],['funded zonder losse trades naast elkaar','marge=0',...FF],['funded met Algo Trading uit','algo=0',...FF]];
 const [GF,NF]=await Promise.all([Promise.all(goedF.map(x=>fun(...x.slice(1)))),Promise.all(nietF.map(x=>proef('funded=5001',...x.slice(1))))]);
 GF.forEach((r,i)=>eis(r.fouten===0&&r.weg===0&&r.uit>5&&r.nieuws===0&&r.weekend===0&&r.pauze===0,`${goedF[i][0]}: ${r.n} starts van een jaar, ${r.weg} kwijt, gemiddeld ${r.uit.toFixed(1)}% uitbetaald, ${r.nieuws} keer goud rond nieuws, ${r.weekend} keer iets open in het weekend, ${r.pauze} keer goud open in een pauze van meer dan 2 uur, ${r.fouten} fouten ${r.f.slice(0,120)}`));
 nietF.forEach(([naam],i)=>eis(NF[i].T.length===0&&NF[i].n>0,`${naam}: ${NF[i].T.length} trades in ${NF[i].n} starts`));
 niet.forEach(([naam],i)=>eis(B[i].T.length===0&&B[i].n>0,`${naam}: ${B[i].T.length} trades in ${B[i].n} starts`));
})().then(()=>{console.log(`${goed} goed, ${mis} fout`);process.exit(mis?1:0)}).catch(e=>{console.error(e);process.exit(1)});
