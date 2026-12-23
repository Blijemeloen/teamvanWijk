// Ronde 106: de praktijk van het kantoor nagebootst. Elke afwijking van de test is een losse optie: p38 '{"prak":{...}}'.
// lot=10000      hele loten op een rekening van zoveel dollar (goud 1 ounce, BTC 0,01; te klein = geweigerd, zoals de EA); rond=.5 rondt af op het dichtstbijzijnde lot, nooit boven 0,90%; min=.25 neemt het kleinste lot als de test er minstens een kwart van wilde
// leer=true      het filter "Leren van trades": de code komt rechtstreeks uit de kantoorpagina
// nieuws=bestand geen instap van 30 min voor tot 15 min na groot dollarnieuws, half risico in de 4 uur ervoor (JSON met servertijden in ms); dicht:false of half:false zet een van de twee uit
// uit='avond'|'nacht'|'weekend'|'dagje'|'week'|'heropening' (eerste uur na de dagpauze van goud) kantoor of sessie staat dan stil; poll=5|15 kijkt maar elke zoveel minuten
// aan=[[7.5,23]] kantoor staat alleen in deze uren aan (Nederlandse tijd, ronde 121); klaar=1 laat de laatst berekende instap van een trend dan bij de broker staan, klaar=2 ook de bijkopen erboven
// azie02=true    mist het Azië-signaal op dagen waarop het instapmoment precies 02:00 UTC is (fout in het kantoor tot en met V27.45: het wachtte op een kwartiercandle die dan nog niet gesloten is)
// maxlot=1       invoer MaxLots van de EA (goud) bij een rekening van lot dollar; spMax=.15 de EA weigert als de spread meer dan 15% van de stopafstand is
// dstop=3        geen instap als het dagverlies plus het risico daaronder komt; capRem=true plafond x remfactor; eqb=true risico over vermogen
const fs=require('fs'),path=require('path');const HR=36e5,DAY=864e5,MIN=6e4,PAGINA=path.join(__dirname,'..','..','kantoor','Programma','Team-van-Wijk.html');
const {euDST}=require('./mkt.cjs'),{agg}=require('./mktX.cjs');
// Server = New York + 7 uur; Amerikaanse zomertijd.
function usDST(t){const y=new Date(t).getUTCFullYear(),n=(m,k)=>{const w=(7-new Date(Date.UTC(y,m,1)).getUTCDay())%7;return Date.UTC(y,m,1+w+7*(k-1),9)};return t>=n(2,2)&&t<n(10,1)}
const utc=t=>t-(usDST(t)?3:2)*HR,uurIn=t=>t%DAY/HR,DAGEN=['zondag','maandag','dinsdag','woensdag','donderdag','vrijdag','zaterdag'];
const nl=t=>{const u=utc(t);return u+(euDST(u)?2:1)*HR};// Nederlandse tijd
const sessie=t=>{const u=utc(t),ny=uurIn(t-7*HR),lo=uurIn(u+(euDST(u)?1:0)*HR),tk=uurIn(u+9*HR),L=lo>=8&&lo<17,N=ny>=8&&ny<17;return L&&N?'Londen + New York':L?'Londen':N?'New York':tk>=9&&tk<18?'Azië':'Buiten de sessies'};
let H=null;const knip=n=>{H??=fs.readFileSync(PAGINA,'utf8').replace(/\r/g,'');const i=H.indexOf('\nfunction '+n+'(');if(i<0)throw Error('niet in de pagina: '+n);return H.slice(i+1,H.indexOf('\n}\n',i)+2)};
const leer=()=>new Function('const tvwLearnDay=864e5,tvwLearnFeatures=["session","trend","news","day","side"],tvwLearnReset={},tvwTerminal=null,tvwLearnDate=()=>"",tvwR=()=>"",tvwLearnPhrase=new Proxy({},{get:()=>()=>""});let tvwLearning=[];'+
 ['tvwLearnRows','tvwLearnStats','tvwLearnPatterns','tvwLearnState','tvwLearnCheck'].map(knip).join('\n')+'\nreturn (rijen,markt,naam,ctx,t)=>{tvwLearning=rijen;return tvwLearnCheck(markt,naam,ctx,tvwLearnState(null,t))}')();
