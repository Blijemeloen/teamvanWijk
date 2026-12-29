// Concept only. Run from concept-78. All changes to the harness are process-local.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const cost=process.argv[2],stage=process.argv[3],mode=process.argv[4]
assert(['high','x3'].includes(cost)&&['main','shift','keep'].includes(stage)&&mode==='resume')
const keep=stage==='keep', H=3600000
process.argv=[process.execPath,__filename,cost,'3.5','gaps',keep?'keten135':'pause','fine',keep?'':'both',stage==='shift'?'shift':'']
const p=require('./proef.cjs'),orig=p.phase,blocked=new Set(),hits=new Set()
const [active,fixed]=JSON.parse(fs.readFileSync('local187.json','utf8'))
const full=new Set(fixed),released=new Set()
for(const t of active){assert(full.has(t));blocked.add(t)}
const gold=new Set(p.P.originalGold.map(x=>x.t))
assert.equal(fixed.filter(t=>gold.has(t)).length,14139)
let attempts=0
p.phase=(P,k,end,target,opt)=>{
 assert(!opt.omit143)
 opt.omit143=(t,tag,dir)=>{
   if(tag!=='T'||dir!==1||!full.has(t))return false
   if(!blocked.has(t)){released.add(t);return false}
   hits.add(t);attempts++
   return true
 }
 return orig(P,k,end,target,opt)
}
if(keep){
 const read=fs.readFileSync
 const source=path.join(__dirname,'keten135-'+cost+'.jsonl')
 fs.readFileSync=function(f,...args){
   return read.call(fs,f===source?'run187-'+mode+'-main-'+cost+'.jsonl':f,...args)
 }
 require('./behoud107.cjs')
}else require('./stil103.cjs')
console.error(cost,stage,mode,{gold:gold.size,shielded:[...blocked].filter(t=>gold.has(t)).length,attempts,distinct:hits.size,released:released.size})
