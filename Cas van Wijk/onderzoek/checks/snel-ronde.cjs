// Kantoor V27.49 en V27.51: gelijkheid van snel.js (ronde, dagverlies, grens per idee) met de test (o2/p38.cjs, o2/p107.cjs). Vanuit onderzoek:
//   node checks/snel-ronde.cjs 2023 [2024 ...]        vergelijkt alle 183 starts per jaar met hoogstens 2 challenges, fase voor fase
//   node checks/snel-ronde.cjs plus 2023 [2024 ...]   1.3 Plus: een challenge, met rem en filter. plus oud 2018 kan ook
//   node checks/snel-ronde.cjs oud 2018 [2019 ...]    hetzelfde op de oude jaren (TVW_OUD nodig)
// De testmotor draait gewoon. Dit bestand kijkt mee per kwartierkaars en geeft dezelfde standen aan snel.js, zoals het kantoor dat elke minuut doet.
const path=require('path'),O=path.join(__dirname,'..'),PROG=process.env.TVW_PROG||path.join(O,'../kantoor/Programma');
const snel=require(path.join(PROG,'snel.js')),E=require('../o2/engP.cjs'),P7=require('../o2/p107.cjs'),DAY=864e5;
const plus=process.argv[2]==='plus';if(plus)process.argv.splice(2,1);
const oud=process.argv[2]==='oud',jaren=process.argv.slice(oud?3:2).map(Number);
const klok={dag:t=>new Date(t).toISOString().slice(0,10),middernacht:(t,n)=>(Math.floor(t/DAY)+n)*DAY}; // dagen van de test: servertijd in UTC
const M=['XAUUSD','BTCUSD'],T={starts:0,fases:0,stappen:0,ideeen:0,verschil:0,nee:0,minder:0,stand:{}},fout=[];
let loop=null; // de lopende start: {ronde, fases}
const zeg=(wat,x)=>{if(fout.length<10)fout.push(wat+' '+JSON.stringify(x));T.verschil++};
const rij=book=>{const posities=[],gesloten=[];for(const p of book){const x={id:p._id??=String(++rij.n),market:M[p.m],side:p.d>0?'LONG':'SHORT',opened:p.t};
  if(p.tc!=null)gesloten.push({...x,closed:p.tc,pnl:p.net+p.u*(p.close-p.e)*p.d});else posities.push({...x,sl:p.sl,swap:p.net,slMoney:p.u*(p.sl-p.e)*p.d})}
  return {posities,gesloten:gesloten.sort((a,b)=>b.closed-a.closed).slice(0,25)}};rij.n=0;
const stap=m=>{const u=snel.stap(loop.ronde,m,klok);loop.ronde=u.ronde;T.stappen++;return u};
// De grens per idee: vlak voor elke instap moet snel.js dezelfde ruimte geven als de meter van de test.
const meter=P7.meter;P7.meter=o=>{const m=meter(o),r=m.ruimte,b=m.bar;let mt=m;
 m.ruimte=(mi,d,t,rk)=>{const f=loop?.nu;if(f?.o.mt===mt){const {posities,gesloten}=rij(f.o.book),eq=100;
   stap({nu:t,saldo:100,vermogen:100,dag:0,open:posities.length,posities,gesloten});const k=snel.maat(loop.ronde,M[mi]+':'+(d>0?'LONG':'SHORT'),t,eq,rk),v=r(mi,d,t,rk);T.ideeen++;
   if(Math.abs(k.risico-v)>1e-9)zeg('idee',{t:new Date(t).toISOString(),mi,d,rk,test:v,kantoor:k.risico});if(!v)T.nee++;else if(v<rk-1e-12)T.minder++;return v}return r(mi,d,t,rk)};
 m.bar=(t,pos,s,verm,mk,koers)=>{b(t,pos,s,verm,mk,koers);const f=loop?.nu;if(f?.o.mt===mt){const bal=verm-pos.reduce((q,p)=>q+p.u*(koers(p)-p.e)*p.d,0);kaars(f,t,bal,verm)}};return m};
// Na elke kaars het dieptepunt van die kaars. Zolang de test doorloopt, mag snel.js niets vinden.
// Ligt ook het dieptepunt al boven het doel, dan hoort de test op deze zelfde kaars het doel te melden (controle na de fase).
function kaars(f,t,bal,verm){const w=f.laag;f.eq=verm;f.bal=bal;if(w>=100+f.target){f.boven=t;return}const {posities,gesloten}=rij(f.o.book),n=posities.length;
 const a=stap({nu:t,saldo:bal,vermogen:w,dag:w-f.o._b0,open:n,posities,gesloten});if(a.ronde.status!=='loopt')zeg('te vroeg',{t:new Date(t).toISOString(),w,b0:f.o._b0,s:a.ronde.status,log:a.regels})}
