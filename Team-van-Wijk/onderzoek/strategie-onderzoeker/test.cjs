const assert=require('node:assert/strict'),vm=require('node:vm')
const js=require('fs').readFileSync(__dirname+'/Start.html','utf8').split('<script>')[1].split('</script>')[0]
let frame=new Uint8ClampedArray(144*108*4),stopped=0,time=0
const context={drawImage(){},clearRect(){},getImageData(){return {data:frame}}}
function element(){return {getContext:()=>context,childElementCount:0,append(){this.childElementCount++},toBlob(cb){cb({size:100})}}}
const env=vm.createContext({document:{querySelector:element,createElement:element},window:{},Image:class{},URL:{createObjectURL:()=>''},Date:{now:()=>time},clearInterval(){},setInterval(){return 1},assert,stopTrack(){stopped++}})
const run=s=>vm.runInContext(s,env)
run(js)
run(`assert.deepEqual(region([501,401],[1,1]),[1,1,500,400])
stream={getTracks:()=>[{stop:stopTrack}]}
view.width=video.videoWidth=800;view.height=video.videoHeight=600;video.readyState=4
box=[1,1,500,400];start.onclick();assert.equal(count,1)`)
function step(t,n,expected){
 time=t;frame=new Uint8ClampedArray(frame.length);frame.fill(255,0,n)
 run('tick();assert.equal(count,'+expected+')')
}
step(2100,0,1)
step(2500,5000,2)
step(2900,9000,2)
step(3500,9000,3)
step(4000,13000,3)
step(4600,18000,3)
step(5100,24000,3)
step(5600,30000,4)
step(9000,30000,4)
run('extra.onclick();assert.equal(count,5);video.videoWidth=890;tick();assert.equal(stream,null);assert.equal(save.disabled,false);assert.equal(extra.disabled,true)')
assert.equal(stopped,1)
console.log('OK: start, duplicate, stable, continued motion, manual, resize')
