// Ronde 93: patroonsignalen als extra onderdeel. sig = {markt:[uur-t van de signaalbalk,...]}, alleen koop, stop 2 ATR(48), uit na X uur.
const fs=require('fs');const HR=36e5;
function pattern(file,mkt,X=24){const T=new Set(JSON.parse(fs.readFileSync(file,'utf8'))[mkt]||[]),tag='P';
 return {tag,init(B){const a=new Float64Array(B.length);let s=0;const q=[];for(let i=1;i<B.length;i++){const tr=Math.max(B[i].h,B[i-1].c)-Math.min(B[i].l,B[i-1].c);q.push(tr);s+=tr;if(q.length>48)s-=q.shift();if(q.length===48)a[i]=s/48}return {a,ix:new Map(B.map((b,i)=>[b.t,i]))}},
  orders(B,i,c,acct){const a=c.a[i];if(!T.has(B[i].t)||!(a>0)||acct.pos.some(p=>p.tag===tag))return [];return [{dir:1,type:'mkt',sl:B[i].c-2*a,tag}]},
  manage(){return null},
  exit(B,i,p,c){if(p.tag!==tag)return false;const k=c.ix.get(Math.floor(p.t/HR)*HR);return k!=null&&i-k>=X-1}}}
module.exports={pattern};
