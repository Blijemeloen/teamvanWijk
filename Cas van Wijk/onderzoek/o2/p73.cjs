// Adaptieve richting leren vanaf de feitelijke opening na het H1-signaal.
// Beide richtingen per dag met afzonderlijke posities en vast high-kostenmodel.
const {gpt,U}=require('./stratG.cjs'),{gptA}=require('./stratA.cjs');
const {prep,phase}=require('./engP.cjs'),{MK}=require('./mkt.cjs');
const assert=require('node:assert/strict');
const HR=3600000,DAY=24*HR;
function replay(M,positive){
 const A=gptA({M,N:120,thr:2}),G=gpt({M});
 return {...A,init(B){
  const c=G.init(B),index=new Map(M.map((b,k)=>[b.t,k]));
  let signal,dir;
  const S={...G,init:()=>c,orders(H,i,ctx,acct){
   if(i!==signal)return [];
   const [o]=G.orders(H,i,ctx,acct);
   if(!o)return [];
   if(dir===1)return [o];
   const dist=Math.abs(H[i].c-o.sl);
   return [{...o,dir:-o.dir,sl:H[i].c+o.dir*dist,tp:H[i].c-8*o.dir*dist}];
  }};
  const P=prep([{name:'XAU',H:B,M,cfg:MK.XAU,S,w:1}]);
  c.pick=new Map();const past=[];
  for(let i=0;i<B.length;i++){
   const h=B[i].t,t=h+HR;
   if(t<Date.UTC(2023,0,1)||!G.orders(B,i,c,{pos:[],target:5}).length)continue;
   const d=Math.floor((U(h)+HR-1)/DAY);
   const done=past.filter(x=>x.end<=t).slice(-120);
   const sum=k=>done.reduce((a,b)=>a+b[k],0),a=sum(0),b=sum(1);
   c.pick.set(d,done.length<60||(positive&&Math.max(a,b)<=0)?0:a-b>2?1:b-a>2?-1:0);
   const start=index.get(t-HR/4);
   if(start==null||!index.has(t))continue;
   signal=i;
   const end=(Math.floor(t/DAY)+1)*DAY;
   const scores=[];
   for(dir of [1,-1]){
    const audit={},events=[];
    phase(P,start,end,5,{noLimit:true,r:.7,netRisk:true,cost:'high',audit,events,strictDays:true});
    if(!events.length||events[0][1]!==t)break;
    scores.push((audit.eq-100)/.7);
   }
   if(scores.length===2)past.push({...scores,end});
  }
  return c;
 }};
}
module.exports={replay};
if(require.main===module){
 const H=MK.XAU.H(),M=MK.XAU.M(),cut=Date.UTC(2025,0,1);
 const full=replay(M,false).init(H).pick;
 const part=replay(M.filter(b=>b.t<cut),false).init(H.filter(b=>b.t<cut)).pick;
 assert(part.size>100);
 for(const [d,k] of part)assert.equal(full.get(d),k);
 console.log('Afkapping OK',part.size,'signaaldagen, totaal',full.size,'actief',[...full.values()].filter(Boolean).length);
}
