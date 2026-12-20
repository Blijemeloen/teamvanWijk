const assert=require('node:assert/strict');
const {setup,attach}=require('./verschil108.cjs');
const HR=3600000;
const make=()=>({
 H:Array.from({length:26},(_,i)=>({t:i*HR,c:100,h:101,l:99})),
 M:Array.from({length:26*4},(_,i)=>({t:i*HR/4}))
});
const g=make(),b=make();
b.H[25]={t:25*HR,c:98,l:97,h:99};
assert.equal(setup(g,b,0)[25],null);
g.H[25].c=101;
assert.deepEqual(setup(g,b,0)[25],{px:98,dist:4});
for(const mode of ['door','terug']){
 attach({markets:[g,b]},mode,0,{orders:()=>[]});
 const [x]=b.S.orders(b.H,25,null,{target:10,pos:[]});
 assert.equal(x.dir,mode==='door'?-1:1);
 assert.equal((x.tp-98)/(98-x.sl),3);
 assert.deepEqual(b.S.orders(b.H,25,null,{target:5,pos:[]}),[]);
 assert.deepEqual(b.S.orders(b.H,25,null,{target:10,pos:[{tag:'B'}]}),[]);
}
g.M.pop();
assert.equal(setup(g,b,0)[25],null);
console.log('Richting, bereik, fase, bestaande positie en onvolledig uur OK');
