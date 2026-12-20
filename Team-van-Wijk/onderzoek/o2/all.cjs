// Standaard-evaluatie: 2023-2024 echte XAU-uurdata, 2025 hybride (echt t/m 5 jun, daarna PAXG), 2026 PAXG (starts t/m 2 sep 2026).
const {R,P,H}=require('./series.cjs'),{evalH}=require('./engH.cjs');let C=null;
function S(){if(!C)C={R:R(),H:H(),P:P()};return C}
function evalAll(St,o){const s=S();const a=evalH(s.R,St,o,[2023,2024]),b=evalH(s.H,St,o,[2025]),c=evalH(s.P,St,o,[2026]);return {...a,...b,...c}}
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');
const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
module.exports={evalAll,fmt,minOk,S};
