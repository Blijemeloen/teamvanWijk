// Ronde 105: orderflow sniping, losse regels A t/m G. node flow/flow.cjs <markt> kies|toets [uit.json]. Balken uit flow/trades.c of flow/goudticks.py via TVW_FLOW.
// QQQ = Nasdaq-contract op Binance (echte koper/verkoper, vanaf april 2026). NQ = Nasdaq-future, delta geschat uit minuten (flow/nqbalken.py), kosten van de US100-CFD. markt: BTC, ETH (Binance futures, echte koper/verkoper), XAUP (Binance XAUUSDT, echt), XAUQ (goudticks, orderflow uit quotes ofi) en XAUT (zelfde, ticks op min neer).
const fs=require('fs'),M=require('../scalp/motor.cjs'),{euDST}=require('../o2/mkt.cjs'),{U}=require('../o2/stratG.cjs');const HR=36e5,DAY=864e5,MIN5=3e5,DIR=()=>process.env.TVW_FLOW+'/';
const SRC={BTC:['BTC_M5.csv','BTC5',.0003,.00005],ETH:['ETH_M5.csv','BTC5',.0005,.00005],XAUP:['XAUUSDT_M5.csv','XAU',.00004,.00003],XAUQ:['XAU_ticks_M5.csv','XAU',.00004,.00003],XAUT:['XAU_ticks_M5.csv','XAU',.00004,.00003],NQ:['NQ_M5.csv','US100',.0001,0],QQQ:['QQQUSDT_M5.csv','US100',.0001,0]};
// klok: crypto zoals o2/mkt.cjs (EU-zomertijd); goud en Nasdaq New York + 7 uur (nagemeten op MT5)
const us=t=>(t+3*HR)-U(t+3*HR)===3*HR?3:2;
// andere munten (flow/klines.py): spread 5 bp en FTMO-commissie zoals in ronde 95
function laad(n){const [f,mk,sf,com]=SRC[n]||[n+'_M5.csv','BTC5',.0005,.0004],q=n==='XAUQ'||n==='XAUT',B=[];
 for(const l of fs.readFileSync(DIR()+f,'latin1').split('\n')){if(!l)continue;const x=l.split(',').map(Number),t=x[0]+(sf>=.0003?(euDST(x[0])?3:2):us(x[0]))*HR,b={t,u:x[0],o:x[1],h:x[2],l:x[3],c:x[4],s:sf*x[4],len:5};if(B.length&&t<=B.at(-1).t)continue;
  if(q){b.v=x[5];b.d=n==='XAUQ'?x[7]:x[8]}else{b.v=x[5];b.d=2*x[6]-x[5];if(x.length>8)b.g1=x[9]-x[10],b.g2=x[11]-x[12],b.mb=x[15],b.ms=x[16]}B.push(b)}
 // Goud-perp loopt ook in het weekend; daar is geen MT5-goud: alleen balken op handelsdagen tussen 01:00 en 23:55 servertijd.
 if(n==='XAUP'||n==='QQQ')for(let i=B.length-1;i>=0;i--){const w=new Date(B[i].t).getUTCDay(),u=B[i].t%DAY;if(w%6===0||u<HR)B.splice(i,1)}
 // open posities (alleen crypto): verandering over het laatste uur, bekend op het slot van de balk
 const oi=DIR()+'OI_'+n+'.csv';if(sf>=.0003&&fs.existsSync(oi)){const m=new Map();for(const l of fs.readFileSync(oi,'latin1').split('\n')){if(l){const x=l.split(',');m.set(+x[0],+x[1])}}for(const l of B){const a=m.get(l.u+MIN5)??m.get(l.u),b=m.get(l.u-11*MIN5);if(a&&b)l.doi=a/b-1}}
 klaar(B);return {n:mk,label:n,B,com,echt:!q&&n!=='NQ'}}
