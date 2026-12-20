const assert=require('node:assert/strict');
const {prep,phase}=require('./motor.cjs');
const {ruimte}=require('./bescherming.cjs');
for(const dir of [1,-1]){
 const sl=100-dir;
 const H=[100,100,100-8*dir].map((x,i)=>({t:i*3600000,o:x,c:x,h:x,l:x}));
 const S={init(){},orders(B,i){return i?[]:[{type:'mkt',dir,sl,tag:'T'}]}};
 const P=prep([{name:'XAU',H,M:H,S,w:1,cfg:{com:0,sf:0}}]);
 const stats={dag:0,totaal:0,maxRisico:0,beperkt:0,gaps:0};
 const out=phase(P,0,3*3600000,10,{r:.8,cost:'high',netRisk:true,guard:true,stats,gaps:true,strictDays:true});
 assert.equal(out.why,'dag');
 assert.equal(stats.gaps,1);
 assert(stats.dag>5);
 assert(ruimte(100,100,[{e:100,sl,d:dir,u:.8}],.00006)>3);
}
console.log('Koerssprong voorbij stop herkend als dagverlies bij koop en verkoop');
const fs=require('node:fs');
const read=f=>fs.readFileSync(__dirname+'/'+f+'.jsonl','utf8').trim().split('\n').map(l=>JSON.parse(l));
const data=read('gaps');
assert.equal(new Set(data.map(v=>v.cost+v.y)).size,8);
for(const cost of ['high','x3']){
 const rows=data.filter(v=>v.cost===cost);
 assert.equal(rows.length,4);
 for(const v of rows){
  const orig=read(cost).find(r=>r.y===v.y&&r.cap===v.cap);
  for(const key of ['ok','uitval','rendement'])assert.deepEqual(v[key],orig[key]);
  for(const stats of [v.challenge,v.jaar])assert(stats.dag<5&&stats.totaal<10&&stats.maxRisico<=.9);
 }
 console.log(cost,rows.map(r=>r.ok).join('/'),'jaarposities voorbij stop',rows.reduce((a,b)=>a+b.jaar.gaps,0));
}
