const atr=(B,n)=>{const a=new Array(B.length).fill(null);let s=0;for(let i=1;i<B.length;i++){const tr=Math.max(B[i].h-B[i].l,Math.abs(B[i].h-B[i-1].c),Math.abs(B[i].l-B[i-1].c));s+=tr;if(i>n)s-=Math.max(B[i-n].h-B[i-n].l,Math.abs(B[i-n].h-B[i-n-1].c),Math.abs(B[i-n].l-B[i-n-1].c));if(i>=n)a[i]=s/n}return a};
const ema=(B,n)=>{const a=[];let e=B[0].c,k=2/(n+1);for(const b of B){e=b.c*k+e*(1-k);a.push(e)}return a};
const hh=(B,i,n)=>{let m=-1e9;for(let j=i-n+1;j<=i;j++)m=Math.max(m,B[j].h);return m},ll=(B,i,n)=>{let m=1e9;for(let j=i-n+1;j<=i;j++)m=Math.min(m,B[j].l);return m};
// Donchian-uitbraak met piramide. p: N (instap), X (uitstap-kanaal), k (stop ×ATR), U (max eenheden), step (×ATR tussen eenheden), dirs ('both'|'long'), tf (trendfilter EMA, 0=uit)
function donch(p){return {init:(B)=>({a:atr(B,p.an||20),e:p.tf?ema(B,p.tf):null}),
 orders(B,i,c,acct){const a=c.a[i];if(!a)return [];const o=[];const pos=acct.pos;const L=pos.filter(x=>x.d>0),S=pos.filter(x=>x.d<0);
  const up=hh(B,i,p.N),dn=ll(B,i,p.N),okL=!c.e||B[i].c>c.e[i],okS=p.dirs!=='long'&&(!c.e||B[i].c<c.e[i]);
  if(!L.length&&!S.length){if(okL)o.push({dir:1,type:'stop',px:up+(p.buf||0)*a,sl:up-p.k*a,tag:'L'});if(okS)o.push({dir:-1,type:'stop',px:dn-(p.buf||0)*a,sl:dn+p.k*a,tag:'S'})}
  else if(L.length&&L.length<p.U){const last=Math.max(...L.map(x=>x.ent));const px=last+p.step*a;o.push({dir:1,type:'stop',px,sl:px-p.k*a,tag:'L+'})}
  else if(S.length&&S.length<p.U){const last=Math.min(...S.map(x=>x.ent));const px=last-p.step*a;o.push({dir:-1,type:'stop',px,sl:px+p.k*a,tag:'S+'})}
  return o},
 manage(B,i,pos,c){if(p.trailAll){const a=c.a[i];}return pos.d>0?ll(B,i,p.X):hh(B,i,p.X)},
 exit(B,i,pos,c){return false}}}
module.exports={donch,atr,ema,hh,ll};
