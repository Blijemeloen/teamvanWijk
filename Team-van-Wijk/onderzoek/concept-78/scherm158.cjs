const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'chromium',args:['--disable-dev-shm-usage']});
 try{
 for(const width of [390,1280]){
  const p=await browser.newPage({viewport:{width,height:820}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.setContent(require('node:fs').readFileSync('Marktinzicht.html','utf8'));
  assert.equal(await p.locator('#day option').count(),1024);
  assert.match(await p.innerText('#total'),/118/);
  await p.selectOption('#rule','edge');assert.match(await p.innerText('#total'),/119/);assert.match(await p.innerText('#test'),/391 van 792/);assert.match(await p.innerText('#compare'),/86 . 39/);assert.match(await p.innerText('#net'),/bp/);
  await p.click('#example');assert.match(await p.innerText('#why'),/bevestigen/);
  await p.click('#prev');await p.click('#next');
  await p.selectOption('#rule','vote');await p.selectOption('#cost',{index:2});
  assert.match(await p.innerText('#total'),/100/);
  await p.click('summary');
  const day=await p.inputValue('#day');
  const send=async a=>p.setInputFiles('#file',{name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(a))});
  const data=['01','03'].map((h,i)=>({source:'COT',direction:i?-1:1,published:day+'T'+h+':00:00Z'}));
  await send(data);await p.waitForFunction(()=>document.querySelector('#status').textContent.startsWith('2 '));
  assert.match(await p.innerText('#feeds'),/Omhoog/);
  await send([data[0],data[0]]);await p.waitForFunction(()=>document.querySelector('#status').textContent.startsWith('Ongeldig'));
  assert.match(await p.innerText('#gate'),/4 van 4/);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);console.log(width,'OK');
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
