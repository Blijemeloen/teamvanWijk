// Concept voor simulatie. Bedragen in procentpunten van de beginrekening.
function ruimte(bal,ref,pos,slip){
 let naStops=bal;
 for(const p of pos){
  if(!(p.sl>0&&p.u>0&&Math.abs(p.d)===1))return 0;
  naStops+=p.u*(p.d*(p.sl-p.e)-p.sl*slip);
 }
 // Eén procentpunt reserve tot beide verliesgrenzen.
 return Math.max(0,naStops-Math.max(ref-4,91));
}
module.exports={ruimte};
if(require.main===module){
 const a=require('node:assert/strict');
 a.equal(ruimte(100,100,[],0),4);
 a.equal(ruimte(96,100,[],0),0);
 a.equal(ruimte(92,92,[],0),1);
 a.equal(ruimte(110,113,[],0),1);
 for(const d of [1,-1]){
  const p={e:100,sl:100-2*d,d,u:1};
  a(Math.abs(ruimte(100,100,[p],.0001)-(2-.0001*p.sl))<1e-10);
  a.equal(ruimte(100,100,[p,p],.0001),0);
  a.equal(ruimte(100,100,[{...p,sl:0}],0),0);
 }
 console.log('Daggrens, totaalgrens, ontbrekende stop, koop, verkoop en gecombineerde posities OK');
}
