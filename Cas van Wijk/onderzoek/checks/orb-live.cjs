// Toets van de live stand van TVW-ORB (kantoor/Programma/orb-live.cjs): speelt elke minuut na zoals het kantoor die ziet, met een candlebestand
// dat tot een minuut oud is en een lopende candle. Vergelijkt met een los geschreven versie van de regels op de hele koersreeks.
// node checks/orb-live.cjs <van jjjj-mm-dd> <tot jjjj-mm-dd>
const A=require('assert/strict'),path=require('path'),{load}=require('../o2/mt5.cjs'),{U}=require('../o2/stratG.cjs'),P=path.join(__dirname,'../../kantoor/Programma/'),L=require(P+'orb-live.cjs'),O=require(P+'orb-motor.cjs');
const [van,tot]=process.argv.slice(2).map(x=>Date.parse(x+'T00:00:00Z')),MIN=6e4,M5=3e5,M15=9e5,DAG=864e5,B=load('M5').map(b=>({...b,t:U(b.t)})).filter(b=>b.t>=van-6*DAG&&b.t<tot+DAG);
// 1. Los geschreven regels: plaatselijke tijd via Intl, eerste twee kwartieren, daarna de eerste slotkoers buiten de range.
const ZONE={azie:['Asia/Tokyo',9,0,17,0],londen:['Europe/London',8,0,16,30],newyork:['America/New_York',8,0,17,0],beurs:['America/New_York',9,30,16,0]},M=[];
for(const b of B){const t=Math.floor(b.t/M15)*M15,k=M.at(-1);if(!k||k.t!==t)M.push({t,o:b.o,h:b.h,l:b.l,c:b.c});else{k.h=Math.max(k.h,b.h);k.l=Math.min(k.l,b.l);k.c=b.c}}
const om=new Map(M.map(k=>[k.t,k])),fmt=Object.fromEntries(Object.entries(ZONE).map(([i,z])=>[i,new Intl.DateTimeFormat('sv-SE',{timeZone:z[0],dateStyle:'short',timeStyle:'medium'})]));
const utc=(id,dag,u,m)=>{const wil=dag+(u*60+m)*MIN;let t=wil;for(let q=0;q<3;q++)t+=wil-Date.parse(fmt[id].format(t).replace(' ','T')+'Z');return t};
const REF=new Map();
for(let d=van-DAG;d<tot;d+=DAG){if([0,6].includes(new Date(d).getUTCDay()))continue;for(const [id,z] of Object.entries(ZONE)){const open=utc(id,d,z[1],z[2]),eind=utc(id,d,z[3],z[4]),a=om.get(open),b=om.get(open+M15),r={open,eind,hoog:null,laag:null,richting:0,signaal:0};
 if(a&&b){r.hoog=Math.max(a.h,b.h);r.laag=Math.min(a.l,b.l);for(let t=open+2*M15;t+M15<eind;t+=M15){const k=om.get(t);if(k&&(k.c>r.hoog||k.c<r.laag)){r.richting=k.c>r.hoog?1:-1;r.signaal=t+M15;break}}}REF.set(id+d,r)}}
