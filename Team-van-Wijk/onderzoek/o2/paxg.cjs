// PAXG-uurbalken (Binance) als goudbenadering na 2025-06. Tijd -> servertijd van de XAU-reeks (UTC+2/+3: EU-zomertijd).
const fs=require('fs'),P=require('./paden.cjs').DATA;const HR=36e5,DAY=864e5;
const euDST=t=>{const y=new Date(t).getUTCFullYear();const ls=(m)=>{const d=new Date(Date.UTC(y,m+1,0,1));d.setUTCDate(d.getUTCDate()-d.getUTCDay());return d.getTime()};return t>=ls(2)&&t<ls(9)};
function paxg(){const out=[];for(const l of fs.readFileSync(P+'paxg_h1_raw.csv','utf8').trim().split('\n')){const x=l.split(',');let t=+x[0];if(t>1e14)t=Math.floor(t/1000);
 const ts=t+(euDST(t)?3:2)*HR;out.push({t:ts,o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5]})}return out.sort((a,b)=>a.t-b.t)}
function xau(){const out=[];for(const l of fs.readFileSync(P+'fz_XAU_1h_data.csv','utf8').trim().split('\n').slice(1)){const [d,o,h,lo,c]=l.split(';');const t=Date.UTC(+d.slice(0,4),+d.slice(5,7)-1,+d.slice(8,10),+d.slice(11,13));if(t<Date.UTC(2021,0,1))continue;out.push({t,o:+o,h:+h,l:+lo,c:+c})}return out}
module.exports={paxg,xau,HR,DAY};
if(require.main===module){const A=xau(),Pg=paxg();const m=new Map(Pg.map(b=>[b.t,b]));let n=0,sx=0,sy=0,sxx=0,syy=0,sxy=0,rs=[],rr=[],prev=null;
 for(const b of A){if(b.t<Date.UTC(2023,0,1))continue;const p=m.get(b.t);if(!p){prev=null;continue}rs.push(p.c/b.c);rr.push((p.h-p.l)/(b.h-b.l||1e-9));if(prev){const x=Math.log(b.c/prev[0]),y=Math.log(p.c/prev[1]);n++;sx+=x;sy+=y;sxx+=x*x;syy+=y*y;sxy+=x*y}prev=[b.c,p.c]}
 const q=(a,p)=>{a=a.slice().sort((x,y)=>x-y);return a[Math.floor(p*(a.length-1))]};const cor=(sxy/n-sx*sy/n/n)/Math.sqrt((sxx/n-(sx/n)**2)*(syy/n-(sy/n)**2));
 console.log('overlap uren',rs.length,'corr uurrendement',cor.toFixed(3),'| PAXG/XAU p5/p50/p95',q(rs,.05).toFixed(4),q(rs,.5).toFixed(4),q(rs,.95).toFixed(4),'| range-ratio p50',q(rr,.5).toFixed(2),'gem',(rr.reduce((a,b)=>a+b,0)/rr.length).toFixed(2));
 // uren-dekking: welke uur van de week heeft XAU
 console.log('XAU laatste',new Date(A.at(-1).t).toISOString(),'PAXG laatste',new Date(Pg.at(-1).t).toISOString());
 // gaten in PAXG
 let gaps=0;for(let i=1;i<Pg.length;i++)if(Pg[i].t-Pg[i-1].t>HR)gaps++;console.log('PAXG gaten',gaps,'uren',Pg.length);}
