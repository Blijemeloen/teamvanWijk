// Kern van de ChatGPT-strategie (KlokDalLos/VastLos, lab2823+2840+2882), nagebouwd op H1-beslissing + M15-uitvoering.
// Benaderingen: H1 i.p.v. M5 (signaal om 02:00 UTC i.p.v. 01:55/uitbraakmoment; piek-uur i.p.v. piek-halfuur; stopbeheer per uur).
// Weggelaten: ZestigLos-uitstel, MeeB-uitstel fase 2, 'ahead'-6R-regel.
const HR=36e5,DAY=864e5;const {euDST}=require('./mkt.cjs');
const usDST=t=>{const y=new Date(t).getUTCFullYear();const nth=(m,n)=>{const d=new Date(Date.UTC(y,m,1));const w=(7-d.getUTCDay())%7;return Date.UTC(y,m,1+w+7*(n-1),7)};return t>=nth(2,2)&&t<nth(10,1)};
const off=t=>(usDST(t)?3:2)*HR; /* server = NY+7 (dagpauze altijd 01:00 server) */const U=t=>t-off(t);// servertijd -> UTC
const nyF=new Intl.DateTimeFormat('en-GB',{timeZone:'America/New_York',hour:'2-digit',hourCycle:'h23'}),ukF=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',hour:'2-digit',hourCycle:'h23'});
const nyOff=d=>Number(nyF.format(d*DAY+12*HR))-12,ukOff=d=>Number(ukF.format(d*DAY+12*HR))-12;
const wk=d=>(d+3)%7<5;const med=a=>{a=a.slice().sort((x,y)=>x-y);return (a[a.length>>1]+a[(a.length-1)>>1])/2};
function gpt(p={}){const tag=p.tag||'G',rr=p.rr||8,fac=p.fac??.15,minS=p.minS??2.5;
 return {tag,init(B){// per UTC-dag: index van uurbalken
  const byDay=new Map();for(let i=0;i<B.length;i++){const u=U(B[i].t),d=Math.floor(u/DAY),h=Math.floor((u%DAY)/HR);if(!byDay.has(d))byDay.set(d,{});byDay.get(d)[h]=i}
  const days=[...byDay.keys()].sort((a,b)=>a-b);
  // dagstatistieken
  const st=new Map();for(const d of days){const m=byDay.get(d);if(!wk(d))continue;const r={};
   // bereik 01-17 UTC (volledig = 16 uurbalken)
   let hi=-1e9,lo=1e9,n=0;for(let h=1;h<17;h++)if(m[h]!=null){n++;hi=Math.max(hi,B[m[h]].h);lo=Math.min(lo,B[m[h]].l)}if(n===16)r.rng=hi-lo;
   // NY 12-16 lokaal venster
   const s=12-nyOff(d);const w=[];for(let h=s;h<s+4;h++)if(m[h]!=null)w.push(B[m[h]]);if(w.length===4)r.ny={o:w[0].o,c:w[3].c,h:Math.max(...w.map(b=>b.h)),l:Math.min(...w.map(b=>b.l))};
   // piekuur 06-17 UTC
   let best=-1;for(let h=6;h<17;h++)if(m[h]!=null){const b=B[m[h]];if(b.h-b.l>best){best=b.h-b.l;r.pk={dir:Math.sign(b.c-b.o),uk:h+ukOff(d)}}}
   // efficiëntie 01-17 UTC (fore)
   const ii=[];for(let h=1;h<17;h++)if(m[h]!=null)ii.push(m[h]);if(ii.length===16){let dist=0;for(let k=1;k<16;k++)dist+=Math.abs(B[ii[k]].o-B[ii[k-1]].o);const last=B[ii[15]];if(dist)r.eff=(last.c-B[ii[0]].o)/(dist+Math.abs(last.c-B[ii[15]].o))}
   st.set(d,r)}
  return {byDay,days,st,sig:new Map(),M:p.M,M5:p.M5,i5:p.M5?new Map(p.M5.map((b,k)=>[b.t,k])):null,B}},
 signal(B,c,d){if(c.sig.has(d))return c.sig.get(d);const m=c.byDay.get(d);let res=null;
  const prev=c.days.filter(x=>x<d&&wk(x)&&c.st.has(x));
  if(m&&m[0]!=null&&m[1]!=null&&prev.length>=60){
   const rg=[];for(let k=prev.length-1;k>=0&&rg.length<20&&d-prev[k]<=65;k--)if(c.st.get(prev[k]).rng>0)rg.push(c.st.get(prev[k]).rng);
   if(rg.length===20){const typical=med(rg);const box=B[m[0]],h1=B[m[1]],cl=h1.c;
    // sterke NY-vensters van de vorige 5 weekdagen
    const strong=[],dirs=[];for(const x of prev.slice(-5)){const ny=c.st.get(x).ny;if(!ny)continue;const df=ny.c-ny.o,dr=Math.sign(df);if(!dr)continue;dirs.push(dr);if(Math.abs(df)/(ny.h-ny.l)>=.5&&dr*(cl-(ny.h+ny.l)/2)>0)strong.push(dr)}
    const una=p.noUna?0:strong.length>=2&&strong.every(v=>v===strong[0])?strong[0]:0;
    let br=h1.c>box.h?1:h1.c<box.l?-1:0;let base=br?(una||br):(una?0:Math.sign(h1.c-h1.o));let tE=null;
    if(c.M5){const t0=box.t,k0=c.i5.get(t0);tE=null;let ok=k0!=null;for(let q=0;ok&&q<24;q++)if(!c.M5[k0+q]||c.M5[k0+q].t!==t0+q*3e5)ok=false;
     if(ok){const mb=c.M5.slice(k0,k0+24);const bh=Math.max(...mb.slice(0,12).map(b=>b.h)),bl=Math.min(...mb.slice(0,12).map(b=>b.l));br=0;let cl5=null;
      for(let q=12;q<23;q++){const cc=mb[q].c;const dd=cc>bh?1:cc<bl?-1:0;if(dd){br=dd;tE=mb[q+1].t;cl5=cc;break}}
      if(!br){cl5=mb[22].c;tE=mb[23].t}
      const strong5=[];for(const x of prev.slice(-5)){const ny=c.st.get(x).ny;if(!ny)continue;const df=ny.c-ny.o,dr=Math.sign(df);if(dr&&Math.abs(df)/(ny.h-ny.l)>=.5&&dr*(cl5-(ny.h+ny.l)/2)>0)strong5.push(dr)}
      const una5=p.noUna?0:strong5.length>=2&&strong5.every(v=>v===strong5[0])?strong5[0]:0;
      base=br?(una5||br):(una5?0:Math.sign(mb[22].c-mb[17].o))}else base=0}
    else if(c.M){const t0=box.t;const mb=c.M.filter(b=>b.t>=t0&&b.t<t0+2*HR);if(mb.length===8){const bh=Math.max(...mb.slice(0,4).map(b=>b.h)),bl=Math.min(...mb.slice(0,4).map(b=>b.l));br=0;
      for(let k=4;k<7;k++){const cc=mb[k].c;const dd=cc>bh?1:cc<bl?-1:0;if(dd){br=dd;tE=mb[k+1].t;break}}
      if(br)base=una||br;else{base=una?0:Math.sign(mb[7].c-mb[6].o);tE=mb[7].t+15*60e3}}}
    if(base){// Britse piekverschuiving
     const pk=[];for(let k=prev.length-1;k>=0&&pk.length<20&&d-prev[k]<=80;k--){const q=c.st.get(prev[k]).pk;if(q)pk.push(q)}
     if(pk.length===20&&!p.noUK){const a=pk.slice(0,10),b=pk.slice(10);const v=Math.sign(a.reduce((s,x)=>s+x.dir,0));if(med(a.map(x=>x.uk))-med(b.map(x=>x.uk))<=-1&&v)base=v}
     // fore
     const ef=prev.map(x=>c.st.get(x).eff).filter(x=>x!=null);let fore=0;if(ef.length>=46){const hist=[];for(let k=2;k<ef.length;k++)hist.push((ef[k]+ef[k-1]+ef[k-2])/3);const s=hist.at(-1),cut=hist.slice(-43,-3).map(Math.abs).sort((x,y)=>x-y)[29];fore=Math.abs(s)>cut?Math.sign(s):0}
     res={dir:base,typical,fore,i:m[1],tE}}}}
  c.sig.set(d,res);return res},
 sub(Mb,j,c,acct){if(!c.M5)return [];const nt=Mb[j].t+3e5,u=U(nt),d=Math.floor(u/DAY),h=(u%DAY)/HR;if(h<1||h>2||!wk(d))return [];if(acct.pos.some(x=>x.tag===tag))return [];
  const s=this.signal(c.B,c,d);if(!s||s.tE!==nt||!s.dir)return [];const dist=Math.max(minS,fac*s.typical),px=Mb[j].c;let r=rr;if(acct.target===10&&s.fore&&s.fore!==s.dir&&p.foreCap!==0)r=Math.min(r,p.foreCap||1);
  return [{dir:s.dir,type:'mkt',sl:px-s.dir*dist,tp:px+s.dir*r*dist,tag,x:{dist}}]},
 orders(B,i,c,acct){if(c.M5)return [];const u=U(B[i].t)+HR,d=Math.floor((u-1)/DAY),h=Math.floor(((u-1)%DAY)/HR);if(h!==1||!wk(d))return [];if(acct.pos.some(x=>x.tag===tag))return [];
  const s=this.signal(B,c,d);if(!s||s.i!==i)return [];const dist=Math.max(minS,fac*s.typical),px=B[i].c;
  let r=rr;if(acct.target===10&&s.fore&&s.fore!==s.dir&&p.foreCap!==0)r=Math.min(r,p.foreCap||1);
  return [{dir:s.dir,type:'mkt',sl:px-s.dir*dist,tp:px+s.dir*r*dist,tag,x:{dist}}]},
 manage(B,i,pos,c){if(pos.tag!==tag)return null;const x=pos.x;if(x.r0==null){x.r0=Math.abs(pos.e-pos.sl);x.cl=[];x.pk=0}const R=(B[i].c-pos.e)*pos.d/x.r0;x.cl.push(R);x.pk=Math.max(x.pk,R);
  const uh=Math.floor(((U(B[i].t)+HR)%DAY)/HR);let ns=null;const lv=k=>pos.e+pos.d*k*x.r0;const up=v=>{if(ns==null||pos.d*(v-ns)>0)ns=v};
  if(uh>=13&&R>=1)up(lv(0));if(uh>=13&&R>=2)up(lv(.5*R));if(x.cl.length>=2&&Math.min(...x.cl.slice(-2))>=2)up(lv(.5*Math.min(...x.cl.slice(-2))));return ns},
 exit(B,i,pos,c){if(pos.tag!==tag)return false;const u=U(B[i].t)+HR,uh=Math.floor((u%DAY)/HR);const x=pos.x;
  if(uh>=17||uh<1)return true;const d=Math.floor(u/DAY);if(uh===8-nyOff(d)&&x.pk>=2&&x.cl.at(-1)<=.5*x.pk)return true;return false}}}
module.exports={gpt,U};
