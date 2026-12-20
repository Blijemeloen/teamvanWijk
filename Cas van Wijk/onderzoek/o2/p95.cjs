// Ronde 77 (Claude): dip kopen op een index. H1: slot onder SMA(n) - k×stdev(n), D1-slot boven EMA(tf) (stijgende markt).
// Markt-order volgend uur, stop sk×ATR48, uit bij slot boven SMA(n) of na x uur. Eén positie tegelijk.
const {atrH,daily,emaArr}=require('./stratH.cjs');
function dip(p){const tag=p.tag||'DIP';return {tag,init(B){const n=p.n||20,a=atrH(B,48),D=daily(B),e=emaArr(D.d.map(x=>x.c),p.tf||50);
  const m=new Float64Array(B.length),sd=new Float64Array(B.length);let s=0,q=0;for(let i=0;i<B.length;i++){s+=B[i].c;q+=B[i].c*B[i].c;if(i>=n){s-=B[i-n].c;q-=B[i-n].c*B[i-n].c}m[i]=s/Math.min(i+1,n);sd[i]=Math.sqrt(Math.max(0,q/Math.min(i+1,n)-m[i]*m[i]))}return {a,D,e,m,sd}},
 orders(B,i,c,acct){if(i<60||acct.pos.some(x=>x.tag===tag))return [];const a=c.a[i];if(!(a>0))return [];const di=c.D.idx[i]-1;if(di<1||!(c.D.d[di].c>c.e[di]))return [];
  if(!(B[i].c<c.m[i]-(p.k||2)*c.sd[i]))return [];return [{dir:1,type:'mkt',sl:B[i].c-(p.sk||2)*a,tag}]},
 exit(B,i,pos,c){if(pos.tag!==tag)return false;return B[i].c>c.m[i]||B[i].t-pos.t>=(p.x||24)*36e5}}}
module.exports={dip};
