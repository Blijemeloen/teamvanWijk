const assert=require('node:assert/strict'),vm=require('node:vm')
const js=require('fs').readFileSync(__dirname+'/Start.html','utf8').split('<script>')[1].split('</script>')[0]
let frame=new Uint8ClampedArray(144*108*4),stopped=0
const context={drawImage(){},clearRect(){},getImageData(){return {data:frame}}}
function element(){return {getContext:()=>context,childElementCount:0,append(){this.childElementCount++},toBlob(cb){cb({size:100})}}}
const env=vm.createContext({document:{querySelector:element,createElement:element},window:{},Image:class{},URL:{createObjectURL:()=>''},clearInterval(){},assert,stopTrack(){stopped++}})
const run=s=>vm.runInContext(s,env)
run(js)
run(`assert.deepEqual(region([501,401],[1,1]),[1,1,500,400])
stream={getTracks:()=>[{stop:stopTrack}]}
view.width=video.videoWidth=800;view.height=video.videoHeight=600;video.readyState=4
box=[1,1,500,400];tick();assert.equal(count,0);tick();tick();assert.equal(count,1)`)
frame=frame.slice();frame.fill(255,0,5000)
run('tick();assert.equal(count,1);tick();tick();assert.equal(count,2);video.videoWidth=890;tick();assert.equal(stream,null);assert.equal(save.disabled,false)')
assert.equal(stopped,1)
console.log('OK')