// D1-trend zoals het kantoor hem ziet: toppen en bodems in de laatste 50 afgesloten dagen.
function trends(B){const f=new Function(knip('tvwSwings')+'\nreturn bars=>{const p=tvwSwings(bars.slice(-50)),h=p.filter(x=>x.type==="high").slice(-2),l=p.filter(x=>x.type==="low").slice(-2);return h.length===2&&l.length===2&&h[0].price!==h[1].price&&l[0].price!==l[1].price&&Math.sign(h[1].price-h[0].price)===Math.sign(l[1].price-l[0].price)?Math.sign(h[1].price-h[0].price):0}')();
 const D=agg(B,DAY),m=new Map();for(let i=21;i<D.length;i++)m.set(D[i].t/DAY,f(D.slice(Math.max(0,i-50),i)));return d=>m.get(d)??0}
// Stilstand: true = het kantoor doet niets op dit moment (Nederlandse tijd).
const UIT={avond:l=>uurIn(l)>=19&&uurIn(l)<20,nacht:l=>uurIn(l)>=23||uurIn(l)<7.5,weekend:l=>{const d=new Date(l).getUTCDay(),u=uurIn(l);return d===6||d===0||(d===5&&u>=22)||(d===1&&u<8)},
 heropening:l=>uurIn(l)<1,dagje:l=>{const d=Math.floor(l/DAY),w=Math.floor((d+3)/7);return d%7===(w*2654435761>>>0)%7},week:l=>Math.floor((Math.floor(l/DAY)+3)/7)%4===3};