// 2. Elke minuut: het bestand is op de hele minuut geschreven, het kantoor kijkt 37 seconden later.
let n=0,q0=0,uitbraken=0,lont=0,laat=0,erg=0,tijd=0;const stand=new Map(),gezien=new Map(),telt={};
for(let g=van;g<tot;g+=MIN){
 while(q0<B.length&&B[q0].t<=g)q0++;
 const K=[];for(let i=Math.max(0,q0-460);i<q0;i++){const b=B[i],t=Math.floor(b.t/M15)*M15,vol=b.t+M5<=g,x=vol?b:{o:b.o,h:b.o,l:b.o,c:b.o},k=K.at(-1);if(!k||k.t!==t)K.push({t,o:x.o,h:x.h,l:x.l,c:x.c,v:1});else{k.h=Math.max(k.h,x.h);k.l=Math.min(k.l,x.l);k.c=x.c}}
 const nu=g+37000,l=K.at(-1),s=performance.now(),x=L.live({nu,K:K.slice(-150),geschreven:g,q:{bid:l.c,ask:l.c+.25,time:g,digits:2,contract:100},rekening:{vermogen:10000,valuta:'USD'},instelling:{doel:{soort:'rr',waarde:1},risicoPct:.25}});tijd+=performance.now()-s;n++;
 for(const u of x.sessies){const sl=u.id+u.dag,r=REF.get(sl);if(!r)continue;const m='bij '+u.id+' '+new Date(nu).toISOString();A.equal(u.open,r.open,'open '+m);A.equal(u.eind,r.eind,'eind '+m);telt[u.status]=(telt[u.status]||0)+1;
  const mag=nu<r.open?['WACHTEN OP SESSIE']:nu>=r.eind?['SESSIE AFGEROND']:nu<r.open+2*M15?['RANGE OPBOUWEN','SESSIE AFGEROND']:['RANGE OPBOUWEN','WACHTEN OP BREAKOUT','BREAKOUT BEVESTIGD','SESSIE AFGEROND'];A.ok(mag.includes(u.status),u.status+' '+m);
  if(u.hoog!=null){A.ok(Math.abs(u.hoog-r.hoog)<1e-9&&Math.abs(u.laag-r.laag)<1e-9,'range verandert '+m);if(!stand.has(sl))stand.set(sl,nu)}
  if(u.richting){A.ok(r.richting===u.richting&&r.signaal===u.signaal,'uitbraak '+m+' '+JSON.stringify([u.richting,u.signaal,r]));A.ok(nu>=u.signaal);if(!gezien.has(sl)){gezien.set(sl,nu);uitbraken++;const d=nu-u.signaal;if(d>97000)laat++;erg=Math.max(erg,d)}
   A.ok(u.trade&&Math.sign(u.trade.instap-u.trade.stop)===u.richting,'stop aan de goede kant '+m);if(u.trade.lots)A.ok(u.trade.risico<=25+1e-6,'risico '+m)}
  else if(r.hoog!=null&&nu>=r.open+2*M15&&nu<r.eind&&(l.h>r.hoog||l.l<r.laag))lont++;
  A.ok(!u.actief||u.volgende>nu,'volgende opening '+m)}}
// 3. Risico in euro's: rekening in euro's, in dollars met de koers van EURUSD, en in een munt zonder wisselkoers.
{const g=[...REF.values()].find(r=>r.signaal>van&&r.eind-r.signaal>36e5).signaal+6e5,K=M.filter(k=>k.t<g).slice(-150),l=K.at(-1),kijk=(valuta,quotes)=>{const x=L.live({nu:g,K,geschreven:g,q:{bid:l.c,ask:l.c+.25,time:g,digits:2,contract:100},quotes,rekening:{vermogen:2e4,valuta},instelling:{doel:{soort:'rr',waarde:1},risicoPct:.5}});return [x,x.sessies.find(s=>s.trade?.lots)?.trade]};
 const [e,et]=kijk('EUR',{EURUSD:{bid:1.25}}),[u,ut]=kijk('USD',{EURUSD:{bid:1.25}}),[z,zt]=kijk('USD',{}),[p,pt]=kijk('GBP',{});
 A.equal(e.wissel,1);A.equal(et.euro,et.risico);A.equal(u.wissel,.8);A.ok(Math.abs(ut.euro-ut.risico*.8)<1e-9);for(const t of [et,ut]){const per=t.risico/t.lots;A.ok(t.risico<=100+1e-9&&(t.lots>=1||(t.lots+.01)*per>100),'grootste lot binnen het risico')}A.ok(Math.abs(ut.risico/ut.lots*.8-et.risico/et.lots)<1e-6&&et.lots>=ut.lots,'zelfde afstand, andere munt');A.equal(z.wissel,null);A.equal(zt.euro,null);A.ok(zt.risico>0);A.equal(p.contract,null);A.equal(pt,undefined)}
// 4. Elke uitbraak uit de losse versie moet ook gezien zijn.
let mist=0;for(const [k,r] of REF)if(r.signaal&&r.signaal>=van&&r.signaal<tot-MIN*3&&r.eind-r.signaal>12e4&&!gezien.has(k)){mist++;console.log('gemist',k,new Date(r.signaal).toISOString())}
A.equal(mist,0);A.ok(uitbraken>10);console.log(process.argv.slice(2).join(' tot '),'·',n,'minuten,',uitbraken,'uitbraken gelijk, later dan 97 s gezien:',laat,'(langst',Math.round(erg/1000)+' s), minuten met alleen een lont buiten de range:',lont,'·',(tijd/n).toFixed(2)+' ms per keer',JSON.stringify(telt));