const fase=E.phase;E.phase=(P,k0,tEnd,target,o)=>{if(!loop||!o.mt||target>10)return fase(P,k0,tEnd,target,o);T.fases++;
 const t0=P.T[k0],R=()=>loop.ronde;if(loop.fases++===0)loop.ronde=snel.begin({account:'1',nu:t0,saldo:100,...(plus?{soort:'plus'}:{})},klok);
 // Voor een nieuwe fase of challenge: een seconde eerder nog wachten, op tijd beginnen.
 else{const begin=Math.floor(t0/DAY)*DAY;if(R().status!=='wacht')zeg('geen wacht',{t0:new Date(t0).toISOString(),s:R().status});
  else{if(loop.ts!==R().tot)zeg('begin',{test:new Date(loop.ts).toISOString(),kantoor:new Date(R().tot).toISOString()});
   stap({nu:R().tot-1,saldo:loop.bal,vermogen:loop.bal,dag:0,open:0,posities:[],gesloten:[]});if(R().status!=='wacht')zeg('te vroeg begonnen',R().tot);
   stap({nu:t0,saldo:100,vermogen:100,dag:0,open:0,posities:[],gesloten:[]})}void begin}
 if(R().status!=='loopt'||R().fase!==(target===5?2:1)||R().start!==100)zeg('fase',{t0:new Date(t0).toISOString(),target,s:R().status,f:R().fase,start:R().start});
 const f=loop.nu={o,target,eq:100,bal:100,laag:100};
 // De test zet hier op elke kaars het dieptepunt neer (o.rec). Zo krijgt snel.js per kaars precies dat getal, en niet het laagste van de dag.
 o.rec=[];Object.defineProperty(o,'_wmin',{get(){},set(v){f.laag=v}});
 const x=fase(P,k0,tEnd,target,o);loop.nu=null;const {posities,gesloten}=rij(o.book),n=posities.length;
 if(f.boven&&!(x.res===1&&x.kaal===f.boven))zeg('doel later',{boven:new Date(f.boven).toISOString(),x});
 if(x.res<0){const w=f.laag,u=stap({nu:x.t,saldo:f.bal,vermogen:w,dag:w-o._b0,open:n,posities,gesloten});if(u.ronde.sluit!=='kwijt')zeg('verlies gemist',{t:new Date(x.t).toISOString(),why:x.why,w,b0:o._b0});
  loop.bal=w;stap({nu:x.t,saldo:w,vermogen:w,dag:w-o._b0,open:0,posities:[],gesloten});loop.ts=(Math.floor(x.t/DAY)+1)*DAY}
 else if(x.res===1){const u=stap({nu:x.kaal,saldo:f.bal,vermogen:f.eq,dag:f.eq-o._b0,open:n,posities,gesloten});if(u.ronde.sluit!=='doel')zeg('doel gemist',{t:new Date(x.kaal).toISOString(),eq:f.eq});
  // Net als in de test telt de stand bij het doel; het saldo na het sluiten is hier gelijk aan het vermogen.
  loop.bal=f.eq;if(n)stap({nu:x.kaal,saldo:f.eq,vermogen:f.eq,dag:f.eq-o._b0,open:0,posities:[],gesloten:[]});loop.ts=(Math.floor(x.t/DAY)+1+2)*DAY}
 return x};
const log=console.log;console.log=(...a)=>{if(typeof a[0]==='string'&&a[0].startsWith('{"t0"')){const r=JSON.parse(a[0]),s=loop.ronde.status,poging=loop.ronde.poging;T.starts++;T.stand[s]=(T.stand[s]||0)+1;
  // Uitslag van de test tegen die van snel.js. Tijd op: de test stopt na 90 dagen, het kantoor laat een lopende challenge doorgaan.
  const goed=r.ok?s==='gehaald':/tijd/.test(r.why)?['loopt','wacht'].includes(s):loop.ronde.sluit==='kwijt'&&(poging===(plus?1:2)?s==='kwijt':s==='tijd');if(!goed)zeg('uitslag',{t0:new Date(r.t0).toISOString(),ok:r.ok,why:r.why,s,poging});loop=nieuw();return}log(...a)};
const nieuw=()=>({ronde:null,fases:0,nu:null,bal:100});
process.argv[2]=JSON.stringify({...(plus?{r:1.25,r2:1.25}:{r:1,r2:1,poging:{K:2,b:1.25}}),cap:4.5,ef:60,eg:.5,shCap:6.428571428571429,starts:183,wacht:2,idee:{max:2},dagbal:true,trace:true,years:jaren,...(oud?{oud:true,sw7:true}:{})});
loop=nieuw();require('../o2/p38.cjs');
console.log=log;log(JSON.stringify(T));for(const x of fout)log('FOUT',x);process.exitCode=T.verschil||T.starts!==183*jaren.length?1:0;
