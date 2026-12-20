// Ronde 11: adaptief mee/tegen op sessie-momentum op diverse uren (UTC). Signaal: richting box [hb,he) (slot - open). Instap he, stop f×typisch, doel rr, BE na 1R na be uur, uit om hx.
const {MK}=require('./mkt.cjs'),{gpt,U}=require('./stratG.cjs');const H=MK.XAU.H(),M=MK.XAU.M();const G=gpt({M});const c=G.init(H);const HR=36e5,DAY=864e5;
const byU=new Map();M.forEach((b,k)=>byU.set(U(b.t),k));const days=[...new Set(M.map(b=>Math.floor(U(b.t)/DAY)))].filter(d=>(d+3)%7<5).sort((a,b)=>a-b);
const typ=d=>{const p=[];for(let x=d-1;x>d-40&&p.length<20;x--){const r=c.st.get(x);if(r&&r.rng)p.push(r.rng)}if(p.length<20)return null;p.sort((a,b)=>a-b);return (p[9]+p[10])/2};
function rows(hb,he,hx,f,rr){const out=[];for(const d of days){const T=typ(d);if(!T)continue;const kb=byU.get(d*DAY+hb*HR),ke=byU.get(d*DAY+he*HR);if(kb==null||ke==null)continue;
  const dir=Math.sign(M[ke-1].c-M[kb].o);if(!dir)continue;const dist=Math.max(2.5,f*T);
  const sim=dd=>{const e=M[ke].o+(dd>0?.2:0);let sl=e-dd*dist,R=0,end=Infinity;for(let k=ke;k<M.length;k++){const b=M[k],uh=(U(b.t)-d*DAY)/HR+.25;const adv=dd>0?b.l:b.h+.2,fav=dd>0?b.h:b.l+.2;
    if(dd*(adv-sl)<=0)return {R:dd*(sl-e)/dist,end:b.t};if(dd*(fav-e)>=rr*dist)return {R:rr,end:b.t};R=dd*(b.c-e)/dist;if(uh>=he+4&&R>=1)sl=dd>0?Math.max(sl,e):Math.min(sl,e);if(uh>=hx)return {R,end:b.t}}return {R,end}};
  out.push({d,t:M[ke].t,y:new Date(d*DAY).getUTCFullYear(),a:sim(dir),b:sim(-dir)})}return out}
function adapt(R0,N,thr){const res={};for(let j=0;j<R0.length;j++){const r=R0[j];if(r.y<2023)continue;let sa=0,sb=0,n=0;for(let k=j-1;k>=0&&n<N;k--){if(R0[k].a.end>=r.t)continue;sa+=R0[k].a.R;sb+=R0[k].b.R;n++}
  const pick=n<N/2?null:sa-sb>thr?'a':sb-sa>thr?'b':null;if(!pick)continue;res[r.y]=res[r.y]||{n:0,s:0,list:[]};res[r.y].n++;res[r.y].s+=r[pick].R-.03;res[r.y].list.push([r.d,r[pick].R-.03])}return res}
const sets=[[0,2,17],[5,7,17],[6,8,17],[7,9,17],[10,12,20],[11,13,20],[12,14,20],[13,15,21],[8,13,20]];const all={};
for(const [hb,he,hx] of sets)for(const f of [.15,.25])for(const rr of [4,8]){const R0=rows(hb,he,hx,f,rr);for(const [N,thr] of [[120,2],[60,5],[120,0]]){const r=adapt(R0,N,thr);const ys=[2023,2024,2025,2026].map(y=>r[y]?r[y].s/r[y].n:NaN);
 const k=`box ${hb}-${he} uit ${hx} f${f} rr${rr} N${N} d${thr}`;all[k]=r;console.log(Math.min(...ys).toFixed(3),k.padEnd(40),ys.map(v=>v.toFixed(3)).join(' '),[2023,2024,2025,2026].map(y=>r[y]?.n).join('/'))}}
require('fs').writeFileSync('p18_dag.json',JSON.stringify(Object.fromEntries(Object.entries(all).map(([k,r])=>[k,Object.values(r).flatMap(x=>x.list)]))));