function maak(c,mk){const K={};if(c.uit){const L=[].concat(c.uit).map(n=>{if(!UIT[n])throw Error('uit '+n);return UIT[n]});K.uit=t=>{const l=nl(t+15*MIN);return L.some(f=>f(l))}}
 if(c.aan){if(c.uit||!c.aan.every(([a,b])=>a>=0&&a<b&&b<=24))throw Error('aan: vensters [van,tot] in uren, niet samen met uit');K.uit=t=>{const u=uurIn(nl(t+15*MIN));return !c.aan.some(([a,b])=>u>=a&&u<b)}}
 if(c.klaar&&!(K.uit&&[1,2].includes(c.klaar)))throw Error('klaar is 1 of 2 en vraagt aan of uit');
 if(c.nieuws){const N=JSON.parse(fs.readFileSync(c.nieuws,'utf8')),laatst=N.at(-1);// na het einde van de agenda: dezelfde weken van een of twee jaar eerder
  const vind=(t,a,b)=>{let s=t;while(s>laatst-DAY)s-=364*DAY;let lo=0,hi=N.length;while(lo<hi){const m=(lo+hi)>>1;if(N[m]<s+a)lo=m+1;else hi=m}return lo<N.length&&N[lo]<=s+b};
  if(c.dicht!==false)K.dicht=t=>vind(t,-15*MIN,30*MIN);if(c.half!==false)K.half=t=>vind(t,-15*MIN,4*HR)}
 if(c.leer){K.leer=leer();K.trend=Object.fromEntries(mk.map(m=>[m.name,trends(m.H)]))}
 if(c.poll){const vijf={};for(const m of mk){let B;if(m.name==='XAU')B=c.oud?agg(require('../oud/laad.cjs').csv('XAU_M5',0,9e15),5*MIN):require('./mt5.cjs').load('M5');
   else B=fs.readFileSync(process.env.TVW_FLOW+'/BTC_M5.csv','latin1').trim().split('\n').map(l=>{const x=l.split(','),u=+x[0];return {t:u+(usDST(u+2*HR)?3:2)*HR,c:+x[4]}});vijf[m.name]=new Map(B.map(b=>[b.t,b.c]))}
  // Koop op het eerste kijkmoment waarop de koers op of boven het niveau staat, maar hoogstens 1x ATR48 erboven (stop = 3x ATR48).
  K.poll=(m,b,od,s)=>{const L=od.dir>0,V=vijf[m.name],e=V.get(b.t+10*MIN),atr=Math.abs(od.px-od.sl)/3,st=c.poll>=15?[10]:[0,5,10];for(const q of st){let x=V.get(b.t+q*MIN);if(x==null)x=q===10?b.c:null;if(x==null)continue;if(e)x*=b.c/e;const p=L?x+s:x;if(L?p>=od.px&&p<=od.px+atr:p<=od.px&&p>=od.px-atr)return p*(1+od.dir*2e-5)}return null}}
 if(c.azie02){H??=fs.readFileSync(PAGINA,'utf8').replace(/\r/g,'');const F=new Function('const tvwFundTrend="",tvwFundBtc="";'+H.slice(H.indexOf('const tvwFundPlan={'),H.indexOf('// ---- Kantoorkant: lange goudhistorie'))+';return tvwFundRows')(),x=mk.find(m=>m.name==='XAU'),u=B=>B.map(b=>({...b,t:utc(b.t)}));
  K.mist=new Set(F(u(x.H),u(x.M)).filter(r=>r.s.tE===r.d*DAY+2*HR).map(r=>r.d))}
 const rem=b=>b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1,T={weg:0,half:0,n:0,klein:0,lot:0,dag:0};
 return {T,zet(o){Object.assign(o,{uit:K.uit,klaar:c.klaar,poll:K.poll,dstop:c.dstop,eqb:c.eqb,capF:c.capRem?rem:undefined});if(c.maxlot)o.maxU=c.maxlot*1e4/c.lot;if(c.spMax){o.spMax=c.spMax;o.breed=od=>{const k='breed'+od.tag;T[k]=(T[k]||0)+1}}if(c.lot)o.lot={acc:c.lot,XAU:1,BTC5:.01,rond:c.rond,min:c.min};if(!c.leer&&!c.nieuws&&!c.azie02)return o;
  const sz=o.sz;if(c.leer)o.book=[];o.sz=a=>{let f=sz(a);if(!f)return f;const {t}=a;if(K.mist&&a.tag==='A'&&K.mist.has(Math.floor(utc(t)/DAY)))return 0;let h=1;if(K.dicht?.(t))return 0;if(K.half?.(t))h=.5;
   if(K.leer){T.n++;const mk=a.tag==='B'?'BTC5':'XAU',d=Math.floor(t/DAY),tr=K.trend[mk](d),ctx={session:sessie(t),day:DAGEN[new Date(nl(t)).getUTCDay()],side:a.dir>0?'Koop':'Verkoop',news:h<1?'Nieuws in aantocht':'Geen nieuws in aantocht',trend:!tr?'D1 zonder trend':tr===a.dir?'Met de D1-trend':'Tegen de D1-trend'};
    for(const p of o.book)if(!p.r&&p.tc!=null){p.pnl=p.net+p.u*(p.close-p.e)*p.d;p.r=Math.round(p.pnl/p.plan*100)/100||.001;p.closedAt=p.tc+15*MIN}
    const rijen=o.book.filter(p=>p.r&&p.closedAt<=t).map(p=>({market:p.tag==='B'?'BTC/USD':'XAU/USD',strategy:p.tag,pnl:p.pnl,r:p.r,at:p.t,closedAt:p.closedAt,ctx:p.ctx}));
    const u=K.leer(rijen,a.tag==='B'?'BTC/USD':'XAU/USD',a.tag,ctx,t);if(u.block){T.weg++;return 0}if(u.factor<1)T.half++;f*=u.factor;o._ctx=ctx}
   return f*h};return o}}}
module.exports={maak,sessie,usDST,nl,UIT};
