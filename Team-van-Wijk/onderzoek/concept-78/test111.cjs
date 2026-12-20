const assert=require('node:assert/strict');
const {api,phase}=require('./motor.cjs');
const Q=900000;
function simulate(low1,low2,stopEntry=false,missing=false){
 const bar=i=>({t:i*Q,o:100,c:100,l:100,h:100});
 const g=[2,3,4,5].map(bar),b=[2,4].map(bar);
 g[2].l=low1;g[3].l=low2;
 if(stopEntry)g[3].h=101;
 b[1].l=99.25;b[1].h=b[1].c=100.75;
 if(missing)g.pop();
 const calls=[],checks=[],book=[],stats={dag:0,totaal:0};
 const markets=[g,b].map((M,i)=>({
  name:i?'BTC5':'XAU',w:1,cfg:{sf:0,com:0},syncUntil:i?6*Q:0,
  H:[bar(0),bar(4)],M,S:{init(){},orders(H,j){
   calls.push([i,j,checks.at(-1)]);
   if(j)return [];
   if(!i&&stopEntry)return [{dir:1,type:'stop',px:100.5,sl:99,tag:'T'}];
   return [{dir:1,type:'mkt',sl:99,tag:i?'B':'T'}];
  }}
 }));
 const {P}=api(markets);P.fineUntil=6*Q;
 P.hourAudit=require('./uren109.cjs').audit(P,6*Q,6*Q);
 phase(P,0,6*Q,10,{cost:'high',r:.9,stats,book,measure:t=>checks.push(t)});
 assert.deepEqual(checks,[3*Q,5*Q]);
 assert.deepEqual(calls,[[0,0,3*Q],[1,0,3*Q]]);
 assert.equal(book.length,2);
 return {gold:book.find(p=>p.tag==='T'),stats};
}
assert(Math.abs(simulate(100,99.25).stats.dag-1.35)<1e-8);
assert(Math.abs(simulate(99.25,100).stats.dag-1.35)<1e-8);
assert.equal(simulate(98,100,true).gold.close,100);
assert.equal(simulate(100,98).gold.close,99*(1-.00006));
assert.equal(simulate(98,100,false,true).gold.close,99*(1-.00006));
console.log('Beide kwartieren, stop vóór instap, BTC-dieptepunt, ontbrekend kwartier en uurgrens OK');
