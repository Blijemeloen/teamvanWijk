// Concept only. Run from concept-78. All changes to the harness are process-local.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const cost=process.argv[2],stage=process.argv[3],mode=process.argv[4]
assert(['high','x3'].includes(cost)&&['main','shift','keep'].includes(stage)&&['control','block'].includes(mode))
const keep=stage==='keep', H=3600000
process.argv=[process.execPath,__filename,cost,'3.5','gaps',keep?'keten135':'pause','fine',keep?'':'both',stage==='shift'?'shift':'']
const p=require('./proef.cjs'),orig=p.phase,blocked=new Set(),hits=new Set()
const signals=JSON.parse(fs.readFileSync('local186.json','utf8'))
for(const t of signals)for(let j=0;j<16;j++)blocked.add(t+j*H/4)
const gold=new Set(p.P.originalGold.map(x=>x.t))
assert(signals.every(t=>gold.has(t-H/4)))
let attempts=0
p.phase=(P,k,end,target,opt)=>{
 assert(!opt.omit143)
 opt.omit143=(t,tag,dir)=>{
   if(tag!=='T'||dir!==1||!blocked.has(t))return false
   hits.add(t);attempts++
   return mode==='block'
 }
 return orig(P,k,end,target,opt)
}
if(keep){
 const read=fs.readFileSync
 const source=path.join(__dirname,'keten135-'+cost+'.jsonl')
 fs.readFileSync=function(f,...args){
   return read.call(fs,f===source?'run186-'+mode+'-main-'+cost+'.jsonl':f,...args)
 }
 require('./behoud107.cjs')
}else require('./stil103.cjs')
console.error(cost,stage,mode,{gold:gold.size,shielded:[...blocked].filter(t=>gold.has(t)).length,attempts,distinct:hits.size})
