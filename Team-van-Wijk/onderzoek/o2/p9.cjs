// Diagnose met M15-signaal en -instap (dichter bij ChatGPT's M5)
const {MK}=require('./mkt.cjs'),{gpt,U}=require('./stratG.cjs');const H=MK.XAU.H(),M=MK.XAU.M();const OPT=JSON.parse(process.argv[2]||'{}');const S=gpt({M,...OPT});const c=S.init(H);
const HR=36e5,DAY=864e5;const res={};const TY=[];let SK=0;const idx=new Map(M.map((b,k)=>[b.t,k]));
for(let i=0;i<H.length;i++){const o=S.orders(H,i,c,{pos:[],target:5});if(!o.length)continue;const s=c.sig.get(Math.floor((U(H[i].t)+HR-1)/DAY));
 const y=new Date(H[i].t).getUTCFullYear();if(y<2023||!s.tE)continue;let mi=idx.get(s.tE);if(mi==null)continue;const dist=Math.abs(H[i].c-o[0].sl);const tq=TY.slice(-60).sort((a,b)=>a-b);TY.push(s.typical);if(OPT.zes&&tq.length===60){const dd=Math.max(2.5,.15*s.typical),sz=Math.min(30,Math.floor(79.25/(dd+.03))),bu=(.36*sz+.75)/((dd+.03)*sz+.75);if(bu>=.12&&s.typical<(tq[29]+tq[30])/2){const b0=M[mi];if(s.dir*(b0.c-b0.o)<=0){SK++;continue}mi++}}
 for(const [nm,sg,rr] of [['mee',1,8],['tegen',-1,8],['mee2R',1,2]]){const d=s.dir*sg,e=M[mi].o+(d>0?.2:0);let sl=e-d*dist,R=null;
  for(let k=mi;k<M.length;k++){const b=M[k],uh=Math.floor(((U(b.t)+15*60e3)%DAY)/HR);const adv=d>0?b.l:b.h+.2,fav=d>0?b.h:b.l+.2;
   if(d*(adv-sl)<=0){R=d*(sl-e)/dist;break}if(d*(fav-e)>=rr*dist){R=rr;break}const cr=d*(b.c-e)/dist;
   if(uh>=13&&cr>=1)sl=d>0?Math.max(sl,e):Math.min(sl,e);if(uh>=17||U(b.t)-U(M[mi].t)>20*HR){R=cr;break}}
  const k=y+' '+nm;res[k]=res[k]||{n:0,s:0,w:0};res[k].n++;res[k].s+=R;if(R>0)res[k].w++}}
console.log('overgeslagen',SK);for(const k in res){const r=res[k];console.log(k.padEnd(12),'n',r.n,'gem R',(r.s/r.n).toFixed(3),'som R',r.s.toFixed(1),'win%',(r.w/r.n*100).toFixed(0))}
