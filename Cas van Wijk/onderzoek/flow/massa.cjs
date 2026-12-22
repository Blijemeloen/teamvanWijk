// Ronde 105 L: tegen de massa. Long/short-verhouding van gewone Binance-accounts (openbaar, per 5 minuten); z = afwijking van het gemiddelde over w uur, gedeeld door de spreiding over 30 dagen.
// Koop als de massa ongewoon short zit (z <= -thr), verkoop als hij ongewoon long zit. Uit als z door 0 gaat, na max uur, of op de stop.
// node flow/massa.cjs <BTC|ETH|...> <van> <tot> [uit.json | vast[:vertraging in minuten]] ; vast = alleen de vastgelegde regel (72 uur, 1,5, 3 ATR, z=0 of 24 uur); TVW_FLOW met <munt>_M5.csv en OI_<munt>.csv (flow/oi.py)
const fs=require('fs'),M=require('../scalp/motor.cjs'),{laad,us}=require('./flow.cjs'),{U}=require('../o2/stratG.cjs'),{euDST}=require('../o2/mkt.cjs'),{atrH}=require('../o2/stratH.cjs'),{agg}=require('../o2/mktX.cjs');const MIN5=3e5,HR=36e5,DAY=864e5;
function lees(n){const m=new Map();for(const l of fs.readFileSync(process.env.TVW_FLOW+'/OI_'+n+'.csv','latin1').split('\n')){if(l){const x=l.split(',');if(+x[2]>0)m.set(+x[0],Math.log(+x[2]))}}return m}
// L = log van de verhouding per 5 minuten (NaN = onbekend) -> z, alleen met waarden tot en met die balk
function zvan(L,uren){const w=uren*12,W=8640,N=L.length;let s=0,n1=0,q=0,q1=0,n2=0;const X=new Float64Array(N).fill(NaN),z=new Float64Array(N).fill(NaN);
 for(let i=0;i<N;i++){if(!isNaN(L[i])){s+=L[i];n1++}if(i>=w&&!isNaN(L[i-w])){s-=L[i-w];n1--}if(!isNaN(L[i])&&n1>=w/2)X[i]=L[i]-s/n1;
  if(!isNaN(X[i])){q+=X[i]*X[i];q1+=X[i];n2++}if(i>=W&&!isNaN(X[i-W])){q-=X[i-W]**2;q1-=X[i-W];n2--}if(!isNaN(X[i])&&n2>=2000)z[i]=X[i]/Math.sqrt(q/n2-(q1/n2)**2)}
 return z}
// stempel = einde van de 5 minuten: de waarde met stempel u+5 min is bekend op het slot van balk u. Hoogstens 30 minuten oud.
const vul=(N,f)=>{const L=new Float64Array(N);let v=null,oud=0;for(let i=0;i<N;i++){const x=f(i);if(x!=null){v=x;oud=0}else oud++;L[i]=oud<=6&&v!=null?v:NaN}return L};
const zreeks=(mk,n,uren)=>{const m=lees(n);return zvan(vul(mk.B.length,i=>m.get(mk.B[i].u+MIN5)),uren)};
// zelfde z op een vast rooster van 5 minuten, opvraagbaar op UTC-tijd (stand bekend op dat moment)
function zkaart(n,uren){const m=lees(n),k=[...m.keys()],a=Math.min(k[0],k.at(-1)),N=Math.round((k.at(-1)-a)/MIN5)+1,z=zvan(vul(N,i=>m.get(a+i*MIN5)),uren);return t=>{const i=Math.floor((t-a)/MIN5);return i>=0&&i<N?z[i]:NaN}}
// Onderdeel voor de pakketmotor (o2/engP.cjs): beslist op het slot van elk uur. klok 'ny' = server is New York + 7 uur (MT5, nagemeten), 'eu' = EU-zomertijd (o2/mkt.cjs bin).
function deel({n='BTC',w=72,thr=1.5,stop=3,max=24,kant=0,klok='ny'}={}){const tag='L'+n,zt=zkaart(n,w),utc=t=>klok==='ny'?U(t):t-(euDST(t-3*HR)?3:2)*HR;
 return {tag,init(B){return {a:atrH(B,48),z:B.map(b=>zt(utc(b.t+HR)))}},
 orders(B,i,c,q){const z=c.z[i],a=c.a[i];if(isNaN(z)||!(a>0)||q.pos.some(p=>p.tag===tag))return [];const d=z<=-thr?1:z>=thr?-1:0;return !d||(kant&&d!==kant)?[]:[{dir:d,type:'mkt',sl:B[i].c-d*stop*a,tag}]},
 manage(){return null},exit(B,i,p,c){return p.tag===tag&&(p.d*c.z[i]>=0||B[i].t+HR-p.t>=max*HR)}}}
