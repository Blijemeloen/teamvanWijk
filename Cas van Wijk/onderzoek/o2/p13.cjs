// Ronde 10b: meta-keuze mee/tegen per dag op basis van achterliggende resultaten (alleen verleden). G-signaal, M15-afwikkeling.
const {MK}=require('./mkt.cjs'),{gpt,U}=require('./stratG.cjs');const H=MK.XAU.H(),M=MK.XAU.M();const S=gpt({M});const c=S.init(H);
const HR=36e5,DAY=864e5;const idx=new Map(M.map((b,k)=>[b.t,k]));const rows=[];
const sim=(mi,d,dist,rr)=>{const e=M[mi].o+(d>0?.2:0);let sl=e-d*dist,R=0;for(let k=mi;k<M.length;k++){const b=M[k],uh=Math.floor(((U(b.t)+15*60e3)%DAY)/HR);const adv=d>0?b.l:b.h+.2,fav=d>0?b.h:b.l+.2;
  if(d*(adv-sl)<=0)return {R:d*(sl-e)/dist,end:b.t};if(d*(fav-e)>=rr*dist)return {R:rr,end:b.t};R=d*(b.c-e)/dist;if(uh>=13&&R>=1)sl=d>0?Math.max(sl,e):Math.min(sl,e);if(uh>=17||U(b.t)-U(M[mi].t)>20*HR)return {R,end:b.t}}return {R,end:Infinity}};
for(let i=0;i<H.length;i++){const o=S.orders(H,i,c,{pos:[],target:5});if(!o.length)continue;const s=c.sig.get(Math.floor((U(H[i].t)+HR-1)/DAY));if(!s.tE)continue;const mi=idx.get(s.tE);if(mi==null)continue;
 const dist=Math.abs(H[i].c-o[0].sl);for(const rr of [2,4,8]){}const a=sim(mi,s.dir,dist,8),b=sim(mi,-s.dir,dist,8),a2=sim(mi,s.dir,dist,2),b2=sim(mi,-s.dir,dist,2);rows.push({t:M[mi].t,y:new Date(M[mi].t).getUTCFullYear(),mee:a,tegen:b,mee2:a2,tegen2:b2})}
const out=[];for(const [A,B] of [['mee','tegen'],['mee2','tegen2'],['mee','tegen2'],['mee2','tegen']])for(const N of [10,20,40,60,120])for(const thr of [0,2,5]){const R={};
 for(let j=0;j<rows.length;j++){const r=rows[j];if(r.y<2023)continue;let sa=0,sb=0,n=0;for(let k=j-1;k>=0&&n<N;k--){if(rows[k][A].end>=r.t||rows[k][B].end>=r.t)continue;sa+=rows[k][A].R;sb+=rows[k][B].R;n++}
  let pick=null;if(sa-sb>thr)pick=A;else if(sb-sa>thr)pick=B;if(!pick)continue;R[r.y]=R[r.y]||{n:0,s:0};R[r.y].n++;R[r.y].s+=r[pick].R-.03}
 const ys=[2023,2024,2025,2026].map(y=>R[y]?R[y].s/R[y].n:NaN);out.push([Math.min(...ys),`${A}/${B} N${N} drempel${thr}`,ys.map(v=>v.toFixed(3)).join(' '),[2023,2024,2025,2026].map(y=>R[y]?.n).join('/')])}
out.sort((x,y)=>y[0]-x[0]);for(const o of out.slice(0,15))console.log(o[0].toFixed(3),o[1].padEnd(28),o[2],o[3]);
console.log('vast:');for(const k of ['mee','tegen','mee2','tegen2']){console.log(k,[2023,2024,2025,2026].map(y=>{const z=rows.filter(r=>r.y===y);return (z.reduce((s,r)=>s+r[k].R-.03,0)/z.length).toFixed(3)}).join(' '))}
