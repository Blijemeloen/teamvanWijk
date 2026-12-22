'use strict';
// Kopje Koers. Forex-geheugen draait als apart proces met lagere voorrang en leest alleen. Ook in de browser krijgt het een
// eigen proces: het adres is localhost en het kantoor staat op 127.0.0.1. Zo kan een zware grafiek de handel nooit ophouden.
// Valt het weg, dan start het vanzelf weer zolang Koers in het kantoor open staat.
const {fork}=require('node:child_process'), fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const poort=+process.env.FOREX_POORT||18771, url='http://localhost:'+poort+'/';
module.exports=function(origin){
  // in de zip staat het in Programma\koers, in GitHub naast de map van het kantoor
  const programma=['koers','../../forex-geheugen/Programma'].map(p=>path.join(__dirname,p,'server.cjs')).find(f=>fs.existsSync(f));
  let kind=null, klaar=false, fout='', laatst=0;
  function start(){
    if(kind||!programma||Date.now()-laatst<4000)return;
    laatst=Date.now();fout='';
    const {TVW_ALPHA_KEY,...env}=process.env; // sleutels van het kantoor gaan niet mee
    const k=kind=fork(programma,[],{env,stdio:['ignore','ignore','pipe','ipc']});
    try{os.setPriority(k.pid,os.constants.priority.PRIORITY_BELOW_NORMAL);}catch{}
    k.stderr.on('data',x=>{fout=String(x).trim().split('\n').pop().slice(0,200);});
    k.on('message',x=>{if(x==='klaar')klaar=true;});
    const weg=()=>{if(kind===k){kind=null;klaar=false;}};
    k.on('error',e=>{fout=e.message;weg();});k.on('exit',weg);
  }
  // Forex-geheugen kan ook los open staan. Een nieuwe versie mag in het kantoor worden getoond, een oude niet.
  async function los(){
    try{
      const r=await fetch('http://127.0.0.1:'+poort+'/live',{signal:AbortSignal.timeout(1500)});await r.arrayBuffer();
      return (r.headers.get('content-security-policy')||'').includes('frame-ancestors '+origin)?'nieuw':'oud';
    }catch{return '';}
  }
  async function stand(){
    if(!programma)return {aan:false,fout:'Koers ontbreekt. Pak de hele zip uit in een nieuwe map.'};
    if(klaar)return {aan:true,url};
    start();
    const x=kind?'':await los();
    return x==='nieuw'?{aan:true,url}
      :{aan:false,fout:x?'Forex-geheugen staat nog los open. Sluit dat START-venster, dan opent Koers hier vanzelf.':fout&&'Koers start niet: '+fout};
  }
  process.on('exit',()=>{if(kind)kind.kill();});
  return {start,stand};
};