function signalen(mk,z,{thr,stop,max,uit,laat=0}){const B=mk.B,o=[];let vrij=0;if(laat){const y=new Float64Array(z.length).fill(NaN);for(let i=laat;i<z.length;i++)y[i]=z[i-laat];z=y}for(let i=1;i<B.length-1;i++){if(i<vrij||isNaN(z[i])||B[i].atr==null)continue;const d=z[i]<=-thr?1:z[i]>=thr?-1:0;if(!d||B[i+1].t-B[i].t>2*MIN5)continue;
  let e=i+max*12;if(uit)for(let k=i+1;k<=i+max*12&&k<B.length;k++)if(d*z[k]>=0){e=k;break}
  o.push({i:i+1,type:'mkt',d,sl:B[i].c-d*stop*B[i].atr,iEnd:e});vrij=e+1}return o}
// Markt voor de pakketmotor uit <munt>_M5.csv (flow/klines.py), servertijd New York + 7 uur; kosten zoals in ronde 95 (ETH zoals in o2/mkt.cjs).
const kas={};function markt(n){const m=()=>kas[n]??=agg(fs.readFileSync(process.env.TVW_FLOW+'/'+n+'_M5.csv','latin1').trim().split('\n').map(l=>{const x=l.split(',').map(Number);return {t:x[0]+us(x[0])*HR,o:x[1],h:x[2],l:x[3],c:x[4],v:x[5]}}).filter((b,i,a)=>!i||b.t>a[i-1].t),HR/4);
 return {H:()=>agg(m(),HR),M:m,sf:.0005,com:n==='ETH'?.00005:.0004,swL:.0006,swS:.0006}}
module.exports={zreeks,zkaart,signalen,deel,markt};
if(require.main===module){const [n,van,tot,uitf]=process.argv.slice(2),vast=/^vast/.test(uitf||''),laat=vast?(+uitf.split(':')[1]||0)/5:0,mk=laad(n),a=Date.UTC(+van,0,1),e=Date.UTC(+tot+1,0,1),ys=[];for(let y=+van;y<=+tot;y++)ys.push(y);const mid=(a+e)/2,R=[];
 const st=(h,x,y)=>M.stat(h.filter(q=>q.t>=x&&q.t<y));
 for(const w of vast?[72]:[24,72]){const z=zreeks(mk,n,w);for(const thr of vast?[1.5]:[1,1.5,2])for(const stop of vast?[3]:[1.5,3])for(const [max,uit] of vast?[[24,1]]:[[24,1],[8,0]]){const o=signalen(mk,z,{thr,stop,max,uit,laat}),r={};for(const c of ['nul','real','high','x3'])r[c]=M.run(mk,o,c).filter(q=>q.t>=a&&q.t<e);
  const bp=r.high.reduce((s,q)=>s+q.bp,0)/(r.high.length||1);R.push({n,w,thr,stop,max,uit,nul:st(r.nul,a,e),echt:st(r.real,a,e),high:st(r.high,a,e),x3:st(r.x3,a,e),bp,L:M.stat(r.high.filter(q=>q.d>0)).m,S:M.stat(r.high.filter(q=>q.d<0)).m,helft:[st(r.high,a,mid).m,st(r.high,mid,e).m],jaar:ys.map(y=>+M.stat(r.high,[y]).m.toFixed(3))})}}
 if(uitf&&!vast)fs.writeFileSync(uitf,JSON.stringify(R));console.log(n,van+'-'+tot,'varianten',R.length,'| winst hoog',R.filter(x=>x.high.m>0).length,'x3',R.filter(x=>x.x3.m>0).length,'| t>=3, helften en x3 positief',R.filter(x=>x.high.t>=3&&x.x3.m>0&&x.helft.every(v=>v>0)).length);
 for(const x of R)console.log(`  w${x.w} z${x.thr} stop${x.stop} ${x.uit?'tot z=0, max '+x.max+'u':'vast '+x.max+'u'}`.padEnd(36),'n',String(x.high.n).padStart(4),'zonder',x.nul.m.toFixed(3),'echt',x.echt.m.toFixed(3),'hoog',x.high.m.toFixed(3),'t',x.high.t.toFixed(2),`(${x.bp.toFixed(0)}bp)`,'x3',x.x3.m.toFixed(3),'koop/verkoop',x.L.toFixed(3)+'/'+x.S.toFixed(3),'helften',x.helft.map(v=>v.toFixed(3)).join('/'),'jaar',x.jaar.join('/'))}
