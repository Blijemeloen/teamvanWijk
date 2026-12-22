// Ronde 94: welke Sharpe is nodig voor 85% in 90 dagen? dagrendementen dikstaartig (t5), beste vaste risico per Sharpe, met rem van 1.3
let sd=1;const rnd=()=>{sd=(sd+0x6D2B79F5)|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const nrm=()=>Math.sqrt(-2*Math.log(1-rnd()))*Math.cos(2*Math.PI*rnd());const t5=()=>{let q=0;for(let i=0;i<5;i++){const z=nrm();q+=z*z}return nrm()/Math.sqrt(q/5)/Math.sqrt(5/3)};
const N=4000,D=64,X=Array.from({length:N},()=>Float64Array.from({length:D},t5));
const rem=b=>b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1;
for(const S of [1,1.5,2,2.5,3,3.5,4,5]){let best=null;for(const v of [.6,.8,1,1.3,1.6,2,2.5])for(const v2 of [.4,.6,.8,1,1.3,1.6,2]){let ok=0,lost=0;for(const p of X){let b=100,ph=1;for(let k=0;k<D;k++){const s=(ph===1?v:v2)*rem(b),r=s*(S/Math.sqrt(252)+p[k]);if(r<=-5){lost++;break}b+=r;if(b<=90){lost++;break}if(ph===1&&b>=110){ph=2;b=100}else if(ph===2&&b>=105){ok++;break}}}if(!best||ok>best.ok)best={ok,lost,v,v2}}
 console.log(`Sharpe ${S}: ${(best.ok/N*100).toFixed(0)}% slaagt, ${(best.lost/N*100).toFixed(1)}% verloren (dagschommeling ${best.v}% / ${best.v2}%)`)}