// z-waarden over de vorige 288 balken, ATR over 48 volle uren, dag- en weekgrenzen
function klaar(B){const z=(k,uit)=>{let s=0,q=0;const w=288;for(let i=0;i<B.length;i++){const x=B[i][k]||0;if(i>=w){const m=s/w,sd=Math.sqrt(Math.max(q/w-m*m,0));B[i][uit]=sd>0?(x-m)/sd:0;B[i][uit+'s']=sd;const y=B[i-w][k]||0;s-=y;q-=y*y}else{B[i][uit]=0;B[i][uit+'s']=0}s+=x;q+=x*x}};z('d','z');if(B[0].g1!=null){z('g1','zg1');z('g2','zg2')}
 const TR=[];let u=-1,h=0,l=0,c=B[0].o,vs=0;let hh=B[0].h,ll=B[0].l,cc=B[0].c;const vq=[];let som=0,D=null,pd=null,W=null,pw=null;
 for(let i=0;i<B.length;i++){const b=B[i],k=Math.floor(b.t/HR);if(k!==u){if(u>=0){TR.push(Math.max(hh,c)-Math.min(ll,c));som+=TR.at(-1);if(TR.length>48)som-=TR[TR.length-49];c=cc}u=k;hh=b.h;ll=b.l}else{hh=Math.max(hh,b.h);ll=Math.min(ll,b.l)}cc=b.c;b.atr=TR.length>=48?som/48:null;
  const d=Math.floor(b.t/DAY),w=Math.floor((d+3)/7);if(!D||D.d!==d){if(D)pd=D;D={d,h:b.h,l:b.l}}else{D.h=Math.max(D.h,b.h);D.l=Math.min(D.l,b.l)}if(!W||W.w!==w){if(W)pw=W;W={w,h:b.h,l:b.l}}else{W.h=Math.max(W.h,b.h);W.l=Math.min(W.l,b.l)}
  b.pdh=pd?.h;b.pdl=pd?.l;b.pwh=pw?.h;b.pwl=pw?.l;vq.push(b.v);vs+=b.v;if(vq.length>288)vs-=vq[vq.length-289];b.vm=vs/Math.min(vq.length,288)}
 // hoogste/laagste van de vorige n balken (zonder deze)
 const ex=(n,kh,kl)=>{const H=[],L=[];for(let i=0;i<B.length;i++){while(H.length&&H[0]<i-n)H.shift();while(L.length&&L[0]<i-n)L.shift();B[i][kh]=i>=n?B[H[0]].h:null;B[i][kl]=i>=n?B[L[0]].l:null;while(H.length&&B[H.at(-1)].h<=B[i].h)H.pop();H.push(i);while(L.length&&B[L.at(-1)].l>=B[i].l)L.pop();L.push(i)}};ex(288,'h24','l24');ex(1152,'h96','l96');
 let tr=0;for(const b of B){if(b.h96!=null){if(b.c>b.h96)tr=1;else if(b.c<b.l96)tr=-1}b.trend=tr}}
