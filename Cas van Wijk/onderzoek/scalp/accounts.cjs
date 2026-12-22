// Ronde 94: twee accounts met verschillende tactieken op dezelfde startdag. Kans dat er minstens één slaagt binnen 90 dagen.
const {execFile}=require('child_process'),path=require('path'),R=path.join(__dirname,'..');const B={r:1,r2:.8,cap:4.5,ef:60,eg:.5,shCap:6.428571428571429,trace:true};
const P={'1.3':{},'goudtrend':{aw:0,bw:0,tw:.9},'Azie':{tw:0,bw:0,aw:.9},'BTC':{tw:0,aw:0,bw:.9},'goud':{bw:0,tw:.9,aw:.9},'trend+BTC':{aw:0,tw:.8,bw:.7}};
const go=(c,k)=>new Promise(ok=>execFile('node',['o2/p38.cjs',JSON.stringify({...B,cost:c,...P[k]})],{cwd:R,maxBuffer:1e9},(e,so)=>{const L=so.trim().split('\n').filter(l=>l[0]==='{').map(l=>{const j=JSON.parse(l);return {y:new Date(j.t0).getUTCFullYear(),ok:j.ok,lost:/max|dag/.test(j.why||'')}});ok(L)}));
(async()=>{for(const c of ['high','x3']){const K=Object.keys(P),X={};for(let i=0;i<K.length;i+=4)await Promise.all(K.slice(i,i+4).map(async k=>X[k]=await go(c,k)));
 const cnt=f=>[2023,2024,2025,2026].map((y,i)=>{let n=0;for(let q=i*61;q<i*61+61;q++)if(f(q))n++;return n});
 console.log('--- '+c);for(const k of K)console.log(k.padEnd(12),X[k].length,cnt(q=>X[k][q].ok).join('/'),'verloren',X[k].filter(z=>z.lost).length);
 const U=[];for(let i=0;i<K.length;i++)for(let j=i+1;j<K.length;j++){const v=cnt(q=>X[K[i]][q].ok||X[K[j]][q].ok);U.push([Math.min(...v),K[i]+' of '+K[j],v])}
 U.sort((a,b)=>b[0]-a[0]);for(const u of U.slice(0,5))console.log('minstens één:',u[1].padEnd(24),u[2].join('/'));console.log('minstens één van 1.3, goudtrend, Azie, BTC:',cnt(q=>['1.3','goudtrend','Azie','BTC'].some(k=>X[k][q].ok)).join('/'))}})();
