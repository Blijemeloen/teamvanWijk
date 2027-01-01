// Concept only. Run from concept-78. All changes to the harness are process-local.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const cost=process.argv[2],stage=process.argv[3],mode=process.argv[4]
assert(['high','x3'].includes(cost)&&['main','shift','keep'].includes(stage)&&['half','base'].includes(mode))
const keep=stage==='keep'
process.argv=[process.execPath,__filename,cost,'3.5','gaps',keep?'keten135':'pause','fine',keep?'':'both',stage==='shift'?'shift':'']
const planner=require('./vooraf89.cjs'),normal=planner.plan
const reduce=require('./herstart190.cjs')
const stats={reduced:[0,0],gaps:[]}
const p=require('./proef.cjs'),orig=p.phase
p.phase=(P,k,end,target,opt)=>{
 opt.book??=[]
 const r=orig(P,k,end,target,opt)
 if(stage==='main'&&[10,5].includes(target)&&!opt.continueAfterTarget){
  const day=t=>Math.floor(t/86400000)
  const start=day(P.T[k]),finish=day(r.res===1?r.t:end-1)
  const days=new Set(opt.book.map(x=>day(x.t)))
  let gap=0,longest=0
  for(let i=start;i<=finish;i++){
   gap=days.has(i)?0:gap+1
   longest=Math.max(longest,gap)
  }
  stats.gaps.push([target,r.res===1,finish-start+1,days.size,longest])
 }
 return r
}
planner.plan=ctx=>{if(mode==='half')reduce(ctx,stats);normal(ctx)}
if(keep){
 const read=fs.readFileSync
 const source=path.join(__dirname,'keten135-'+cost+'.jsonl')
 fs.readFileSync=function(f,...args){
   return read.call(fs,f===source?'run190-'+mode+'-main-'+cost+'.jsonl':f,...args)
 }
 require('./behoud107.cjs')
}else require('./stil103.cjs')
if(stats.gaps.length)fs.writeFileSync('gaps190-'+mode+'-'+cost+'.json',JSON.stringify(stats.gaps)+'\n')
console.error(JSON.stringify({stage,cost,mode,reduced:stats.reduced}))
