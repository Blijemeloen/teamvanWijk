// Concept only. Run from concept-78. All changes to the harness are process-local.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const cost=process.argv[2],stage=process.argv[3],mode=process.argv[4]
assert(['high','x3'].includes(cost)&&['main','shift','keep'].includes(stage)&&mode==='pause')
const keep=stage==='keep'
process.argv=[process.execPath,__filename,cost,'3.5','gaps',keep?'keten135':'pause','fine',keep?'':'both',stage==='shift'?'shift':'']
const planner=require('./vooraf89.cjs'),normal=planner.plan
const stop=require('./pauze189.cjs')
const stats={triggers:0,cancelled:0,days:new Set(),times:new Set()}
const p=require('./proef.cjs'),orig=p.phase
p.phase=(P,k,end,target,opt)=>{
 opt.book??=[]
 return orig(P,k,end,target,opt)
}
planner.plan=ctx=>{normal(ctx);stop(ctx,stats)}
if(keep){
 const read=fs.readFileSync
 const source=path.join(__dirname,'keten135-'+cost+'.jsonl')
 fs.readFileSync=function(f,...args){
   return read.call(fs,f===source?'run189-'+mode+'-main-'+cost+'.jsonl':f,...args)
 }
 require('./behoud107.cjs')
}else require('./stil103.cjs')
console.error(JSON.stringify({stage,cost,...stats,times:stats.times.size,days:stats.days.size}))
