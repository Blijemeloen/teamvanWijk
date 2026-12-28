'use strict';
// V27.54: het kantoor op een VPS (START-VPS.cmd). Een browser remt een pagina af die niet in beeld is, en dat is zo zodra je het bureaublad op afstand sluit.
// Daarom opent dit deel een eigen venster van Edge of Chrome waarin dat uit staat. Valt de pagina stil, dan gaat dat venster dicht en opnieuw open.
// Staat MetaTrader niet aan, dan start hij hem een keer per kwartier, als er precies een MetaTrader 5 op de computer staat.
const fs=require('node:fs'), path=require('node:path'), {spawn,execFile}=require('node:child_process');
const MIN=6e4;

function browsers(env=process.env){
  const uit=[];
  for(const deel of [path.join('Microsoft','Edge','Application','msedge.exe'),path.join('Google','Chrome','Application','chrome.exe')])
    for(const map of [env['ProgramFiles(x86)'],env.ProgramFiles,env.LOCALAPPDATA])if(map)uit.push(path.join(map,deel));
  return uit;
}
const vlaggen=(origin,profiel)=>['--app='+origin,'--user-data-dir='+profiel,'--no-first-run','--no-default-browser-check','--disable-background-timer-throttling',
  '--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--disable-features=CalculateNativeWinOcclusion,IntensiveWakeUpThrottling','--window-size=1280,860'];

// Alle MetaTraders 5 in de programmamappen.
function terminals(env=process.env){
  const uit=new Set();
  for(const map of [env.ProgramFiles,env.ProgramW6432]){
    if(!map)continue;
    let namen=[];try{namen=fs.readdirSync(map);}catch{}
    for(const n of namen){const f=path.join(map,n,'terminal64.exe');if(fs.existsSync(f))uit.add(f);}
  }
  return [...uit];
}

// Logt Windows na een herstart vanzelf in? Zonder dat start het kantoor pas als iemand inlogt. null = niet te lezen.
const logtIn=(doe=execFile)=>new Promise(ok=>doe('reg',['query','HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Winlogon','/v','AutoAdminLogon'],{windowsHide:true,timeout:8000},
  (e,uit)=>ok(e?(e.code===1?false:null):/AutoAdminLogon\s+REG_\w+\s+(0x)?1\s*$/m.test(String(uit)))));

module.exports=function vpsdeel({origin,browser,profiel,zeg=console.log,extra=[],start=spawn,lijst,mt5}){
  let kind=null,geopend=0,gezien=0,mt5At=0,gemeld='';
  const draait=()=>!!kind&&kind.exitCode===null&&kind.signalCode===null;
  const meld=x=>{if(x!==gemeld){gemeld=x;zeg(x);}};
  function open(){
    const exe=browser||browsers().find(f=>fs.existsSync(f));
    if(!exe){meld('Edge en Chrome niet gevonden. Open zelf '+origin);return false;}
    geopend=Date.now();
    const k=start(exe,[...vlaggen(origin,profiel),...extra],{stdio:'ignore'});
    k.on('error',e=>zeg('De browser start niet: '+e.message+'. Open zelf '+origin));
    kind=k;return true;
  }
  // Alleen het venster dat dit deel zelf opende gaat dicht.
  function sluit(){
    if(!draait())return Promise.resolve();
    const k=kind;
    return new Promise(klaar=>{
      const t=setTimeout(klaar,8000);k.once('exit',()=>{clearTimeout(t);klaar();});
      if(process.platform==='win32')execFile('taskkill',['/PID',String(k.pid),'/T','/F'],()=>{});else k.kill();
    });
  }
  async function opnieuw(){await sluit();return open();}
  // Elke 10 seconden. De pagina vraagt voortdurend iets aan de brug; drie minuten niets = stil. Hoogstens elke 5 minuten een nieuw venster.
  let bezig=false;
  async function waak(now,sessieStil=false){
    if(bezig||!sessieStil&&now-Math.max(gezien,geopend)<3*MIN||now-geopend<(sessieStil?15:5)*MIN)return false;
    bezig=true;
    try{zeg(new Date(now).toLocaleString('nl-NL')+' De pagina geeft geen teken. Het kantoor wordt opnieuw geopend.');return await opnieuw();}
    finally{bezig=false;}
  }
  const processen=lijst||(()=>new Promise((ja,nee)=>execFile('tasklist',['/FI','IMAGENAME eq terminal64.exe','/NH'],(e,uit)=>e?nee(e):ja(uit))));
  async function metatrader(now){
    if(now-mt5At<15*MIN)return '';
    mt5At=now;
    let uit;try{uit=await processen();}catch{return '';}
    if(/terminal64\.exe/i.test(uit))return 'aan';
    const f=(mt5||terminals)();
    if(f.length!==1){meld(f.length?'MetaTrader staat uit en er staan er '+f.length+' op deze computer. Start zelf de goede.':'MetaTrader staat uit en is niet gevonden. Start hem zelf.');return 'zelf';}
    zeg('MetaTrader staat uit en wordt gestart.');
    const k=start(f[0],[],{stdio:'ignore',detached:true});k.on('error',e=>zeg('MetaTrader start niet: '+e.message));k.unref();
    return 'gestart';
  }
  return {open,sluit,waak,metatrader,teken:now=>{gezien=now;},begin:now=>{geopend=now;},draait};
};
Object.assign(module.exports,{browsers,vlaggen,terminals,logtIn});
