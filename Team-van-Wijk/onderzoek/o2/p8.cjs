// Diagnose: R per trade van de G-kern per jaar (eenvoudige afwikkeling op M15), ook omgekeerd en zonder tp.
const {MK}=require('./mkt.cjs'),{gpt,U}=require('./stratG.cjs');const H=MK.XAU.H(),M=MK.XAU.M();const S=gpt();const c=S.init(H);
const HR=36e5,DAY=864e5;let mi=0;const res={};
for(let i=0;i<H.length;i++){const o=S.orders(H,i,c,{pos:[],target:5});if(!o.length)continue;const od=o[0],t1=H[i].t+HR;while(mi<M.length&&M[mi].t<t1)mi++;if(mi>=M.length)break;
 const y=new Date(t1).getUTCFullYear();if(y<2023)continue;const dist=Math.abs(H[i].c-od.sl);
 for(const [nm,sg,rr] of [['mee',1,8],['tegen',-1,8],['mee2R',1,2]]){const d=od.dir*sg,e=M[mi].o+(d>0?.2:0);let sl=e-d*dist,R=null,pk=0;
  for(let k=mi;k<M.length;k++){const b=M[k],uh=Math.floor(((U(b.t)+15*60e3)%DAY)/HR);const adv=d>0?b.l:b.h+.2,fav=d>0?b.h:b.l+.2;
   if(d*(adv-sl)<=0){R=d*(sl-e)/dist;break}if(d*(fav-e)>=rr*dist){R=rr;break}const cr=d*(b.c-e)/dist;pk=Math.max(pk,cr);
   if(uh>=13&&cr>=1)sl=d>0?Math.max(sl,e):Math.min(sl,e);if(uh>=17||U(b.t)-U(M[mi].t)>20*HR){R=cr;break}}
  const k=y+' '+nm;res[k]=res[k]||{n:0,s:0,w:0};res[k].n++;res[k].s+=R;if(R>0)res[k].w++}}
for(const k in res){const r=res[k];console.log(k.padEnd(12),'n',r.n,'gem R',(r.s/r.n).toFixed(3),'som R',r.s.toFixed(1),'win%',(r.w/r.n*100).toFixed(0))}
