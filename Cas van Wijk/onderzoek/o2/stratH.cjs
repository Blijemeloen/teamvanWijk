let STEP=36e5;
const HR=36e5,DAY=864e5;const hr=t=>new Date(t).getUTCHours();
function atrH(B,n){const a=new Float64Array(B.length);let s=0;const tr=i=>i?Math.max(B[i].h-B[i].l,Math.abs(B[i].h-B[i-1].c),Math.abs(B[i].l-B[i-1].c)):B[i].h-B[i].l;for(let i=0;i<B.length;i++){s+=tr(i);if(i>=n)s-=tr(i-n);a[i]=i>=n-1?s/n:NaN}return a}
// dagkaart uit uurbalken (servertijd-dag), D1-slot per dag en EMA
function daily(B){const d=[],idx=new Int32Array(B.length);let cur=-1;for(let i=0;i<B.length;i++){const k=Math.floor(B[i].t/DAY);if(k!==cur){cur=k;d.push({k,o:B[i].o,h:B[i].h,l:B[i].l,c:B[i].c})}const x=d.at(-1);x.h=Math.max(x.h,B[i].h);x.l=Math.min(x.l,B[i].l);x.c=B[i].c;idx[i]=d.length-1}return {d,idx}}
const emaArr=(v,n)=>{const k=2/(n+1);let e=v[0];return v.map(x=>e=e+k*(x-e))};
// Sessie-uitbraak: range [a,b) uur, instap via stop-order in [b,c), stop sk×ATR48 vanaf instap, doel rr R, trend = slot gisteren t.o.v. EMA(tf) op D1 (0 = beide richtingen), sluiten op uur x (servertijd) indien gezet
function sess(p){return {init(B){const a=atrH(B,48),D=daily(B),e=p.tf?emaArr(D.d.map(x=>x.c),p.tf):null;return {a,D,e,rng:new Map()}},
 orders(B,i,c,acct){const out=[];if(i<60)return out;const t=B[i].t,h=hr(t),k=Math.floor(t/DAY),key=k+':'+p.a;
  // range bijhouden
  if(h>=p.a&&h<p.b){let r=c.rng.get(key);if(!r){r={h:-1e9,l:1e9,used:0};c.rng.set(key,r)}r.h=Math.max(r.h,B[i].h);r.l=Math.min(r.l,B[i].l);r.n=(r.n||0)+1;return out}
  const nh=hr(t+STEP);if(!(nh>=p.b&&nh<p.c))return out;const r=c.rng.get(key);if(!r||r.used||r.n<p.b-p.a-1)return out;
  const mine=acct.pos.filter(x=>x.tag===p.tag);if(mine.length)return out;const a=c.a[i];if(!(a>0))return out;
  let dir=0;if(p.tf){const di=c.D.idx[i]-1;if(di<1)return out;dir=c.D.d[di].c>c.e[di]?1:-1}
  const mk=(d,px)=>({dir:d,type:'stop',px,sl:px-d*p.sk*a,tp:p.rr?px+d*p.rr*p.sk*a:undefined,tag:p.tag,x:{k}});
  if(dir>=0&&B[i].c<r.h)out.push(mk(1,r.h));if(dir<=0&&B[i].c>r.l)out.push(mk(-1,r.l));return out},
 manage(B,i,pos,c){return null},
 exit(B,i,pos,c){if(pos.tag!==p.tag)return false;if(p.x!=null&&hr(B[i].t+STEP)===p.x)return true;return false}}}
// meerdere deelstrategieën samen
function combo(list){return {init(B,o){return list.map(s=>s.init(B,o))},sub(M,j,c,acct){return list.flatMap((s,k)=>s.sub?(s.sub(M,j,c[k],acct)||[]):[])},orders(B,i,c,acct){return list.flatMap((s,j)=>s.orders(B,i,c[j],acct)||[])},
 manage(B,i,pos,c){let v=null;list.forEach((s,j)=>{if(s.manage&&pos.tag===s.tag){const n=s.manage(B,i,pos,c[j]);if(n!=null)v=n}});return v},
 exit(B,i,pos,c){return list.some((s,j)=>s.exit&&s.tag===pos.tag&&s.exit(B,i,pos,c[j]))}}}
