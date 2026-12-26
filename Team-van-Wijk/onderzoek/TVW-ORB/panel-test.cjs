const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs')
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/chromium'})
 try{
 const page=await browser.newPage()
 const src=fs.readFileSync(process.argv[2]+'/Programma/orb.js','utf8')
 const start=src.indexOf('const study = '),end=src.indexOf('delen.vak.append(box);',start)
 assert(start>=0&&end>start)
 const node=fs.readFileSync(process.argv[2]+'/Programma/Team-van-Wijk.html','utf8')
 const i=node.search(/function node\s*\(/)
 assert(i>=0)
 const core=node.slice(i,node.indexOf('\n}',i)+2)
 await page.addScriptTag({content:core+'\nconst delen={vak:document.body},nl=n=>n.toFixed(2);'+src.slice(start,end)+'delen.vak.append(box);'})
 for(const name of ['NYSE','NY','London','Tokyo']){
   await page.selectOption('select',name,{timeout:3000})
   const t=await page.innerText('body')
   const r=JSON.parse(fs.readFileSync('summary.json')).reference.find(q=>q.session===name&&q.mode==='base')
   assert(t.includes(r.n+' trades')&&t.includes('/244'))
   console.log(name,r.n,'OK')
 }
 }finally{await browser.close()}
})()
