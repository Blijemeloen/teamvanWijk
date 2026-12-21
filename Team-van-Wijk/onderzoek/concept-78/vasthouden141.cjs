// Concept 141. Na twee volledige uursloten met minimaal 1R de stop op instap.
const H=3600000,DAY=24*H;
function adjust(b,p,normal,start,counter,full){
 const when=b.t+H;
 if(p.tag!=='A'||when>=start+10*DAY||p.t>b.t||p.t<start)return normal;
 const r=p.initial141;
 if(!(r>0&&full.has(b.t)&&p.d*(b.c-p.e)>=r)){
  p.x.last141=null;return normal;
 }
 const ready=p.x.last141===b.t-H;
 p.x.last141=b.t;
 if(!ready||p.d*(p.e-p.sl)<=0||normal!=null&&p.d*(p.e-normal)<=0)return normal;
 counter.edits++;counter.times.push(when);
 return p.e;
}
function attach(m,start,counter,times){
 const old=m.S;
 counter.times=[];
 m.complete141??=new Set(m.H.filter(b=>[0,1,2,3].every(k=>times.has(b.t+k*H/4))).map(b=>b.t));
 m.S={...old,manage(B,i,p,c){
  const usual=old.manage(B,i,p,c);
  return adjust(B[i],p,usual,start,counter,m.complete141);
 }};
 return ()=>{m.S=old};
}
module.exports={attach,adjust};
if(require.main===module){
 const a=require('node:assert/strict');
 for(const d of [1,-1]){
  const p={tag:'A',d,e:100,t:H/4,initial141:2,sl:100-2*d,x:{}};
  const full=new Set([0,H,2*H,3*H,5*H,6*H]),counter={edits:0,times:[]};
  const f=(k,r=1,s=null)=>adjust({t:k*H,c:100+r*2*d},p,s,0,counter,full);
  a.equal(f(0),null);a.equal(f(1),null);a.equal(f(2,.9),null);a.equal(f(3),null);
  a.equal(f(4),null);a.equal(f(5),null);a.equal(f(6),100);
  p.x.last141=5*H;a.equal(f(6,1,100+d),100+d);
  a.equal(counter.edits,1);
 }
 console.log('Instapuur, twee gesloten uren, ontbrekende balken en bestaande stops OK');
}
