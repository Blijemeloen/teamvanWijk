// Controles op kandidaat T1 (H1-Donchian beide richtingen, N36 X24 stop 4×ATR48, 4 eenheden per 0,5 ATR, 0,9%)
const {evalAll,fmt,S}=require('./all.cjs'),{evalH,phase}=require('./engH.cjs'),{donH}=require('./stratH.cjs');const DAY=864e5;
const p={N:36,X:24,sk:4,U:4,step:.5,tf:0};const St=()=>donH(p);
for(const cost of ['base','high','x3'])console.log('kosten',cost.padEnd(4),fmt(evalAll(St(),{r:.9,cost})));
const s=S();console.log('PAXG-proxy voor 2023-2025:',Object.entries(evalH(s.P,St(),{r:.9},[2023,2024,2025])).map(([y,v])=>y+' '+v.ok).join(' '),'(echt: zie basis)');
// jaarrendement bij doorlopend handelen (geen FTMO-grenzen), 0,9% risico, vast saldo per jaar
for(const cost of ['base','high'])for(const [y,ser] of [[2023,'R'],[2024,'R'],[2025,'H'],[2026,'P']]){const B=s[ser];const ctx=St().init(B);const i0=B.findIndex(b=>b.t>=Date.UTC(y,0,1));const end=y===2026?B.at(-1).t:Date.UTC(y+1,0,1);
 const r=phase(B,St(),ctx,i0,end,1e9,{r:.9,cost,noLimit:true});console.log('doorlopend',y,cost,'saldo eind',r.bal.toFixed(1))}