module.exports={sess,combo,atrH,daily,emaArr,hr};
// F2: H1-Donchian trend met piramide. N uur-kanaal instap, X uur-kanaal uitstap (trailing), sk ATR-stop, U eenheden, step ATR tussen eenheden, tf D1-EMA trendfilter (0=uit)
function donH(p){return {tag:p.tag||'D',init(B){const a=atrH(B,p.an||48),D=daily(B),e=p.tf?emaArr(D.d.map(x=>x.c),p.tf):null;
  // voorberekende kanalen
  const n=B.length,hi=new Float64Array(n),lo=new Float64Array(n),xh=new Float64Array(n),xl=new Float64Array(n);
  const mono=(N,get,cmp,out)=>{const q=[];for(let i=0;i<n;i++){while(q.length&&cmp(get(B[q.at(-1)]),get(B[i])))q.pop();q.push(i);while(q[0]<=i-N)q.shift();out[i]=get(B[q[0]])}};
  mono(p.N,b=>b.h,(a,b)=>a<=b,hi);mono(p.N,b=>b.l,(a,b)=>a>=b,lo);mono(p.X,b=>b.h,(a,b)=>a<=b,xh);mono(p.X,b=>b.l,(a,b)=>a>=b,xl);return {a,D,e,hi,lo,xh,xl}},
 orders(B,i,c,acct){const a=c.a[i];if(!(a>0)||i<p.N+5)return [];const tag=this.tag;const mine=acct.pos.filter(x=>x.tag===tag);let dir=0;
  if(p.tf){const di=c.D.idx[i]-1;if(di<1)return [];dir=c.D.d[di].c>c.e[di]?1:-1}
  if(!mine.length){const o=[];if(dir>=0)o.push({dir:1,type:'stop',px:c.hi[i],sl:c.hi[i]-p.sk*a,tag});if(dir<=0&&p.both!==false)o.push({dir:-1,type:'stop',px:c.lo[i],sl:c.lo[i]+p.sk*a,tag});return o}
  if(mine.length<p.U){const d=mine[0].d,last=d>0?Math.max(...mine.map(x=>x.ent)):Math.min(...mine.map(x=>x.ent));const px=last+d*p.step*a;return [{dir:d,type:'stop',px,sl:px-d*p.sk*a,tag,bij:true}]}return []},
 manage(B,i,pos,c){return pos.d>0?c.xl[i]:c.xh[i]}}}
// F3: terugval-instap in trend: D1 trend (EMA tf), H1 RSI(2) < lo (long) koop bij slot, stop sk*ATR, doel rr*ATR of uitstap als RSI > hi
function rsiArr(B,n){const r=new Float64Array(B.length);let up=0,dn=0;for(let i=1;i<B.length;i++){const d=B[i].c-B[i-1].c;up=(up*(n-1)+Math.max(d,0))/n;dn=(dn*(n-1)+Math.max(-d,0))/n;r[i]=dn===0?100:100-100/(1+up/dn)}return r}
function mrH(p){return {tag:p.tag||'M',init(B){const a=atrH(B,48),D=daily(B),e=emaArr(D.d.map(x=>x.c),p.tf||50);return {a,D,e,r:rsiArr(B,p.rn||2)}},
 orders(B,i,c,acct){const a=c.a[i];if(!(a>0))return [];const tag=this.tag;if(acct.pos.some(x=>x.tag===tag))return [];const di=c.D.idx[i]-1;if(di<1)return [];const dir=c.D.d[di].c>c.e[di]?1:-1;
  if(dir>0&&c.r[i]<p.lo)return [{dir:1,type:'mkt',sl:B[i].c-p.sk*a,tp:B[i].c+p.tp*a,tag}];if(dir<0&&p.both&&c.r[i]>100-p.lo)return [{dir:-1,type:'mkt',sl:B[i].c+p.sk*a,tp:B[i].c-p.tp*a,tag}];return []},
 exit(B,i,pos,c){if(pos.tag!==this.tag)return false;return pos.d>0?c.r[i]>p.hi:c.r[i]<100-p.hi}}}
