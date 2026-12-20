// Controleer de nieuwe nulmeting tegen ronde 32 en tel de tijdsuitval na.
const fs=require('node:fs'),assert=require('node:assert/strict');
function rows(n){
 return fs.readFileSync(__dirname+'/p'+n+'-resultaat.txt','utf8').trim().split('\n')
  .filter(l=>/^202[3456] /.test(l)).map(l=>({y:+l.slice(0,4),...JSON.parse(l.slice(5))}));
}
const base=rows(51),r=rows(52),g=rows(54);
assert.equal(base.length,8);
assert.equal(r.length,32);
assert.equal(g.length,16);
for(let i=0;i<8;i++){
 const {peaks,...other}=r[(i>>2)*16+i%4];
 assert.deepEqual(other,base[i]);
}
for(const [kind,list] of [['mix',r],['goud',g]]){
 for(let i=0;i<list.length;i+=4){
  const years=list.slice(i,i+4);
  const sum=[0,0,0,0];let late=0;
  years.forEach(({y,ok,why,peaks},j)=>{
   assert.equal(y,2023+j);
   assert.equal(ok+Object.values(why).reduce((a,b)=>a+b,0),61);
   const gap=(why['f1-tijd']||0)-peaks.reduce((a,b)=>a+b,0);
   assert(gap>=0);
   late+=gap;
   peaks.forEach((v,k)=>sum[k]+=v);
  });
  console.log(kind,i/4+1,'minimum',Math.min(...years.map(x=>x.ok)),'piekgroepen',sum.join('/'),'te laat voor fase 2',late);
 }
}
