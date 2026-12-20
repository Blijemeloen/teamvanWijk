// Ronde 21b: index-dip op dagbalken: long als slot > SMA200 en RSI2 < L; uit als slot > SMA5 of na M dagen; stop sk ATR20.
const {MKD}=require('./mktD.cjs'),{api,phase}=require('./engP.cjs');
const [L,Mx,sk]=process.argv.slice(2).map(Number);const endT=Date.UTC(2026,7,28);
const dip={tag:'P',init(B){const n=B.length,c=B.map(b=>b.c),sma=(k,i)=>{let s=0;for(let j=i-k+1;j<=i;j++)s+=c[j];return s/k};const rsi=new Float64Array(n),atr=new Float64Array(n);let up=0,dn=0;
 for(let i=1;i<n;i++){const d=c[i]-c[i-1];up=(up*1+Math.max(d,0))/2;dn=(dn*1+Math.max(-d,0))/2;rsi[i]=dn===0?100:100-100/(1+up/dn);const tr=Math.max(B[i].h-B[i].l,Math.abs(B[i].h-c[i-1]),Math.abs(B[i].l-c[i-1]));atr[i]=i<20?tr:(atr[i-1]*19+tr)/20}
 return {c,sma,rsi,atr}},
 orders(B,i,x,acct){if(i<210||acct.pos.length)return [];if(x.c[i]>x.sma(200,i)&&x.rsi[i]<L)return [{dir:1,type:'mkt',sl:x.c[i]-sk*x.atr[i],tag:'P'}];return []},
 exit(B,i,p,x){return x.c[i]>x.sma(5,i)||(B[i].t-p.t)/864e5>=Mx}};
const rows=[];for(const s of ['SPY','QQQ','DIA','IWM','EWG']){const H=MKD[s].H();const A=api([{name:s,H,M:H,cfg:MKD[s],S:dip,w:1}]);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;
 const o={r:.7,cost:'high',noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);const m={};let prev=null;for(const [d,ref] of o.rec){const dt=new Date(d*864e5),y=dt.getUTCFullYear(),q=y+(y===2026&&dt.getUTCMonth()>=2&&dt.getUTCMonth()<=6?'mj':'');if(prev!=null)m[q]=(m[q]||0)+(ref/prev-1)*100;prev=ref}
 rows.push(s.padEnd(7)+['2023','2024','2025','2026','2026mj'].map(k=>(m[k]||0).toFixed(1).padStart(7)).join(''))}
console.log(`dip RSI2<${L} max ${Mx}d stop ${sk}ATR   2023   2024   2025  2026* mrt-jul26`);rows.forEach(r=>console.log(r));
