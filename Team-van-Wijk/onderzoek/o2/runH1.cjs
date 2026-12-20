const {R,P,H}=require('./series.cjs'),{evalH}=require('./engH.cjs'),{sess,combo}=require('./stratH.cjs');
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}/${v.n}`).join('  ');
const SR=R(),SH=H(),SP=P();
const mk=p=>{const s=sess(p);s.tag=p.tag;return s};
const azie=(sk,rr,tf=50)=>mk({a:0,b:7,c:14,sk,rr,tf,tag:'A'});
for(const [n,S] of [['Azië 1.5/4R trend50',azie(1.5,4)],['Azië 1.75/3R trend50',azie(1.75,3)],['Azië 1.5/4R beide richt.',azie(1.5,4,0)]]){
 console.log(n.padEnd(26),'echt XAU:',fmt(evalH(SR,S,{r:.9},[2023,2024])),' | hybride:',fmt(evalH(SH,S,{r:.9},[2025])),' | PAXG:',fmt(evalH(SP,S,{r:.9},[2023,2024,2025,2026])))}