module.exports.donH=donH;module.exports.mrH=mrH;module.exports.rsiArr=rsiArr;
// F2b: donH met filters: efficiëntieratio (ER over n uur > thr) en instap-uren [h0,h1)
function donF(p){const base=donH(p);return {...base,tag:p.tag||'D',init(B){const c=base.init(B);const n=p.ern||48,er=new Float64Array(B.length);let vol=0;
  for(let i=1;i<B.length;i++){vol+=Math.abs(B[i].c-B[i-1].c);if(i>n)vol-=Math.abs(B[i-n].c-B[i-n-1].c);if(i>n)er[i]=Math.abs(B[i].c-B[i-n].c)/(vol||1)}c.er=er;return c},
 orders(B,i,c,acct){const hasPos=acct.pos.some(x=>x.tag===this.tag);if(!hasPos){if(p.thr&&c.er[i]<p.thr)return [];if(p.h0!=null){const h=hr(B[i].t+STEP);if(h<p.h0||h>=p.h1)return []}}return base.orders.call(this,B,i,c,acct)}}}
module.exports.donF=donF;
// F2c: donH-variant met chandelier-uitstap (hoogste slot sinds instap − m×ATR) i.p.v. kanaal, optioneel doel tpR (R)
function donC(p){const base=donH(p);return {...base,tag:p.tag||'C',
 orders(B,i,c,acct){return (base.orders.call(this,B,i,c,acct)||[]).map(o=>p.tpR?{...o,tp:o.px+o.dir*p.tpR*Math.abs(o.px-o.sl)}:o)},
 manage(B,i,pos,c){const a=c.a[i];if(p.m){pos.x.best=pos.d>0?Math.max(pos.x.best??pos.e,B[i].c):Math.min(pos.x.best??pos.e,B[i].c);const ch=pos.x.best-pos.d*p.m*a;return p.useX?(pos.d>0?Math.max(ch,c.xl[i]):Math.min(ch,c.xh[i])):ch}return pos.d>0?c.xl[i]:c.xh[i]}}}
module.exports.donC=donC;
// F6: uitbraak 'faden': limietorder tegen de range-grens in (verkoop boven Azië-high + e×ATR), stop sk×ATR, doel terug naar het midden (tpR R)
function fade(p){return {tag:p.tag||'F',init(B){return {a:atrH(B,48),rng:new Map()}},
 orders(B,i,c,acct){if(i<60)return [];const t=B[i].t,h=hr(t),k=Math.floor(t/DAY);if(h>=p.a&&h<p.b){let r=c.rng.get(k);if(!r){r={h:-1e9,l:1e9};c.rng.set(k,r)}r.h=Math.max(r.h,B[i].h);r.l=Math.min(r.l,B[i].l);return []}
  const nh=hr(t+STEP);if(!(nh>=p.b&&nh<p.c))return [];const r=c.rng.get(k);if(!r)return [];if(acct.pos.some(x=>x.tag===this.tag))return [];const a=c.a[i];if(!(a>0))return [];
  const up=r.h+p.e*a,dn=r.l-p.e*a,o=[];if(B[i].c<up)o.push({dir:-1,type:'limit',px:up,sl:up+p.sk*a,tp:up-p.tpR*p.sk*a,tag:this.tag});if(B[i].c>dn)o.push({dir:1,type:'limit',px:dn,sl:dn-p.sk*a,tp:dn+p.tpR*p.sk*a,tag:this.tag});return o},
 exit(B,i,pos,c){return pos.tag===this.tag&&hr(B[i].t+STEP)===p.x}}}
