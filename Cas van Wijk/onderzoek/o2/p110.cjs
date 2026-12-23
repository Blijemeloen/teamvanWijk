// Ronde 110 en 111: 1.3 zelf verbeteren bij FTMO-kosten. Via p38: az={...} (Azië), ruim en kort (trend met de stop op de uitstapgrens). Via o2/p110k.cjs, los onderdeel: snel (details van de snelle trend) en mand (goud tegen zes munten).
const {gptA}=require('./stratA.cjs'),{gpt,U}=require('./stratG.cjs'),{donH}=require('./stratH.cjs');const HR=36e5,DAY=864e5;
// az={na:N,bp:2.19}   zelfuitschakelaar: alleen handelen als de eigen keuzes van de laatste N signaaldagen na kosten (bp heen en terug) samen winst gaven
// az={met:'niet'|'wel'} nooit tegen een open goudtrend in, of alleen als de goudtrend open staat en dezelfde kant op
// az={fac:.25}         stop op 0,25 keer de gewone dagbeweging in plaats van 0,15; winstdoel, stopbeheer en de 1R-grens van fase 1 blijven in dollars gelijk
function azie(M,z){const k=z.fac?z.fac/.15:1,g=z.fac?{fac:z.fac,minS:2.5*k,rr:8/k,foreCap:1/k}:{};const S=gptA({M,N:120,thr:2,rrA:8/k,rrB:8/k,g});
 return {...S,init(B){const c=S.init(B);if(z.na)uitschakelaar(c,B,M,z);return c},
  orders(B,i,c,a){let o=S.orders.call(S,B,i,c,a)||[];if(!o.length)return o;if(z.na&&!c.aan.get(Math.floor((U(B[i].t)+HR-1)/DAY)))return [];
   const T=a.pos.some(p=>p.tag==='T');if(z.met==='niet')o=o.filter(x=>!(T&&x.dir<0));if(z.met==='wel')o=o.filter(x=>T&&x.dir>0);return o},
  manage(B,i,p,c){if(p.tag==='A'&&k!==1&&p.x.r0==null){p.x.r0=Math.abs(p.e-p.sl)/k;p.x.cl=[];p.x.pk=0}return S.manage.call(S,B,i,p,c)}}}
// Papieren resultaat van elke eigen keuze (zelfde rekenregel als de keuze mee/tegen in stratA: 20 cent spread al betaald), daarna de som over de laatste N afgelopen keuzes.
function uitschakelaar(c,B,M,z){const G=gpt({M}),gc={...c},idx=new Map(M.map((b,k)=>[b.t,k])),rij=[];c.aan=new Map();
 const sim=(mi,d,dist)=>{const e=M[mi].o+(d>0?.2:0);let sl=e-d*dist,R=0;for(let k=mi;k<M.length;k++){const b=M[k],uh=Math.floor(((U(b.t)+15*6e4)%DAY)/HR),adv=d>0?b.l:b.h+.2,fav=d>0?b.h:b.l+.2;
   if(d*(adv-sl)<=0)return {R:d*(sl-e)/dist,end:b.t};if(d*(fav-e)>=8*dist)return {R:8,end:b.t};R=d*(b.c-e)/dist;if(uh>=13&&R>=1)sl=d>0?Math.max(sl,e):Math.min(sl,e);if(uh>=17||U(b.t)-U(M[mi].t)>20*HR)return {R,end:b.t}}return {R,end:Infinity}};
 for(let i=0;i<B.length;i++){const o=G.orders.call(G,B,i,gc,{pos:[],target:5});if(!o.length)continue;const d=Math.floor((U(B[i].t)+HR-1)/DAY),s=c.sig.get(d),mi=s.tE!=null?idx.get(s.tE):null;if(mi==null)continue;
  const t=M[mi].t;let q=0,n=0;for(let j=rij.length-1;j>=0&&n<z.na;j--)if(rij[j].end<t){q+=rij[j].R;n++}c.aan.set(d,n>=z.na/2&&q>0);
  const kk=c.pick.get(d);if(!kk)continue;const dist=Math.abs(B[i].c-o[0].sl),r=sim(mi,kk*s.dir,dist);rij.push({R:r.R-(z.bp*1e-4*M[mi].o-.2)/dist,end:r.end})}}
