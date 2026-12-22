// Ronde 104: opening range breakout met filters. node scalp/orb.cjs <markt> kies|toets [uit.json]. Oude koersen via TVW_OUD (goud, BTC) en TVW_US100 (OANDA M5, servertijd).
// kies = 2007/2018 t/m 2022, toets = 2023-2026 (goud en BTC MT5, US100 futures).
const fs=require('fs'),M=require('./motor.cjs'),MIN=6e4,DAY=864e5;
const med=a=>{const s=[...a].sort((x,y)=>x-y);return s[s.length>>1]};
function oudeMarkt(n){const b=n==='XAU'?'XAU':'BTC5',pad=n==='XAU'?process.env.TVW_OUD+'/XAU_M5.csv':n==='BTC5'?process.env.TVW_OUD+'/BTC_M15.csv':process.env.TVW_US100;const sf={XAU:.00004,BTC5:.0003,US100:.0001}[n],com={XAU:.00003,BTC5:.00005,US100:0}[n],a=Date.UTC(n==='BTC5'?2017:2006,10,1),z=Date.UTC(2023,0,1);
 const B=[];for(const l of fs.readFileSync(pad,'latin1').split('\n')){if(!l)continue;const x=l.split(','),t=+x[0];if(t<a||t>=z)continue;B.push({t,o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5],s:sf*+x[4],len:n==='BTC5'?15:5})}
 const days=[];B.forEach((b,i)=>{const d=Math.floor(b.t/DAY);b.m=(b.t-d*DAY)/MIN;if(!days.length||days.at(-1).d!==d)days.push({d,i0:i,i1:i,o:b.o,h:b.h,l:b.l,c:b.c});const D=days.at(-1);D.i1=i;D.h=Math.max(D.h,b.h);D.l=Math.min(D.l,b.l);D.c=b.c});
 return {n,B,com,days:days.map(D=>({...D,wd:new Date(D.d*DAY).getUTCDay()}))}}
const at=(mk,D,m)=>{let i=D.i0;while(i<=D.i1&&mk.B[i].m<m)i++;return i<=D.i1?i:null};
// Opening in minuten servertijd (New York + 7 uur). Tokio 09:00 en Londen 08:00 schuiven met de zomertijd van New York mee; middernacht UTC = 02:00 of 03:00.
const nyZomer=t=>{const y=new Date(t).getUTCFullYear(),z=(m,n)=>{const w=new Date(Date.UTC(y,m,1)).getUTCDay();return Date.UTC(y,m,1+(7-w)%7+7*(n-1))};return t>=z(2,2)&&t<z(10,1)};
const euZomer=t=>{const y=new Date(t).getUTCFullYear(),l=m=>{const d=new Date(Date.UTC(y,m+1,0));return d.getTime()-d.getUTCDay()*DAY};return t>=l(2)&&t<l(9)};
const OPEN={NewYork:()=>990,COMEX:()=>920,Londen:t=>(euZomer(t)?420:480)+(nyZomer(t)?180:120),Tokio:t=>nyZomer(t)?180:120};OPEN.Middernacht=OPEN.Tokio;
function orb(mk,{op,n,R,filter,slot}){const o=[],W=[],V=[],B=mk.B,D=mk.days,eind=mk.n==='BTC5'?1425:1370;let ma=[];
 for(let q=0;q<D.length;q++){const X=D[q],vorig=ma.length>=20?(D[q-1].c>ma.slice(-20).reduce((a,b)=>a+b,0)/20?1:-1):0;if(X.wd%6!==0||mk.n==='BTC5')ma.push(X.c);
  if(X.wd%6===0&&mk.n!=='BTC5')continue;const m=OPEN[op](X.d*DAY),i=at(mk,X,m),j=at(mk,X,m+n),e=at(mk,X,eind)??X.i1;if(i==null||j==null||B[i].m!==m||B[j].m!==m+n||e<=j+1)continue;
  let h=-1e12,l=1e12,v=0;for(let k=i;k<j;k++){h=Math.max(h,B[k].h);l=Math.min(l,B[k].l);v+=B[k].v||0}const w=(h-l)/B[j-1].c,kaars=Math.sign(B[j-1].c-B[i].o),wm=W.length>=20?med(W.slice(-20)):null,vm=V.length>=20?med(V.slice(-20)):null;W.push(w);V.push(v);
  if(!(w>0)||wm==null)continue;if(filter==='volume'&&!(v>vm))continue;if(filter==='smal'&&!(w<wm))continue;
  const mag=d=>filter==='trend'?d===vorig:filter==='kaars'?d===kaars:true,laatst=Math.min(e-1,at(mk,X,m+n+180)??e-1),g='o'+X.d;
  if(!slot){for(const d of [1,-1])if(mag(d))o.push({g,i:j,until:laatst,type:'stop',d,px:d>0?h:l,sl:d>0?l:h,R,iEnd:e});continue}
  for(let k=j;k<laatst;k++){const d=B[k].c>h?1:B[k].c<l?-1:0;if(!d)continue;if(mag(d))o.push({i:k+1,type:'mkt',d,sl:d>0?l:h,R,iEnd:e});break}}
 return o}
