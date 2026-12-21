// Concept 139. Na zes volledige uren eenmalig het risico van een zwakke uitbraak terugnemen.
const H=3600000,DAY=24*H;
function tighten(B,i,p,normal,start,counter,full){
 const when=B[i].t+H;
 if(p.tag!=='T'||p.d!==1||when<start||when>=start+10*DAY||i<5)return normal;
 const first=Math.ceil(p.t/H)*H;
 if(when!==first+6*H||B[i].c>=p.e)return normal;
 for(let j=0;j<6;j++)if(B[i-j].t!==when-(1+j)*H||!full.has(B[i-j].t))return normal;
 const sl=Math.min(B[i].l,B[i-1].l,B[i-2].l);
 if(!(sl>Math.max(p.sl,normal??-Infinity)&&sl<B[i].c))return normal;
 counter.edits++;counter.times.push(when);
 return sl;
}
function attach(m,start,counter,times){
 const old=m.S;
 counter.times=[];
 m.complete139??=new Set(m.H.filter(b=>[0,1,2,3].every(k=>times.has(b.t+k*H/4))).map(b=>b.t));
 m.S={...old,manage(B,i,p,c){
  const usual=old.manage(B,i,p,c);
  return tighten(B,i,p,usual,start,counter,m.complete139);
 }};
 return ()=>{m.S=old};
}
module.exports={attach,tighten};
if(require.main===module){
 const a=require('node:assert/strict');
 const bars=Array.from({length:8},(_,i)=>({t:i*H,c:100,l:95+i/2}));
 const full=new Set(bars.map(x=>x.t)),counter={edits:0,times:[]};
 const p={t:900000,tag:'T',d:1,e:101,sl:92};
 const f=(i,x={},ns=94,start=0)=>tighten(bars,i,{...p,...x},ns,start,counter,full);
 a.equal(f(5),94);a.equal(f(6),97);a.equal(f(7),94);
 a.equal(f(6,{sl:98}),94);a.equal(f(6,{},99),99);
 a.equal(f(6,{e:99}),94);a.equal(f(6,{tag:'A'}),94);
 a.equal(f(6,{},94,7*H-10*DAY),94);
 full.delete(4*H);a.equal(f(6),94);
 a.deepEqual(counter,{edits:1,times:[7*H]});
 console.log('Uurgrens, onvolledig venster, richting, bestaande stop en verval OK');
}
