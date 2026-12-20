// Adaptieve G-regel op M5: signaal en instap op het 5-min-moment (zoals ChatGPT), keuze mee/tegen op som R laatste N afgeronde signaaldagen.
const {gpt,U}=require('./stratG.cjs');const HR=36e5,DAY=864e5;
function gptA5(p){const G=gpt({M5:p.M5,...(p.g||{})});const N=p.N||120,thr=p.thr??2,rrB=p.rrB||8,M=p.M5,sp=p.sp??.2;
 return {...G,tag:'A',init(B){const c=G.init(B);const idx=c.i5;
  const sim=(mi,d,dist,rr)=>{const e=M[mi].o+(d>0?sp:0);let sl=e-d*dist,R=0;for(let k=mi;k<M.length;k++){const b=M[k],uh=Math.floor(((U(b.t)+3e5)%DAY)/HR);const adv=d>0?b.l:b.h+sp,fav=d>0?b.h:b.l+sp;
   if(d*(adv-sl)<=0)return {R:d*(sl-e)/dist,end:b.t};if(d*(fav-e)>=rr*dist)return {R:rr,end:b.t};R=d*(b.c-e)/dist;if(uh>=13&&R>=1)sl=d>0?Math.max(sl,e):Math.min(sl,e);if(uh>=17||U(b.t)-U(M[mi].t)>20*HR)return {R,end:b.t}}return {R,end:Infinity}};
  const rows=[];for(const d of c.days){if((d+3)%7>=5)continue;const s=G.signal(B,c,d);if(!s||!s.dir||s.tE==null)continue;const mi=idx.get(s.tE);if(mi==null)continue;const dist=Math.max(2.5,.15*s.typical);
   rows.push({d,t:M[mi].t,a:sim(mi,s.dir,dist,8),b:sim(mi,-s.dir,dist,rrB)})}
  c.rows=rows;c.pick=new Map();for(let j=0;j<rows.length;j++){const r=rows[j];let sa=0,sb=0,n=0;for(let k=j-1;k>=0&&n<N;k--){if(rows[k].a.end>=r.t||rows[k].b.end>=r.t)continue;sa+=rows[k].a.R;sb+=rows[k].b.R;n++}
   c.pick.set(r.d,n<N/2?0:sa-sb>thr?1:sb-sa>thr?-1:0)}return c},
 orders(){return []},
 sub(Mb,j,c,acct){const o=G.sub.call(G,Mb,j,c,acct);if(!o.length)return o;const d=Math.floor(U(Mb[j].t+3e5)/DAY),k=p.fixed?p.fixed:c.pick.get(d);if(!k)return [];
  if(k>0)return o.map(x=>({...x,tag:'A'}));const x=o[0],px=Mb[j].c,dist=Math.abs(px-x.sl),dr=-x.dir;return [{...x,dir:dr,sl:px-dr*dist,tp:px+dr*rrB*dist,tag:'A'}]},
 manage(B,i,pos,c){if(pos.tag!=='A')return null;return G.manage.call(G,B,i,{...pos,tag:G.tag},c)},
 exit(B,i,pos,c){if(pos.tag!=='A')return false;return G.exit.call(G,B,i,{...pos,tag:G.tag},c)}}}
module.exports={gptA5};
