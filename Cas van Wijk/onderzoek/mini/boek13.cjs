// H: alle trades van 1.3 op risicofactor 1 zonder verliesgrens (instap, uitstap, omvang per 100 saldo), plus de 15-minutenkoersen. node boek13.cjs <onderzoeksmap> <van> <tot> <kosten> <uit> [oud]
const path=require('path'),fs=require('fs');const [,,R,van,tot,cost,uit,oud]=process.argv,Q=f=>require(path.resolve(R,'o2',f));
const {MK}=Q('mkt.cjs'),{prep,phase}=Q('engP.cjs'),{donH,combo}=Q('stratH.cjs'),{gptA}=Q('stratA.cjs'),{wrap}=Q('cand2.cjs');const DAY=864e5,J0=+van,J1=+tot;
if(oud)require(path.resolve(R,'oud','laad.cjs')).laad(MK,J0,J1,{});
const XM=MK.XAU.M(),gold=[wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)],btc=[wrap(donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false,tag:'B'}),1)];
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo(gold),w:1},{name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:combo(btc),w:.5}];
const P=prep(mk),T=P.T,o={r:1,cost,noLimit:true,rec:[],book:[],eqCap:6.428571428571429};const t0=oud?Date.UTC(J0,0,1)-100*DAY:0;let k0=0;while(k0<T.length&&T[k0]<t0)k0++;phase(P,k0,Date.UTC(J1+1,0,1),1e9,o);
// stand van de resultaatlijn per dag (60-daags gemiddelde), zoals p38 ef=60
const v=o.rec.map(x=>x[1]),d=o.rec.map(x=>x[0]),sh=d.map((q,i)=>{if(i<60)return [q,1];let m=0;for(let j=i-60;j<i;j++)m+=v[j];return [q,v[i-1]>=m/60?1:0]});
const W={T:.7,A:.8,B:.5};const B=o.book.map(p=>{const w=W[p.tag];if(!w)throw Error('onbekend onderdeel '+p.tag);const bal=p.plan*100/w;return [p.m,p.t,p.tc??0,p.d,p.e,p.close,p.u/bal*100,w,p.tag]});
fs.writeFileSync(uit+'.json',JSON.stringify({B,sh}));for(const m of [0,1]){const M=mk[m].M.filter(b=>b.t>=t0),a=new Float64Array(M.length*5);M.forEach((b,i)=>{a[i*5]=b.t;a[i*5+1]=b.o;a[i*5+2]=b.h;a[i*5+3]=b.l;a[i*5+4]=b.c});fs.writeFileSync(uit+'.m'+m,Buffer.from(a.buffer))}
console.log(uit.split('/').pop(),'trades',B.length,'goud',B.filter(b=>b[0]===0).length,'btc',B.filter(b=>b[0]===1).length,'eindstand',v.at(-1).toFixed(0),new Date(d[0]*DAY).toISOString().slice(0,10),new Date(d.at(-1)*DAY).toISOString().slice(0,10));
