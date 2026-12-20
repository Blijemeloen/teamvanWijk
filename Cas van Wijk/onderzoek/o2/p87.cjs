const assert=require('node:assert/strict');
const {prep,phase}=require('./engP.cjs'),{failed}=require('./p84.cjs');
const HR=3600000;
for(const step of [HR/4,HR/12])for(const gap of [0,HR*2]){
 const H=Array.from({length:10},(_,i)=>({t:i*HR+(i===9?gap:0),o:100,c:100,l:99,h:101}));
 Object.assign(H[7],{o:100,h:104,l:100,c:103});
 Object.assign(H[8],{o:103,h:105,l:100,c:101});
 Object.assign(H[9],{o:98,h:99,l:96,c:97});
 const M=H.flatMap(h=>Array.from({length:HR/step},(_,j)=>({...h,t:h.t+j*step})));
 const S=failed({tag:'T',init:()=>({a:H.map(()=>2)}),orders(B,i){
  return i===6||i===7?[{type:'stop',dir:1,px:i===6?102:104,sl:95,tag:'T'}]:[];
 }},'een');
 const P=prep([{M,H,S,groupExit:true,name:'XAU',w:1,cfg:{sf:0,com:0}}]);
 const events=[],book=[];
 phase(P,0,13*HR,10,{r:.5,netRisk:true,cost:'high',events,book,strictDays:true});
 assert.equal(book.length,2);
 assert.equal(book[0].group,book[1].group);
 assert.equal(book[1].group.level,102);
 assert.deepEqual(events.map(e=>e[2]),['in','in','terugval','terugval']);
 for(const e of events.slice(2)){
  assert.equal(e[1],9*HR+gap);
  assert.equal(e[4],98*(1-.00006));
 }
}
console.log('M15 en M5: twee posities gesloten op de volgende opening inclusief slip, ook na pauze');
