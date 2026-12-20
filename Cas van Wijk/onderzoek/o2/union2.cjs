const {S}=require('./all.cjs'),{startsH,challenge}=require('./engH.cjs'),{mrH,fade}=require('./stratH.cjs');
const s=S();const B=s.R;const st=startsH(B,2023).filter(x=>{const m=new Date(x.t0).getUTCMonth();return m>=3&&m<=5});const hit=new Array(st.length).fill(0);let n=0;
const cfg=[];for(const lo of [5,10,20,30])for(const hi of [50,70])for(const sk of [1,2,3])for(const tp of [1,2,4])for(const tf of [20,100])cfg.push(()=>mrH({lo,hi,sk,tp,tf,both:true}));
for(const [a,b,c,x] of [[0,7,14,22],[0,7,20,23],[7,10,16,20]])for(const e of [0,.5,1])for(const sk of [1,2])for(const tpR of [.5,1,2])cfg.push(()=>fade({a,b,c,x,e,sk,tpR}));
for(const f of cfg){const S1=f();const ctx=S1.init(B,{});st.forEach(({s:i,t0},k)=>{if(challenge(B,S1,ctx,i,t0,{r:.9}).ok)hit[k]++});n++}
console.log('apr-jun 2023, terugval+fade regels',n,'| gehaald door ≥1:',hit.filter(x=>x>0).length+'/'+st.length);console.log(st.map((x,k)=>new Date(x.t0).toISOString().slice(5,10)+':'+hit[k]).join(' '));
