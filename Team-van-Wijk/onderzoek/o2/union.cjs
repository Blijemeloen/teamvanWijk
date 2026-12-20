// Diagnose 2023: welke starts haalt minstens één van veel regels (unie = bovengrens voor 'achteraf per start kiezen')
const {S}=require('./all.cjs'),{startsH,challenge}=require('./engH.cjs'),{donH,sess,combo,mrH}=require('./stratH.cjs');
const y=+(process.argv[2]||2023);const s=S();const B=y<=2024?s.R:(y===2025?s.H:s.P);const st=startsH(B,y);const hit=new Array(st.length).fill(0);let n=0;
const cfg=[];for(const N of [24,36,48,72,96])for(const X of [12,24,48])for(const sk of [2,3,4,6])for(const U of [1,4,6])for(const both of [true,false]){if(X>N)continue;cfg.push(()=>donH({N,X,sk,U,step:.5,tf:0,both}))}
for(const sk of [1,2])for(const rr of [2,5])for(const tf of [0,50])cfg.push(()=>{const ps=[{a:0,b:7,c:14,tag:'A'},{a:7,b:10,c:15,tag:'L'},{a:13,b:16,c:20,tag:'N'}].map(p=>{const z=sess({...p,sk,rr,tf});z.tag=p.tag;return z});return combo(ps)});
for(const f of cfg){const S1=f();const ctx=S1.init(B,{});st.forEach(({s:i,t0},k)=>{if(challenge(B,S1,ctx,i,t0,{r:.9}).ok)hit[k]++});n++}
console.log(y,'regels',n,'| starts gehaald door minstens één regel:',hit.filter(x=>x>0).length+'/'+st.length,'| door ≥10% van de regels:',hit.filter(x=>x>=n*.1).length,'| per start (datum:aantal):');
console.log(st.map((x,k)=>new Date(x.t0).toISOString().slice(5,10)+':'+hit[k]).join(' '));