module.exports.fade=fade;
// F7: fade van gisteren high/low (limietorders), stop sk×ATR, doel tpR R, sluit op uur x
function pdFade(p){return {tag:p.tag||'P',init(B){return {a:atrH(B,48),D:daily(B)}},
 orders(B,i,c,acct){if(i<60)return [];if(acct.pos.some(x=>x.tag===this.tag))return [];const nh=hr(B[i].t+STEP);if(nh<p.h0||nh>=p.h1)return [];const di=c.D.idx[i];if(di<1)return [];const y=c.D.d[di-1],a=c.a[i];if(!(a>0))return [];
  const today=c.D.d[di];if(today.h>y.h+p.e*a||today.l<y.l-p.e*a){}const up=y.h+p.e*a,dn=y.l-p.e*a,o=[];
  if(B[i].c<up&&today.h<up)o.push({dir:-1,type:'limit',px:up,sl:up+p.sk*a,tp:up-p.tpR*p.sk*a,tag:this.tag});if(B[i].c>dn&&today.l>dn)o.push({dir:1,type:'limit',px:dn,sl:dn-p.sk*a,tp:dn+p.tpR*p.sk*a,tag:this.tag});return o},
 exit(B,i,pos,c){return pos.tag===this.tag&&hr(B[i].t+STEP)===p.x}}}
module.exports.pdFade=pdFade;
// F8: valse uitbraak van de range [a,b): na een uur-high boven de range en een slot weer binnen -> verkoop markt (spiegelbeeld voor long). Stop boven het uitbraak-extreem + m×ATR, doel tpR R, sluit op uur x.
function fakeout(p){return {tag:p.tag||'V',init(B){return {a:atrH(B,48),rng:new Map()}},
 orders(B,i,c,acct){if(i<60)return [];const t=B[i].t,h=hr(t),k=Math.floor(t/DAY);if(h>=p.a&&h<p.b){let r=c.rng.get(k);if(!r){r={h:-1e9,l:1e9,xh:-1e9,xl:1e9,n:0};c.rng.set(k,r)}r.h=Math.max(r.h,B[i].h);r.l=Math.min(r.l,B[i].l);return []}
  const r=c.rng.get(k);if(!r||h>=p.c)return [];r.xh=Math.max(r.xh,B[i].h);r.xl=Math.min(r.xl,B[i].l);if(acct.pos.some(x=>x.tag===this.tag)||r.n>=(p.max||1))return [];const a=c.a[i];if(!(a>0))return [];
  if(r.xh>r.h+p.e*a&&B[i].c<r.h&&B[i].c>r.l){r.n++;r.xh=-1e9;const sl=Math.max(...[B[i].h,r.h])+p.m*a;const d=sl-B[i].c;return [{dir:-1,type:'mkt',sl,tp:B[i].c-p.tpR*d,tag:this.tag}]}
  if(r.xl<r.l-p.e*a&&B[i].c>r.l&&B[i].c<r.h){r.n++;r.xl=1e9;const sl=Math.min(B[i].l,r.l)-p.m*a;const d=B[i].c-sl;return [{dir:1,type:'mkt',sl,tp:B[i].c+p.tpR*d,tag:this.tag}]}return []},
 exit(B,i,pos,c){return pos.tag===this.tag&&hr(B[i].t+STEP)===p.x}}}