const raster=n=>{const u=[];for(const op of n==='BTC5'?['Middernacht','Londen','NewYork']:n==='US100'?['NewYork','Londen']:['Tokio','Londen','COMEX','NewYork'])for(const r of n==='BTC5'?[15,30,60]:[5,15,30,60])for(const R of [1.5,3,undefined])for(const filter of ['geen','trend','volume','smal','kaars'])for(const slot of [0,1])u.push({op,n:r,R,filter,slot});return u};
module.exports={orb,raster,oudeMarkt};
if(require.main===module){const [n,wat,uit]=process.argv.slice(2),mk=wat==='kies'?oudeMarkt(n):M.market(n),ys=wat==='kies'?(n==='BTC5'?[2018,2019,2020,2021,2022]:Array.from({length:16},(_,i)=>2007+i)):[2023,2024,2025,2026],mid=ys.length>>1,H=[ys.slice(0,mid),ys.slice(mid)];const Z=[];
 for(const p of raster(n)){const o=orb(mk,p),h=M.run(mk,o,'high'),x=M.run(mk,o,'x3'),r=M.run(mk,o,'real');Z.push({n,...p,high:M.stat(h,ys),x3:M.stat(x,ys),echt:M.stat(r,ys),helft:H.map(y=>M.stat(h,y).m),jaar:ys.map(y=>+M.stat(h,[y]).m.toFixed(3))})}
 Z.sort((a,b)=>b.high.t-a.high.t);if(uit)fs.writeFileSync(uit,JSON.stringify(Z));const ok=Z.filter(z=>z.high.t>=3&&z.helft.every(v=>v>0)&&z.x3.m>0);
 console.log(n,wat,'varianten',Z.length,'| winst bij echte kosten',Z.filter(z=>z.echt.m>0).length,'| bij hoge kosten',Z.filter(z=>z.high.m>0).length,'| bij x3',Z.filter(z=>z.x3.m>0).length,'| t>=3 en alle eisen',ok.length,'| bereik',mk.B.length,new Date(mk.B[0].t).toISOString().slice(0,10),new Date(mk.B.at(-1).t).toISOString().slice(0,10));
 for(const z of Z.slice(0,8))console.log(' ',[z.op,z.n+'m',z.R?z.R+'R':'dag',z.filter,z.slot?'slot':'rand'].join(' ').padEnd(34),'n',z.high.n,'high',z.high.m.toFixed(3)+'R t',z.high.t.toFixed(2),'x3',z.x3.m.toFixed(3),'helften',z.helft.map(v=>v.toFixed(3)).join('/'),'wint',(z.high.win*100).toFixed(0)+'%',ys.length<6?z.jaar.join('/'):'')}
