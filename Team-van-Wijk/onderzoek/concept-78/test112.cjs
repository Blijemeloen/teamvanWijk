const assert=require('node:assert/strict');
const {plan}=require('./vooraf89.cjs');
const {attach}=require('./uitbreiding112.cjs');
const C=require('./motor.cjs').CM.high;
function check(bal,normal=false){
 const m={w:1,cfg:{com:.00003},_s:.1};
 const extra={dir:1,px:101,type:'stop',sl:99,risk:.4,extension:true};
 const list=[extra];
 if(normal)list.push({...extra,extension:false});
 const stats={maxRisico:0,beperkt:0,denied:0};
 plan({orders:[list],markets:[m],lastC:[100],bal,ref:bal,pos:[],C,
  o:{stats,r:1,sz:()=>100/bal,extend:true},t:10,target:10});
 if(normal)assert(list[1].plan);
 return extra;
}
assert(!check(100.3).plan);
assert(check(100.5).plan);
assert(!check(100.5,true).plan);
assert(check(101,true).plan);
for(const i of [0,1]){
 const m={w:i?.5:1,S:{orders:()=>[]}};
 attach(m,i);
 const pos=Array.from({length:i?3:4},()=>({d:1,ent:100,tag:i?'B':'T'}));
 const order=target=>m.S.orders(Array(49).fill({c:100,l:99,h:101}),48,null,{target,pos});
 assert.equal(order(10)[0].risk*m.w,.4);
 assert.equal(order(5).length,0);
 pos[0].extension=true;
 assert.equal(order(10).length,0);
}
console.log('Stopwaarde, reserveringsvolgorde, maximaal één uitbreiding en fasebeperking OK');
