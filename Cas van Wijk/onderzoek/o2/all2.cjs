// Standaard-evaluatie v2: echte MT5-export H1 voor alle jaren 2023-2026 (starts 2026 t/m 2026-09-19). Opwarmen: indicatoren starten 3 jan 2023, daarom oude echte H1 2022 ervoor geplakt.
const {load}=require('./mt5.cjs'),{xau}=require('./paxg.cjs'),{evalH}=require('./engH.cjs');let C={};
function ser(tf='H1'){if(C[tf])return C[tf];const m=load(tf);let pre=[];if(tf==='H1'){pre=xau().filter(b=>b.t<m[0].t&&b.t>=Date.UTC(2022,0,1))}C[tf]=pre.concat(m);return C[tf]}
function evalAll(St,o,tf){const B=ser(tf);return evalH(B,St,o,[2023,2024,2025,2026])}
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');
const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
module.exports={evalAll,fmt,minOk,ser};
