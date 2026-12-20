const fs=require('node:fs'),assert=require('node:assert/strict');
const modes=['M15','M5','target','cap','both'];
function load(m){
 const rows=fs.readFileSync(process.argv[2]+'/'+m+'.jsonl','utf8').trim().split('\n').filter(l=>l.startsWith('{')).map(l=>JSON.parse(l));
 assert.equal(rows.length,244);
 assert.equal(new Set(rows.map(r=>r.t0)).size,244);
 return rows;
}
const [slow,fast,target,cap,both]=modes.map(load);
const slot=t=>Math.floor(t/900000);
function diff(a,b){
 for(let i=0;i<Math.max(a.length,b.length);i++){
  const x=a[i],y=b[i];
  if(!x||!y)return 'einde';
  if(x[0]!==y[0]||slot(x[1])!==slot(y[1])||x[2]!==y[2])return x[2]+'/'+y[2];
  if(x[3]!==y[3])return x[2]+'-tag/factor';
  if(x[4]!==y[4])return x[2]+'-prijs';
  if(x[5]!==y[5])return 'omvang';
 }
 return 'gelijk';
}
for(let j=0;j<4;j++){
 const tally={},switches=[],total=[0,0,0,0,0];let extra=0,lost=0;
 for(let i=61*j;i<61*j+61;i++){
  const rows=[slow[i],fast[i],target[i],cap[i],both[i]];
  rows.forEach((v,k)=>{assert.equal(v.t0,rows[0].t0);total[k]+=+v.ok});
  if(slow[i].ok===fast[i].ok)continue;
  if(fast[i].ok)extra++;else lost++;
  const reason=diff(slow[i].events,fast[i].events);
  tally[reason]=(tally[reason]||0)+1;
  switches.push(new Date(slow[i].t0).toISOString().slice(5,10)+'='+rows.map(r=>+r.ok).join(''));
 }
 assert.equal(total[0],[9,6,40,16][j]);
 assert.equal(total[1],[11,14,43,16][j]);
 console.log(2023+j,JSON.stringify({total,extra,lost,tally,switches}));
}