const mm=(B,a,z,d)=>{let x=d>0?1e15:-1e15;for(let i=a;i<=z;i++)x=d>0?Math.min(x,B[i].l):Math.max(x,B[i].h);return x};
// signaal: {i (balk waarop het bekend is), d, uit (uiterste voor de stop)}
const REG={
 A(mk,{niv,v}){const B=mk.B,S=[];for(const d of [1,-1]){const N=b=>niv==='dag'?(d>0?b.pdl:b.pdh):niv==='24u'?(d>0?b.l24:b.h24):(d>0?b.pwl:b.pwh);let st=null,rust=0;
   for(let i=300;i<B.length;i++){const b=B[i];if(b.atr==null)continue;const L=st?st.L:N(b);if(L==null)continue;const door=d>0?b.l<L:b.h>L;
    if(!st){if(i<rust||!door||(d>0?B[i-1].c<L:B[i-1].c>L))continue;st={L,i,z:1e9,som:0}}
    st.z=Math.min(st.z,d*b.z);const terug=d>0?b.c>st.L:b.c<st.L,e=mm(B,st.i,i,d);if(Math.abs(e-st.L)>b.atr||i-st.i>6){st=null;rust=i+12;continue}
    if(terug){const flip=d*b.z>0,agr=st.z<=-2;if(v===0||(v===1&&flip)||(v===2&&agr&&(flip||i===st.i)))S.push({i,d,uit:e});st=null;rust=i+12}else st.som+=d*b.d}}return S},
 B(mk,{n,plek}){const B=mk.B,S=[];let rust=0;for(let i=300;i<B.length;i++){const b=B[i];if(b.atr==null||i<rust)continue;let s=0;for(let k=i-n+1;k<=i;k++)s+=B[k].d;const z=b.zs?s/(b.zs*Math.sqrt(n)):0;if(Math.abs(z)<2.5)continue;const g=Math.sign(z),mv=g*(b.c-B[i-n+1].o);if(mv>.03*b.atr*Math.sqrt(n))continue;
   if(plek){const dd=g>0?b.h24-b.h:b.l-b.l24;if(!(dd<.25*b.atr))continue}S.push({i,d:-g,uit:mm(B,i-n+1,i,-g)});rust=i+6}return S},
 C(mk,{k,v}){const B=mk.B,S=[];for(const d of [1,-1]){let st=null,rust=0;for(let i=300;i<B.length;i++){const b=B[i];if(b.atr==null)continue;if(!st&&i>=rust){let vol=0;for(let j=i-11;j<=i;j++)vol+=B[j].v;const w=d*(B[i-11].o-b.c);if(w>=k*b.atr&&vol>=36*(B[i-12].vm||1e15))st={a:i-11,i}}
    if(st){if(i-st.i>12){st=null;rust=i+12;continue}if(b.doi!=null)st.oi=Math.min(st.oi??0,b.doi);const om=d*(b.c-b.o)>0&&(v===0||d*b.z>=1)&&(v<2||st.oi<=-.01);if(om&&i>st.i){S.push({i,d,uit:mm(B,st.a,i,d)});st=null;rust=i+12}}}}return S},
 D(mk,{k,v}){const B=mk.B,S=[];let rust=0;for(let i=1200;i<B.length;i++){const b=B[i],d=b.trend;if(b.atr==null||!d||i<rust)continue;const top=d>0?b.h24:b.l24;if(!(d*(top-b.c)>=k*b.atr))continue;const om=v===0?d*(b.c-(d>0?B[i-1].h:B[i-1].l))>0:d*b.z>=2&&d*(b.c-b.o)>0;if(om){S.push({i,d,uit:mm(B,i-11,i,d)});rust=i+12}}return S},
 E(mk,{v}){const B=mk.B,S=[];let rust=0;for(let i=300;i<B.length;i++){const b=B[i];if(b.atr==null||i<rust)continue;const d=b.c>b.h24?1:b.c<b.l24?-1:0;if(!d)continue;rust=i+12;if(v===0||(v===1&&d*b.z>=2)||(v===2&&d*b.z<0))S.push({i,d,uit:mm(B,i-11,i,d)})}return S},
 F(mk,{n,kant}){const B=mk.B,S=[];let rust=0;for(let i=300;i<B.length;i++){const b=B[i];if(b.atr==null||i<rust)continue;const g=b.mb>=n&&b.ms<n?1:b.ms>=n&&b.mb<n?-1:0;if(!g)continue;const d=g*kant;S.push({i,d,uit:mm(B,i,i,d)});rust=i+6}return S},
 G(mk,{wie,kant}){const B=mk.B,S=[];let rust=0;for(let i=300;i<B.length;i++){const b=B[i],z=b[wie];if(b.atr==null||i<rust||!(Math.abs(z)>=2.5))continue;const d=Math.sign(z)*kant;S.push({i,d,uit:mm(B,i,i,d)});rust=i+6}return S}};
function raster(mk){const u=[],q=(r,ps)=>{for(const p of ps)for(const R of [2,4])for(const [uur,ses] of mk.n==='US100'?[[4,0],[24,0],[4,1],[24,1]]:[[4],[24]])u.push({r,...p,R,uur,...(ses!=null&&{ses})})};
 q('A',['dag','24u','week'].flatMap(niv=>[0,1,2].map(v=>({niv,v}))));q('B',[1,3].flatMap(n=>[0,1].map(plek=>({n,plek}))));q('C',[2,3].flatMap(k=>(mk.B.some(b=>b.doi!=null)?[0,1,2]:[0,1]).map(v=>({k,v}))));q('D',[1,2].flatMap(k=>[0,1].map(v=>({k,v}))));q('E',[0,1,2].map(v=>({v})));
 if(mk.echt){q('F',[3,4].flatMap(n=>[1,-1].map(kant=>({n,kant}))));q('G',['zg1','zg2'].flatMap(wie=>[1,-1].map(kant=>({wie,kant}))))}return u}
