// Concept 150. Gevoeligheid voor de resolutie van het gerapporteerde spreadveld.
// Geen tickspread of nieuwe uitvoerbare strategie. Toets met eerste M5 en met maximum.
const assert=require('node:assert/strict');
const M=300000;
function replace(quarters,raw,mode){
 assert(['open150','stress150'].includes(mode));
 const map=new Map(raw.map(b=>[b.t,b]));
 assert(map.size===raw.length);
 const s={mode,quarters:quarters.length,complete:0,partial:0,missingFirst:0,firstHigher:0,firstLower:0,
          minDifferent:0,adjusted:0,rawUnused:0};
 for(const b of quarters){
  const bars=[0,1,2].map(j=>map.get(b.t+j*M));
  if(!bars[0])s.missingFirst++;
  else if(bars[0].sp>b.sp)s.firstHigher++;
  else if(bars[0].sp<b.sp)s.firstLower++;
  if(bars.some(x=>!x)){s.partial++;continue}
  assert(bars.every(x=>Number.isFinite(x.sp)&&x.sp>=0));
  assert(bars[0].o===b.o&&bars[2].c===b.c&&Math.max(...bars.map(x=>x.h))===b.h&&
    Math.min(...bars.map(x=>x.l))===b.l&&bars.reduce((v,r)=>v+r.v,0)===b.v);
  for(const x of bars)map.delete(x.t);
  s.complete++;
  const values=bars.map(x=>x.sp);
  if(Math.min(...values)!==b.sp)s.minDifferent++;
  const next=mode==='open150'?values[0]:Math.max(...values);
  if(Math.max(8,b.sp)!==Math.max(8,next))s.adjusted++;
  b.sp=next;
 }
 s.rawUnused=map.size;
 assert(s.complete*3+s.rawUnused===raw.length);
 return s;
}
module.exports={replace};
if(require.main===module){
 const rows=[12,10,20].map((sp,j)=>({t:j*M,o:1,h:2,l:1,c:2,v:1,sp}));
 const q={...rows[0],v:3,sp:10};
 for(const mode of ['open150','stress150']){
  const test={...q},s=replace([test],rows,mode);
  assert.equal(test.sp,mode==='open150'?12:20);
  assert.equal(s.adjusted,1);
  const gap={...q};
  assert.equal(replace([gap],rows.slice(1),mode).missingFirst,1);
  assert.equal(gap.sp,10);
 }
 console.log('Eerste, zwaarste en ontbrekende vijfminutenbalk OK');
}
