// Ronde 108: geven de twee los geschreven motoren dezelfde trades? node orb/pariteit.cjs <koersen.bar> <uit van motor.cpp> <sessies a-b> <van jaar> <tot jaar> <nieuws.csv> <kosten>
const fs=require('fs');const O=require('../../kantoor/Programma/orb-motor.cjs');
const [bar,uit,ses,y0,y1,nf,kosten]=process.argv.slice(2),[a,z]=ses.split('-').map(Number),NS=22,ND=19;
const x=new Float64Array(fs.readFileSync(bar).buffer.slice(0)),B=[];const van=Date.UTC(+y0-1,0,1),tot=Date.UTC(+y1+1,0,1);for(let i=0;i<x.length;i+=7)if(x[i]>=van&&x[i]<tot)B.push({t:x[i],o:x[i+1],h:x[i+2],l:x[i+3],c:x[i+4],v:x[i+5],s:x[i+6]});
const N=fs.readFileSync(nf,'utf8').split('\n').filter(Boolean).map(l=>+l.split(',')[0]);
const buf=fs.readFileSync(uit),C=new Map();for(let p=0;p<buf.length;p+=32){const v=buf.readInt32LE(p);(C.get(v)||C.set(v,[]).get(v)).push([buf.readInt32LE(p+4),buf.readInt32LE(p+8),buf.readInt16LE(p+12),buf.readInt16LE(p+14),buf.readFloatLE(p+16),buf.readFloatLE(p+20)])}
const K=O.naarM15(B),F=O.kenmerken(K),voor={K,F};const d=e=>e.richting;
const F_={2:e=>e.ema200!=null&&d(e)*(e.kaars.c-e.ema200)>0&&d(e)*(e.ema50-e.ema200)>0,3:e=>e.atrGem!=null&&e.atr>=e.atrGem,4:e=>e.atrGem!=null&&e.atr<e.atrGem,5:e=>e.volGem>0&&e.volume>=e.volGem,6:e=>e.volGem>0&&e.volume>=1.5*e.volGem,7:e=>e.rangeMediaan>0&&e.range>=.75*e.rangeMediaan,8:e=>e.rangeMediaan>0&&e.range<=1.5*e.rangeMediaan,10:e=>!N.some(t=>Math.abs(t-e.t)<=30*O.MIN),11:e=>e.deel>=.25,12:e=>e.deel>=.5,14:e=>e.h1===d(e),15:e=>e.h4===d(e)};
const B_={16:{be:.5},17:{be:1},18:{trail:true},19:{trailAtr:2},20:{helft:true},21:{slot:true}};
const RD={stop:0,doel:1,'sessie-einde':2,'einde koersen':3};let n=0,fout=0,var_=0,ergste=0;const ids=Object.keys(O.SESSIES);
for(let c=a;c<=z;c++)for(let s=0;s<NS;s++){if(s===9||(s>1&&c%5!==2))continue;for(let j=0;j<ND;j++){
  if(s>1&&j%3!==(s+c)%3)continue; // filters: per filter een derde van de doelen, basis en tweede instap volledig
  const J=O.naspelen(B,{id:ids[Math.floor(c/5)],schuif:O.VERSCHUIVING[c%5],doel:O.DOELEN[j],kosten,tweede:s===1,filter:F_[s],retest:s===13,beheer:B_[s],van:Date.UTC(+y0,0,1),tot:Date.UTC(+y1,11,31)},voor),R=C.get(c*NS*ND+s*ND+j)||[];
  var_++;if(J.length!==R.length){fout++;if(fout<8)console.log('aantal verschilt',c,s,j,J.length,R.length);continue}
  J.forEach((t,i)=>{const r=R[i];n++;const v=Math.abs(t.netto-r[4]);ergste=Math.max(ergste,v);if(Math.floor(t.in/1000)!==r[0]||Math.floor(t.uit/1000)!==r[1]||RD[t.reden]!==r[2]||t.richting!==r[3]||v>1e-3||Math.abs(t.risico-r[5])>1e-3){fout++;if(fout<8)console.log('trade verschilt',c,s,j,i,JSON.stringify(t),r.join(' '))}})}}
console.log('sessies',ses,'varianten',var_,'trades vergeleken',n,'verschillen',fout,'grootste verschil in netto $',ergste.toExponential(1));process.exit(fout?1:0);