const orders=(mk,S,p)=>{const B=mk.B,o=[],um=i=>B[i].t%DAY/6e4;for(const s of S){const i=s.i+1;if(i>=B.length||B[i].t-B[s.i].t>2*MIN5)continue;let e=i+p.uur*12-1;if(p.ses){const m=um(i);if(m<990||m>=1260)continue;e=Math.min(e,i+Math.floor((1375-m)/5))}const a=B[s.i].atr;o.push({i,type:'mkt',d:s.d,sl:s.uit-s.d*.1*a,R:p.R,iEnd:e})}return o};
M.CM.nul=[0,0];// zonder spread, slip en commissie: zit er vóór kosten iets in?
module.exports={laad,klaar,REG,raster,orders,SRC,us};
if(require.main===module){const [n,wat,uit]=process.argv.slice(2),mk=laad(n),gd=n[0]==='X',nq=n==='NQ',K=wat==='kies'?[gd?Date.UTC(2021,4,1):nq?Date.UTC(2016,5,1):Date.UTC(2020,0,1),Date.UTC(2023,0,1)]:[Date.UTC(2023,0,1),Date.UTC(2027,0,1)],mid=wat==='kies'?(gd?Date.UTC(2022,2,1):nq?Date.UTC(2019,8,1):Date.UTC(2021,6,1)):Date.UTC(2025,0,1);
 const st=(h,a,b)=>M.stat(h.filter(x=>x.t>=a&&x.t<b)),cache=new Map(),Z=[];for(const p of raster(mk)){const {R,uur,ses,...q}=p,key=JSON.stringify(q);if(!cache.has(key))cache.set(key,REG[p.r](mk,p).filter(s=>mk.B[s.i].t>=K[0]&&mk.B[s.i].t<K[1]));const o=orders(mk,cache.get(key),p),r={};for(const c of ['nul','real','high','x3'])r[c]=M.run(mk,o,c);
  const ys=wat==='kies'?(gd?[2021,2022]:nq?[2016,2017,2018,2019,2020,2021,2022]:[2020,2021,2022]):[2023,2024,2025,2026];Z.push({n,p,nul:st(r.nul,...K),echt:st(r.real,...K),high:st(r.high,...K),x3:st(r.x3,...K),helft:[st(r.high,K[0],mid).m,st(r.high,mid,K[1]).m],jaar:ys.map(y=>+M.stat(r.high,[y]).m.toFixed(3))})}
 Z.sort((a,b)=>b.high.t-a.high.t);if(uit)fs.writeFileSync(uit,JSON.stringify(Z));const ok=Z.filter(z=>z.high.t>=3&&z.helft.every(v=>v>0)&&z.x3.m>0);
 console.log(n,wat,'balken',mk.B.length,new Date(mk.B[0].t).toISOString().slice(0,10),new Date(mk.B.at(-1).t).toISOString().slice(0,10),'| varianten',Z.length,'| winst echt',Z.filter(z=>z.echt.m>0).length,'hoog',Z.filter(z=>z.high.m>0).length,'x3',Z.filter(z=>z.x3.m>0).length,'| haalt de eis',ok.length);
 const nm=p=>{const {r,R,uur,ses,...q}=p;return r+' '+Object.values(q).join('/')+' '+R+'R '+uur+'u'+(ses?' NY':'')};for(const z of Z.slice(0,10))console.log(' ',nm(z.p).padEnd(20),'n',String(z.high.n).padStart(5),'echt',z.echt.m.toFixed(3),'hoog',z.high.m.toFixed(3),'t',z.high.t.toFixed(2),'x3',z.x3.m.toFixed(3),'helften',z.helft.map(v=>v.toFixed(3)).join('/'),'jaar',z.jaar.join('/'),'wint',((z.high.win||0)*100).toFixed(0)+'%')}
