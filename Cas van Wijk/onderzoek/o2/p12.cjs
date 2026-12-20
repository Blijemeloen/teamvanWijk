// Ronde 10 diagnose: tweezijdige uitbraak van de Azië-box met G-afwikkeling (stop f×typisch, doel rr R, BE na 1R vanaf 13 UTC, uit 17 UTC)
const {MK}=require('./mkt.cjs'),{gpt,U}=require('./stratG.cjs');const H=MK.XAU.H(),M=MK.XAU.M();const S=gpt({M});const c=S.init(H);const HR=36e5,DAY=864e5;
const byU=new Map();M.forEach((b,k)=>byU.set(U(b.t),k));const days=[...new Set(M.map(b=>Math.floor(U(b.t)/DAY)))].filter(d=>(d+3)%7<5);
const typ=d=>{const s=c.sig.get(d);if(s)return s.typical;S.signal(H,c,d);return c.sig.get(d)?.typical};
const run=(a,b,f,rr,last,buf)=>{const R={};for(const d of days){const y=new Date(d*DAY).getUTCFullYear();if(y<2023)continue;const k0=byU.get(d*DAY+a*HR);if(k0==null)continue;
  // typisch dagbereik (alle dagen: neem uit G-statistiek)
  const st=c.st;const prev=[];for(let x=d-1;x>d-40&&prev.length<20;x--){const r=st.get(x);if(r&&r.rng)prev.push(r.rng)}if(prev.length<20)continue;prev.sort((x,y)=>x-y);const T=(prev[9]+prev[10])/2;
  let hi=-1e9,lo=1e9,k=k0;for(;k<M.length&&U(M[k].t)<d*DAY+b*HR;k++){hi=Math.max(hi,M[k].h);lo=Math.min(lo,M[k].l)}const dist=Math.max(2.5,f*T),bb=buf*T;
  let pos=null,res=null;for(;k<M.length;k++){const bar=M[k],ut=U(bar.t),uh=(ut-d*DAY)/HR;if(uh>=17||ut>=(d+1)*DAY)break;
   if(!pos){if(uh>=last)break;if(bar.h+.2>=hi+bb){const e=Math.max(hi+bb,bar.o+.2);pos={d:1,e,sl:e-dist}}else if(bar.l<=lo-bb){const e=Math.min(lo-bb,bar.o);pos={d:-1,e,sl:e+dist}}else continue;
    if(pos.d>0&&bar.l<=pos.sl||pos.d<0&&bar.h+.2>=pos.sl){res=-1;break}continue}
   const dd=pos.d,adv=dd>0?bar.l:bar.h+.2,fav=dd>0?bar.h:bar.l+.2;if(dd*(adv-pos.sl)<=0){res=dd*(pos.sl-pos.e)/dist;break}if(dd*(fav-pos.e)>=rr*dist){res=rr;break}
   const cr=dd*(bar.c-pos.e)/dist;if(uh>=13&&cr>=1)pos.sl=dd>0?Math.max(pos.sl,pos.e):Math.min(pos.sl,pos.e);res=cr}
  if(pos==null)continue;if(res==null)continue;R[y]=R[y]||{n:0,s:0};R[y].n++;R[y].s+=res-.03}return R};
const out=[];for(const [a,b] of [[0,1],[0,2],[0,3],[23,2]])for(const f of [.1,.15,.25])for(const rr of [4,8])for(const last of [8,12])for(const buf of [0,.05]){if(a>b&&a!==23)continue;const aa=a===23?-1:a;const R=run(aa,b,f,rr,last,buf);
 const ys=['2023','2024','2025','2026'].map(y=>R[y]?R[y].s/R[y].n:NaN);out.push([Math.min(...ys),`box ${a}-${b} f${f} rr${rr} tot${last} buf${buf}`,ys.map(v=>v.toFixed(3)).join(' '),Object.values(R).map(r=>r.n).join('/')])}
out.sort((x,y)=>y[0]-x[0]);for(const o of out.slice(0,12))console.log(o[0].toFixed(3),o[1].padEnd(34),o[2],o[3]);
