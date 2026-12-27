// Proef van START-VPS (V27.54) met een echte browser, zonder Windows: opent het kantoor zijn eigen venster, blijft dat uit beeld op tempo, en komt het terug als het vastloopt?
// Vanuit de map onderzoek: xvfb-run -a node checks/vps-proef.cjs   (duurt ongeveer een minuut; Windows zelf, MetaTrader en het openen na inloggen zijn hiermee niet getest)
const {chromium}=require('playwright'),fs=require('fs'),os=require('os'),path=require('path'),{spawn,execSync}=require('child_process'),A=require('assert/strict');
const PROG=process.env.TVW_PROG||path.join(__dirname,'../../kantoor/Programma'),vpsdeel=require(PROG+'/vps.cjs'),W=ms=>new Promise(r=>setTimeout(r,ms)),map=fs.mkdtempSync(path.join(os.tmpdir(),'vps-'));let n=0;const ok=t=>{n++;console.log('OK',t)};
(async()=>{
 // waker en MetaTrader, met nagebootste programma's
 const {EventEmitter}=require('events'),kinderen=[],regels=[],nep=(exe,args)=>{const k=new EventEmitter();Object.assign(k,{exe,args,exitCode:null,signalCode:null,pid:1,unref(){},kill(){this.exitCode=0;this.emit('exit')}});kinderen.push(k);return k};
 let lijst='',mt=['C:/MT5/terminal64.exe'];const v=vpsdeel({origin:'http://x',browser:'edge',profiel:'p',zeg:x=>regels.push(x),start:nep,lijst:async()=>lijst,mt5:()=>mt}),t=Date.now(),M=6e4;
 v.open();A.equal(kinderen.length,1);A.equal(await v.waak(t+2*M),false);v.teken(t+4*M);A.equal(await v.waak(t+6*M),false);A.equal(await v.waak(t+7.1*M),true);A.deepEqual([kinderen.length,kinderen[0].exitCode],[2,0]);A.equal(await v.waak(t+2*M),false);ok('drie minuten geen teken: oude venster dicht, nieuw open');
 v.teken(t+30*M);A.equal(await v.waak(t+14*M,true),false);A.equal(await v.waak(t+30*M,true),true);ok('de pagina leeft maar de sessie staat stil: ook opnieuw, hoogstens elk kwartier');
 A.equal(await v.metatrader(t),'gestart');A.equal(kinderen.at(-1).exe,mt[0]);A.equal(await v.metatrader(t+M),'');lijst='terminal64.exe  4242';A.equal(await v.metatrader(t+16*M),'aan');lijst='';mt=['a','b'];const k=kinderen.length;A.equal(await v.metatrader(t+32*M),'zelf');mt=[];A.equal(await v.metatrader(t+48*M),'zelf');A.equal(kinderen.length,k);ok('MetaTrader start alleen als hij uit staat en er precies een is');
 // Een pagina die echt niet in beeld is (visibilityState hidden), met en zonder onze vlaggen. Rechtstreeks met de browser praten, want Playwright doet alsof elke pagina in beeld is.
 const meet=async(poort,vlag)=>{
  const b=spawn(chromium.executablePath(),[...vlag,'--no-first-run','--no-sandbox','--user-data-dir='+map+'/p'+poort,'--remote-debugging-port='+poort,'data:text/html,<script>tel=0;setInterval(()=>tel++,250)</script>'],{stdio:'ignore'});
  try{let q;for(let i=0;i<40&&!q;i++){await W(500);q=await fetch('http://127.0.0.1:'+poort+'/json').then(r=>r.json()).then(x=>x.find(y=>y.type==='page')).catch(()=>null)}
   await fetch('http://127.0.0.1:'+poort+'/json/new?about:blank',{method:'PUT'}).then(r=>r.json()).then(x=>fetch('http://127.0.0.1:'+poort+'/json/activate/'+x.id));
   const ws=new WebSocket(q.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const vraag=e=>new Promise(r=>{const d=++id;ws.addEventListener('message',m=>{const x=JSON.parse(m.data);if(x.id===d)r(x.result.result.value)});ws.send(JSON.stringify({id:d,method:'Runtime.evaluate',params:{expression:e}}))});
   await W(12000);const a=await vraag('tel');await W(15000);const uit=[await vraag('tel')-a,await vraag('document.visibilityState')];ws.close();return uit;
  }finally{b.kill()}};
 const [met,zonder]=await Promise.all([meet(9334,vpsdeel.vlaggen('x','y').filter(x=>!/^--(app|user-data-dir)=/.test(x))),meet(9335,[])]);console.log('verborgen, 15 seconden: met onze vlaggen',met,'zonder',zonder);
 A.deepEqual([met[1],zonder[1]],['hidden','hidden']);A.ok(met[0]>=55);A.ok(zonder[0]<=20);ok('uit beeld loopt een pagina met onze vlaggen op tempo door, zonder niet');
 // de echte brug met een echt browservenster
 const env={...process.env,APPDATA:map,LOCALAPPDATA:map,TVW_BROWSER:chromium.executablePath(),TVW_BROWSER_EXTRA:'--no-sandbox --remote-debugging-port=9333'},brug=(...x)=>{const b=spawn('node',[PROG+'/bridge.cjs',...x],{env});b.uit='';b.stdout.on('data',d=>b.uit+=d);b.stderr.on('data',d=>b.uit+=d);return b};
 const b=brug('--open','--vps');let cdp;for(let i=0;i<40&&!cdp;i++){await W(500);cdp=await chromium.connectOverCDP('http://127.0.0.1:9333').catch(()=>null)}A.ok(cdp,b.uit);
 try{
  const p=cdp.contexts()[0].pages()[0];await p.waitForFunction(()=>typeof tvwLive==='object'&&tvwLocal,null,{timeout:20000});A.match(await p.title(),/Wijk/);ok('het kantoor opent in zijn eigen venster');
  const c=brug('--vps');const code=await new Promise(r=>c.on('exit',r));A.equal(code,3);A.match(c.uit,/draait al/);ok('een tweede start stopt met code 3, dus START-VPS blijft niet proberen');
 }finally{await cdp.close().catch(()=>{});b.kill();try{execSync('pkill -f "'+map+'/TeamMobile/vps-venster"')}catch{}await W(1000);fs.rmSync(map,{recursive:true,force:true,maxRetries:5,retryDelay:500})}
 console.log(n+' controles goed');process.exit(0);
})().catch(e=>{console.error('FOUT',e);process.exit(1)});
