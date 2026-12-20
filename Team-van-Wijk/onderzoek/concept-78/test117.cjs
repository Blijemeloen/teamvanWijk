const assert=require('node:assert/strict');
const {apply}=require('./zij116.cjs');
const stats={edits:0};
for(const dir of [-1,1]){
 const order={tag:'A',dir,type:'mkt',sl:100-2*dir,tp:100+16*dir,risk:.8};
 const group=[order,{...order,tp:100+2*dir},{...order,tag:'T'}];
 const f=(target,zone)=>apply('cap2',group,{target,pos:[]},zone,{c:100},stats);
 assert.deepEqual(f(10,{}),[{...order,tp:100+4*dir},...group.slice(1)]);
 assert.equal(f(5,{}),group);
 assert.equal(f(10,null),group);
 assert.equal(order.tp,100+16*dir);
}
assert.equal(stats.edits,2);
console.log('Beide richtingen, doel alleen inkorten, stop en fase 2 ongewijzigd OK');