// mand={doe,alle}: goud tegen zes munten (uurreeks t,h,l,c in TVW_MAND, gemaakt met mini/mand.py). doe: 'top' = mand in het bovenste kwart van zijn 48-uurs bereik, 'r24' | 'r48' | 'r120' = mand hoger dan zoveel uur terug,
// 'usd24' | 'usd48' | 'usd120' = dollar lager dan zoveel uur terug (controle: is het de mand of gewoon de dollar?), 'eigen' = instap als de mand boven zijn eigen hoogste punt van N uur sluit, uitstap onder zijn laagste van X uur. alle=false: alleen de eerste eenheid.
let MD=null;const mandH=()=>MD??=new Map(require('fs').readFileSync(process.env.TVW_MAND,'latin1').trim().split('\n').map(l=>{const x=l.split(',').map(Number);return [x[0],{h:x[1],l:x[2],c:x[3],usd:x[4]}]}));
function mand(S,z){const m=/^(r|usd)(\d+)$/.exec(z.doe),N=z.N||48,X=z.X||24;
 return {...S,init(B){const c=S.init(B),D=mandH(),n=B.length,V=new Array(n);let v=null;for(let i=0;i<n;i++){v=D.get(B[i].t)||v;V[i]=v}
   const ok=new Uint8Array(n),uit=new Uint8Array(n);for(let i=130;i<n;i++){if(!V[i]||!V[i-125]){ok[i]=m||z.doe==='top'?1:0;continue}if(m){const k=m[1]==='r'?'c':'usd',d=V[i][k]-V[i-m[2]][k];ok[i]=(k==='c'?d>0:d<0)?1:0;continue}
    let h=-1,l=1e9;for(let j=i-N;j<i;j++){h=Math.max(h,V[j].h);l=Math.min(l,V[j].l)}if(z.doe==='top'){h=Math.max(h,V[i].h);l=Math.min(l,V[i].l);ok[i]=V[i].c>=h-.25*(h-l)?1:0}else{ok[i]=V[i].c>h?1:0;let q=1e9;for(let j=i-X;j<i;j++)q=Math.min(q,V[j].l);uit[i]=V[i].c<q?1:0}}
   c.md={ok,uit};return c},
  orders(B,i,c,a){const mijn=a.pos.filter(p=>p.tag===this.tag);if(z.doe==='eigen'&&!mijn.length)return c.md.ok[i]&&c.a[i]>0?[{dir:1,type:'mkt',sl:B[i].c-3*c.a[i],tag:this.tag,...(z.w?{risk:z.w}:{})}]:[];
   const o=S.orders.call(this,B,i,c,a)||[];return z.doe==='eigen'||c.md.ok[i]||(!z.alle&&mijn.length)?o:[]},
  manage(B,i,p,c){return z.doe==='eigen'&&p.tag===this.tag?null:S.manage.call(this,B,i,p,c)},
  exit(B,i,p,c){return z.doe==='eigen'&&p.tag===this.tag&&!!c.md.uit[i]}}}
// Trend met ruimte: stop meteen op de uitstapgrens (laagste van X uur), minstens smin ATR ver; het risico wordt over die afstand gerekend. kort: gespiegeld, alleen verkopen.
function ruim(p){const S=donH({tf:0,both:!!p.kort,...p});return {...S,orders(B,i,c,a){return (S.orders.call(this,B,i,c,a)||[]).filter(o=>!p.kort||o.dir<0).map(o=>({...o,sl:o.dir>0?Math.min(c.xl[i],o.px-p.smin*c.a[i]):Math.max(c.xh[i],o.px+p.smin*c.a[i])}))}}}
// Losse details van de snelle trend (stop en eenheden zoals in 1.3). buf: instap zoveel ATR boven de top. be: stop naar de instapprijs na be keer het risico winst. na/nr: na 'na' uur eruit als de winst onder nr keer het risico staat.
// ch: meelopende stop zoveel ATR onder de hoogste koers sinds instap. smal/breed: alleen beginnen als het kanaal van N uur hoogstens/minstens zoveel ATR hoog is. niet=[van,tot]: niet beginnen in die uren (servertijd).
// rust: na een trade met verlies zoveel uur niet beginnen. tp: winstdoel van tp keer het risico op de 2e en 4e eenheid.
function snel(p,z){const S=donH({tf:0,both:false,...p});
 return {...S,init(B){const c=S.init(B);c.g={mijn:[],vrij:0};return c},
  orders(B,i,c,a){const o=S.orders.call(this,B,i,c,a)||[],G=c.g,mijn=a.pos.filter(q=>q.tag===this.tag),eerst=!mijn.length,nu=B[i].t+HR;
   if(z.rust){for(const q of G.mijn)if(q.tc!=null&&q.close<q.e)G.vrij=Math.max(G.vrij,q.tc+z.rust*HR);G.mijn=mijn}
   if(!o.length)return o;const at=c.a[i],h=new Date(nu).getUTCHours(),br=(c.hi[i]-c.lo[i])/at,n=z.niet;
   if(eerst&&((z.rust&&nu<G.vrij)||(z.smal&&br>z.smal)||(z.breed&&br<z.breed)||(n&&(n[0]<n[1]?h>=n[0]&&h<n[1]:h>=n[0]||h<n[1]))))return [];
   return o.map(x=>{const px=x.px+(eerst?(z.buf||0)*at:0);return {...x,px,sl:px-p.sk*at,...(z.tp&&mijn.length%2===1?{tp:px+z.tp*p.sk*at}:{})}})},
  manage(B,i,q,c){let s=S.manage.call(this,B,i,q,c);if(q.tag!==this.tag)return s;q.x.top=Math.max(q.x.top??q.e,B[i].h);if(z.be&&q.x.top>=q.e+z.be*q.d0)s=Math.max(s,q.e);if(z.ch)s=Math.max(s,q.x.top-z.ch*c.a[i]);return s},
  exit(B,i,q,c){if(!z.na||q.tag!==this.tag||q.x.na||B[i].t+HR-q.t<z.na*HR)return false;q.x.na=1;return B[i].c<q.e+(z.nr||0)*q.d0}}}
module.exports={azie,mand,ruim,snel};
