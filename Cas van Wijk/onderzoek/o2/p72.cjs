// Controle bij het raken van een order, vóór omvang en kosten.
// Andere goudregels vergelijken. Dezelfde trend mag nog steeds uitbreiden.
const assert=require('node:assert/strict');
function skip(mode,od,pos,mi){
 assert(['tegen','mee','apart'].includes(mode));
 return pos.some(p=>p.m===mi&&p.tag!==od.tag&&
   (mode==='apart'||(mode==='mee'?p.d===od.dir:p.d!==od.dir)));
}
module.exports={skip};
if(require.main===module){
 const t={tag:'T',dir:1},open=[{tag:'T',d:1,m:0},{tag:'V',d:-1,m:1}];
 for(const m of ['tegen','mee','apart'])assert(!skip(m,t,open,0));
 for(const dir of [1,-1]){
  const a={tag:'A',dir};
  assert.equal(skip('tegen',a,open,0),dir===-1);
  assert.equal(skip('mee',a,open,0),dir===1);
  assert(skip('apart',a,open,0));
  assert(!skip('apart',a,[],0));
 }
 console.log('Richting, andere markt, lege portefeuille en trenduitbreiding OK');
}
