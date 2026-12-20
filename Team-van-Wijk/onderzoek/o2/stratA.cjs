// Adaptieve G-regel: per signaaldag mee of tegen het G-signaal, gekozen op som R van beide varianten over de laatste N afgeronde signaaldagen (alleen verleden).
const {gpt,U}=require('./stratG.cjs');const HR=36e5,DAY=864e5;
function gptA(p){const G=gpt({M:p.M,...(p.g||{})});const N=p.N||120,thr=p.thr??2,rrA=p.rrA||8,rrB=p.rrB||8;
 return {...G,tag:'A',init(B){const c=G.init(B);const M=p.M,idx=new Map(M.map((b,k)=>[b.t,k]));
  const sim=(mi,d,dist,rr)=>{const e=M[mi].o+(d>0?.2:0);let sl=e-d*dist,R=0;for(let k=mi;k<M.length;k++){const b=M[k],uh=Math.floor(((U(b.t)+15*60e3)%DAY)/HR);const adv=d>0?b.l:b.h+.2,fav=d>0?b.h:b.l+.2;
   if(d*(adv-sl)<=0)return {R:d*(sl-e)/dist,end:b.t};if(d*(fav-e)>=rr*dist)return {R:rr,end:b.t};R=d*(b.c-e)/dist;if(uh>=13&&R>=1)sl=d>0?Math.max(sl,e):Math.min(sl,e);if(uh>=17||U(b.t)-U(M[mi].t)>20*HR)return {R,end:b.t}}return {R,end:Infinity}};
  const rows=[];for(let i=0;i<B.length;i++){const o=G.orders.call(G,B,i,c,{pos:[],target:5});if(!o.length)continue;const d=Math.floor((U(B[i].t)+HR-1)/DAY),s=c.sig.get(d);const mi=s.tE!=null?idx.get(s.tE):null;if(mi==null)continue;
   const dist=Math.abs(B[i].c-o[0].sl);rows.push({d,t:M[mi].t,a:sim(mi,s.dir,dist,rrA),b:sim(mi,-s.dir,dist,rrB)})}
  c.pick=new Map();for(let j=0;j<rows.length;j++){const r=rows[j];let sa=0,sb=0,n=0;for(let k=j-1;k>=0&&n<N;k--){if(rows[k].a.end>=r.t||rows[k].b.end>=r.t)continue;sa+=rows[k].a.R;sb+=rows[k].b.R;n++}
   c.pick.set(r.d,n<N/2?0:sa-sb>thr?1:sb-sa>thr?-1:0)}return c},
 orders(B,i,c,acct){const o=G.orders.call(G,B,i,c,acct);if(!o.length)return o;const d=Math.floor((U(B[i].t)+HR-1)/DAY),k=c.pick.get(d);if(!k)return [];
  if(k>0)return o.map(x=>({...x,tag:'A'}));const x=o[0],px=B[i].c,dist=Math.abs(px-x.sl),dr=-x.dir;return [{...x,dir:dr,sl:px-dr*dist,tp:px+dr*rrB*dist,tag:'A'}]},
 manage(B,i,pos,c){if(pos.tag!=='A')return null;return G.manage.call(G,B,i,{...pos,tag:G.tag},c)},
 exit(B,i,pos,c){if(pos.tag!=='A')return false;return G.exit.call(G,B,i,{...pos,tag:G.tag},c)}}}
module.exports={gptA};
