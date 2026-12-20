const assert=require('node:assert/strict');
const {signal}=require('./herstel101.cjs');
const B=Array.from({length:25},(_,i)=>({t:i*3600000,l:90,h:110,c:98,o:99}));
Object.assign(B[24],{l:105,h:111,o:110,c:108});
assert.equal(signal(B,24,'rand').dir,-1);
Object.assign(B[24],{l:89,h:95,o:90,c:92});
assert.equal(signal(B,24,'rand').dir,1);
for(const b of B.slice(0,12)){b.h+=10;b.l+=10}
Object.assign(B[24],{l:97,h:101,o:100,c:98});
assert.equal(signal(B,24,'daling').dir,-1);
assert.equal(signal(B,24,'rand'),null);
B[0].t-=3600000;
assert.equal(signal(B,24,'daling'),null);
console.log('Beide richtingen, daling en onderbreking OK');
