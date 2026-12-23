// Ronde 108 (TVW-ORB): koersen klaarzetten als binaire bestanden in UTC. node orb/balken.cjs <OANDA XAU_M5.csv> <uitmap> [map met ticks <maand>.bin]
// M5.bar = OANDA t/m 2022 + MT5 van Cas vanaf 2023; OA.bar = alleen OANDA. Record: t(ms UTC) o h l c (bied) v s(spread in $), 7 x float64.
// Met tickmap: ticks met de spread van de broker (midden van het tickbestand -/+ halve brokerspread) in <uitmap>/tb/<maand>.bin: int64 t, int32 bied, int32 laat (duizendsten).
const fs=require('fs'),path=require('path');const {load}=require('../o2/mt5.cjs');
const HR=36e5,DAY=864e5;
const zondag=(y,m,n)=>{const w=new Date(Date.UTC(y,m,1)).getUTCDay();return Date.UTC(y,m,1+(7-w)%7+7*(n-1))};
const nyOff=t=>{const y=new Date(t).getUTCFullYear();return t>=zondag(y,2,2)+7*HR&&t<zondag(y,10,1)+6*HR?-4:-5};
const utc=t=>t-(nyOff(t-2*HR)+7)*HR; // servertijd = New York + 7 uur
const [bron,uit,tikmap]=process.argv.slice(2);
const oud=[];for(const l of fs.readFileSync(bron,'latin1').split('\n')){if(!l)continue;const x=l.split(',').map(Number),s=.00004*x[4],h=s/2;oud.push([utc(x[0]),x[1]-h,x[2]-h,x[3]-h,x[4]-h,x[5],s])}
const mt=load('M5').map(b=>[utc(b.t),b.o,b.h,b.l,b.c,b.v,Math.max(b.sp||0,8)/100]);
const schrijf=(n,B)=>{let fout=0;for(let i=1;i<B.length;i++){if(B[i][0]<=B[i-1][0])fout++;if(!(B[i][2]>=Math.max(B[i][1],B[i][4])&&B[i][3]<=Math.min(B[i][1],B[i][4])))fout++}const a=new Float64Array(B.length*7);B.forEach((b,i)=>a.set(b,i*7));fs.writeFileSync(path.join(uit,n+'.bar'),Buffer.from(a.buffer));console.log(n,'balken',B.length,'van',new Date(B[0][0]).toISOString(),'tot',new Date(B.at(-1)[0]).toISOString(),'fouten',fout)};
if(!tikmap){schrijf('M5',[...oud.filter(b=>b[0]<mt[0][0]),...mt]);schrijf('OA',oud)}
else{const S=new Map(mt.map(b=>[b[0],b[6]]));fs.mkdirSync(path.join(uit,'tb'),{recursive:true});const deel=(process.env.DEEL||'0/1').split('/').map(Number);
 fs.readdirSync(tikmap).filter(f=>f.endsWith('.bin')).sort().forEach((f,i)=>{if(i%deel[1]!==deel[0])return;const b=fs.readFileSync(path.join(tikmap,f)),n=b.length/16,I=new Int32Array(b.buffer,b.byteOffset,b.length/4),T=new BigInt64Array(b.buffer,b.byteOffset,b.length/8);let cur=-1,s=0,geen=0;
  for(let k=0;k<n;k++){const lo=I[k*4]>>>0,t=I[k*4+1]*4294967296+lo,m=Math.floor(t/3e5);const mid=(I[k*4+2]+I[k*4+3])/2;if(m!==cur){cur=m;const x=S.get(m*3e5);if(x==null)geen++;s=1000*(x??.00004*mid/1000)}
   const bied=Math.round(mid-s/2);I[k*4+2]=bied;I[k*4+3]=bied+Math.max(1,Math.round(s))}
  fs.writeFileSync(path.join(uit,'tb',f),b);if(+f.slice(5,7)%6===0)console.log(f,'ticks',n,'M5-balken zonder MT5-spread',geen)})}
