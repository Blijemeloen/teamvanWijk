// Ronde 22: filterstand uit een afgekapt venster (zoals het kantoor het krijgt) vs volledige historie. args: goudH1 goudM15 btcH1 btcM15
const {MK}=require('./mkt.cjs'),{prep,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const [gh,gm,bh,bm]=process.argv.slice(2).map(Number);const DAY=864e5,EF=60;
const XH=MK.XAU.H(),XM=MK.XAU.M(),BH=MK.BTC5.H(),BM=MK.BTC5.M();
const states=(xh,xm,b1,b2,tEnd)=>{const P=prep([{name:'XAU',H:xh,M:xm,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:xm,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:b1,M:b2,cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}]);const o={r:1,cost:'high',noLimit:true,rec:[],eqCap:4.5/.7};phase(P,0,tEnd,1e9,o);
 const v=o.rec.map(x=>x[1]),d=o.rec.map(x=>x[0]),m=new Map();for(let i=EF;i<=v.length;i++){let s=0;for(let j=i-EF;j<i;j++)s+=v[j];m.set(i<v.length?d[i]:d[i-1]+1,v[i-1]>=s/EF?1:0)}return m};
const full=states(XH,XM,BH,BM,Date.UTC(2026,11,1));let same=0,n=0,miss=0;const bad=[];
for(let t=Date.UTC(2024,2,4);t<Date.UTC(2026,11,1);t+=11*DAY){const cut=a=>a.filter(b=>b.t<t);const xh=cut(XH).slice(-gh),xm=cut(XM).slice(-gm),b1=cut(BH).slice(-bh),b2=cut(BM).slice(-bm);
 const s=states(xh,xm,b1,b2,t+DAY);const dd=Math.floor(t/DAY);const a=s.get(dd),f=full.get(dd);if(a==null||f==null){miss++;continue}n++;if(a===f)same++;else bad.push(new Date(t).toISOString().slice(0,10))}
console.log(`venster goud H1 ${gh} M15 ${gm}, BTC H1 ${bh} M15 ${bm}: gelijk ${same}/${n}, ontbreekt ${miss}`,bad.slice(0,8).join(' '));
