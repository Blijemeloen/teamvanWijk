// Standaard v4: beslissen op H1 (MT5, met 2022 opwarming), uitvoeren op M15 (MT5). 2023-2026.
const {ser}=require('./all2.cjs'),{mk}=require('./engM.cjs');let E=null;const get=()=>E||(E=mk(ser('H1'),ser('M15')));
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
module.exports={evalAll:(S,o)=>get().evalM(S,o),fundAll:(S,o,m,f,t)=>get().fundM(S,o,m,f,t),fmt,minOk};
