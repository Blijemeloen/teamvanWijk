const assert=require('node:assert/strict');
const {prep,phase}=require('./engP.cjs');
const {failed}=require('./p84.cjs');
const {summarize}=require('./p89.cjs');
const HR=3600000;
for(const step of [HR/4,HR/12]){
 const H=Array.from({length:26},(_,i)=>({t:i*HR,o:101,h:103,l:100,c:101}));
 Object.assign(H[7],{h:106,c:103});
 H[8].c=101;H[9].c=101;
 Object.assign(H[11],{h:107,c:106});
 Object.assign(H[12],{h:108,c:107});
 const M=H.flatMap(h=>Array.from({length:HR/step},(_,j)=>({...h,t:h.t+j*step})));
 const S=failed({tag:'T',init:()=>({a:H.map(()=>2)}),orders(B,i,c,acct){
  if(i<6||acct.pos.some(p=>p.tag==='T'))return [];
  return [{type:'stop',dir:1,px:102,sl:96,tag:'T'}];
 }},'twee');
 const P=prep([{M,H,S,groupExit:true,name:'XAU',w:1,cfg:{sf:0,com:0,swL:0}}]);
 for(const [mode,expected] of [['proef',11],['top',13],['dag',24],[null,11],['top',13]]){
  P.markets[0].reentry=mode;
  const book=[],events=[];
  phase(P,0,26*HR,10,{r:.5,netRisk:true,cost:'high',events,book,strictDays:true});
  assert.equal(book[0].group.exited,10*HR);
  assert.equal(book[1].t,expected*HR);
  if(mode==="proef"){assert(Math.abs(book[1].u-book[0].u/2*(1+(book[0].net+book[0].u*(book[0].close-book[0].e))/100))<1e-10);}
  assert.equal(book[0].t,7*HR);
  if(mode==='top')assert.equal(book[0].group.peak,106);
  const two=summarize(book.slice(0,2));
  assert.equal(two.same,+(mode!=='dag'));
 }
}
console.log('M5 en M15: halve herinstap, tijdstip, gelijk slot, dagwissel, telling en hergebruik van de motor OK');
