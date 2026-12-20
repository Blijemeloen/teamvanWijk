// Ronde 8: nieuwe instaptypen. gate(): laat orders van een strategie alleen door als een regime-voorwaarde geldt.
const {atrH,daily,emaArr}=require('./stratH.cjs');
// vol-regime: ATR(a1)/ATR(a2) binnen [lo,hi]
function gate(S,p){return {tag:S.tag,init(B,o){const c=S.init(B,o);const f=atrH(B,p.a1||24),s=atrH(B,p.a2||480);
  let D=null,e=null;if(p.dm){D=daily(B);e=D.d.map((x,k)=>k>=p.dm?x.c/D.d[k-p.dm].c-1:0)}return {c,f,s,D,e}},
 orders(B,i,g,acct){const v=g.f[i]/g.s[i];if(!(v>=(p.lo??0)&&v<=(p.hi??9)))return [];let out=S.orders(B,i,g.c,acct)||[];
  if(p.dm){const di=g.D.idx[i]-1;if(di<p.dm)return [];const m=g.e[di];out=out.filter(o=>o.dir*m>(p.mt||0))}return out},
 manage(B,i,pos,g){return S.manage?S.manage(B,i,pos,g.c):null},exit(B,i,pos,g){return S.exit?S.exit(B,i,pos,g.c):false}}}
// squeeze-uitbraak: BB-breedte(20) laagste q-kwantiel van laatste L balken -> stop-orders op N-kanaal; trailing X-kanaal; stop sk ATR
function sqz(p){const tag=p.tag||'Q';return {tag,init(B){const n=B.length,a=atrH(B,48),w=new Float64Array(n),hi=new Float64Array(n),lo=new Float64Array(n),xh=new Float64Array(n),xl=new Float64Array(n);
  for(let i=19;i<n;i++){let s=0,q=0;for(let k=i-19;k<=i;k++){s+=B[k].c;q+=B[k].c*B[k].c}const m=s/20;w[i]=Math.sqrt(Math.max(0,q/20-m*m))/m}
  const mx=(N,i,f,g)=>{let v=f(B[i]);for(let k=Math.max(0,i-N+1);k<=i;k++)v=g(v,f(B[k]));return v};
  for(let i=0;i<n;i++){hi[i]=mx(p.N,i,b=>b.h,Math.max);lo[i]=mx(p.N,i,b=>b.l,Math.min);xh[i]=mx(p.X,i,b=>b.h,Math.max);xl[i]=mx(p.X,i,b=>b.l,Math.min)}
  const pr=new Float64Array(n);for(let i=p.L;i<n;i+=1){if(i%6){pr[i]=pr[i-1];continue}const arr=Array.from(w.subarray(i-p.L,i)).sort((x,y)=>x-y);pr[i]=arr[Math.floor(p.q*p.L)]}
  return {a,w,hi,lo,xh,xl,pr,armed:0}},
 orders(B,i,c,acct){if(i<p.L+5)return [];const a=c.a[i];if(!(a>0))return [];if(c.w[i]<=c.pr[i])c.armed=p.arm;else if(c.armed>0)c.armed--;
  if(acct.pos.some(x=>x.tag===tag)||c.armed<=0)return [];const out=[];
  const mk=(d,px)=>({dir:d,type:'stop',px,sl:px-d*p.sk*a,tag});if(p.both!==false||true){out.push(mk(1,c.hi[i]+.01));if(p.both!==false)out.push(mk(-1,c.lo[i]-.01))}return out},
 manage(B,i,pos,c){if(pos.tag!==tag)return null;return pos.d>0?c.xl[i]:c.xh[i]},exit(){return false}}}
module.exports={gate,sqz};