module.exports.fakeout=fakeout;
// F7 hersteld (zonder vooruitkijken): fade van gisteren high/low, lopend dag-high/low tot en met huidige bar
function pdFade2(p){return {tag:p.tag||'P',init(B){const a=atrH(B,48),D=daily(B);const rh=new Float64Array(B.length),rl=new Float64Array(B.length);let k=-1,h=0,l=0;for(let i=0;i<B.length;i++){const d=Math.floor(B[i].t/DAY);if(d!==k){k=d;h=B[i].h;l=B[i].l}else{h=Math.max(h,B[i].h);l=Math.min(l,B[i].l)}rh[i]=h;rl[i]=l}return {a,D,rh,rl}},
 orders(B,i,c,acct){if(i<60)return [];if(acct.pos.some(x=>x.tag===this.tag))return [];const nh=hr(B[i].t+STEP);if(nh<p.h0||nh>=p.h1)return [];const di=c.D.idx[i];if(di<1)return [];const y=c.D.d[di-1],a=c.a[i];if(!(a>0))return [];
  const up=y.h+p.e*a,dn=y.l-p.e*a,o=[];if(c.rh[i]<up)o.push({dir:-1,type:'limit',px:up,sl:up+p.sk*a,tp:up-p.tpR*p.sk*a,tag:this.tag});if(c.rl[i]>dn)o.push({dir:1,type:'limit',px:dn,sl:dn-p.sk*a,tp:dn+p.tpR*p.sk*a,tag:this.tag});return o},
 exit(B,i,pos,c){return pos.tag===this.tag&&hr(B[i].t+STEP)===p.x}}}
module.exports.pdFade2=pdFade2;
// F6b: Azië-fade met filters: tf = D1-EMA trend (alleen fade-kant in trendrichting: long-limiet onder range in uptrend, short-limiet boven range in downtrend; 'both' als tf=0),
// wmin/wmax: range-breedte in ATR48-eenheden, dow: weekdagen uitsluiten (array), lay: tweede limiet op e2 (zelfde stop)
function fadeF(p){return {tag:p.tag||"F",init(B){const a=atrH(B,p.an||48),D=daily(B),e=p.tf?emaArr(D.d.map(x=>x.c),p.tf):null;return {a,D,e,rng:new Map()}},
 orders(B,i,c,acct){if(i<60)return [];const t=B[i].t,h=hr(t),k=Math.floor(t/DAY);if(h>=p.a&&h<p.b){let r=c.rng.get(k);if(!r){r={h:-1e9,l:1e9};c.rng.set(k,r)}r.h=Math.max(r.h,B[i].h);r.l=Math.min(r.l,B[i].l);return []}
  const nh=hr(t+STEP);if(!(nh>=p.b&&nh<p.c))return [];const r=c.rng.get(k);if(!r)return [];const a=c.a[i];if(!(a>0))return [];
  if(p.dow&&p.dow.includes(new Date(t).getUTCDay()))return [];const w=(r.h-r.l)/a;if(p.wmin&&w<p.wmin)return [];if(p.wmax&&w>p.wmax)return [];
  let dir=0;if(p.tf){const di=c.D.idx[i]-1;if(di<1)return [];dir=c.D.d[di].c>c.e[di]?1:-1}
  const mine=acct.pos.filter(x=>x.tag===this.tag);const o=[];const maxN=p.lay?2:1;if(mine.length>=maxN)return [];
  const add=(d,e)=>{const px=d<0?r.h+e*a:r.l-e*a;const sl=d<0?r.h+(p.e+p.sk)*a:r.l-(p.e+p.sk)*a;const tp=px-d*p.tpR*p.sk*a*-1;return {dir:d,type:'limit',px,sl,tp:d>0?px+p.tpR*p.sk*a:px-p.tpR*p.sk*a,tag:this.tag}};
  const sides=[];if(dir>=0)sides.push(1);if(dir<=0)sides.push(-1);
  for(const d of sides){if(mine.some(x=>x.d!==d))continue;const n=mine.filter(x=>x.d===d).length;const e=n===0?p.e:p.e2;if(e==null)continue;const od=add(d,e);if(d>0&&B[i].c>od.px||d<0&&B[i].c<od.px)o.push(od)}return o},
 exit(B,i,pos,c){return pos.tag===this.tag&&hr(B[i].t+STEP)===p.x}}}
module.exports.fadeF=fadeF;
module.exports.setStep=ms=>{STEP=ms};
