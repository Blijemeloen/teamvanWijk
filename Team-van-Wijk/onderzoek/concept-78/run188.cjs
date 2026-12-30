// Concept only. Run from concept-78. All changes to the harness are process-local.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const cost=process.argv[2],stage=process.argv[3],mode=process.argv[4]
assert(['high','x3'].includes(cost)&&['main','shift','keep'].includes(stage)&&mode==='cap')
const keep=stage==='keep', H=3600000
process.argv=[process.execPath,__filename,cost,'3.5','gaps',keep?'keten135':'pause','fine',keep?'':'both',stage==='shift'?'shift':'']
const planner=require('./vooraf89.cjs'),normal=planner.plan
const {evaluate}=require('./stapel188.cjs')
const stats={plans:0,adds:0,rejected:0,dates:new Set()}
planner.plan=ctx=>{normal(ctx);evaluate(ctx,stats)}
if(keep){
 const read=fs.readFileSync
 const source=path.join(__dirname,'keten135-'+cost+'.jsonl')
 fs.readFileSync=function(f,...args){
   return read.call(fs,f===source?'run188-'+mode+'-main-'+cost+'.jsonl':f,...args)
 }
 require('./behoud107.cjs')
}else require('./stil103.cjs')
console.error(JSON.stringify({stage,cost,...stats,dates:stats.dates.size}))
