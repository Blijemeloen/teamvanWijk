// Beslis bij opening van de uitvoeringsbalk, uitsluitend met tijdstempels t/m nu.
const assert=require('node:assert/strict');
const HR=3600000;
function coverage({H,M,name},mode){
 assert(['XAU','BTC5'].includes(name));
 assert(['vorig',1,3,6].includes(mode));
 const cut=name==='BTC5'?Date.UTC(2024,0,23,6,15):0;
 const hours=new Set(H.map(b=>b.t)),seen=new Set();
 const ready=new Uint8Array(M.length);
 function complete(h){
  if(!hours.has(h)||h<cut&&cut<h+HR)return false;
  const step=h<cut?HR/2:HR/4;
  for(let t=h;t<h+HR;t+=step)if(!seen.has(t))return false;
  return true;
 }
 let last;
 for(const [j,{t}] of M.entries()){
  const h=Math.floor(t/HR)*HR;
  if(j&&M[j-1].t<h)last=Math.floor(M[j-1].t/HR)*HR;
  let ok=mode==='vorig'?complete(last):true;
  if(mode!=='vorig')for(let n=1;n<=mode;n++)ok=ok&&complete(h-n*HR);
  for(let u=h;u<t;u+=h<cut?HR/2:HR/4)ok=ok&&seen.has(u);
  ready[j]=+ok;
  seen.add(t);
 }
 return ready;
}
module.exports={coverage};
if(require.main===module){
 const bars=a=>a.map(i=>({t:i*HR/4}));
 const m={name:'XAU',H:bars([0,4,8,16]),M:bars([0,1,2,3,4,6,7,8,9,10,11,16])};
 assert.deepEqual([...coverage(m,1)],[0,0,0,0,1,0,0,0,0,0,0,0]);
 assert.equal(coverage(m,'vorig').at(-1),1);
 for(const mode of ['vorig',1,3,6])for(let n=1;n<=m.M.length;n++){
  const t=m.M[n-1].t;
  assert.deepEqual(coverage({...m,M:m.M.slice(0,n),H:m.H.filter(b=>b.t+HR<=t)},mode),coverage(m,mode).slice(0,n));
 }
 console.log('Ontbrekende balk, onderbreking en afkappen OK');
}
