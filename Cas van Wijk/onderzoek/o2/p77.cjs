// Meet de oorspronkelijke A-keuze afzonderlijk. Blijf meten tijdens een pauze.
const {prep,phase}=require('./engP.cjs'),{MK}=require('./mkt.cjs');
const assert=require('node:assert/strict');
const HR=3600000,DAY=24*HR;
function health(A,M,mode){
 assert.equal(A.tag,'A');
 assert(['pauze','half'].includes(mode));
 return {...A,init(B){
  const c=A.init(B),index=new Map(M.map((b,k)=>[b.t,k]));
  let signal;
  const S={...A,init:()=>c,orders(H,i,ctx,acct){
   return i===signal?A.orders(H,i,ctx,acct):[];
  }};
  const P=prep([{name:'XAU',H:B,M,cfg:MK.XAU,S,w:1}]);
  c.health=new Map();const past=[];
  for(let i=0;i<B.length;i++){
   const t=B[i].t+HR;
   if(t<Date.UTC(2023,0,1)||!A.orders(B,i,c,{pos:[],target:5}).length)continue;
   const done=past.filter(x=>x.end<=t).slice(-20);
   c.health.set(i,done.length<20||done.reduce((sum,x)=>sum+x.net,0)>0);
   const start=index.get(t-HR/4);
   if(start==null||!index.has(t))continue;
   signal=i;
   const end=(Math.floor(t/DAY)+1)*DAY;
   const audit={},events=[];
   phase(P,start,end,5,{noLimit:true,r:.7,netRisk:true,cost:'high',audit,events,strictDays:true});
   if(events.length&&events[0][1]===t)past.push({end,net:audit.eq-100});
  }
  return c;
 },orders(B,i,c,acct){
  const orders=A.orders(B,i,c,acct);
  if(!orders.length||c.health.get(i)!==false)return orders;
  return mode==='pauze'?[]:orders.map(o=>({...o,risk:o.risk/2}));
 }};
}
module.exports={health};
if(require.main===module){
 const {wrap}=require('./cand2.cjs'),{gptA}=require('./stratA.cjs');
 const H=MK.XAU.H(),M=MK.XAU.M(),cut=Date.UTC(2025,0,1);
 const run=(H,M)=>health(wrap(gptA({M,N:120,thr:2}),.8),M,'half').init(H).health;
 const full=run(H,M),part=run(H.filter(b=>b.t<cut),M.filter(b=>b.t<cut));
 assert(part.size>100);
 for(const [i,k] of part)assert.equal(full.get(i),k);
 const A={tag:'A',orders:()=>[{risk:.8}]},c={health:new Map([[0,false]])};
 assert.deepEqual(health(A,M,'pauze').orders([],0,c,{}),[]);
 assert.equal(health(A,M,'half').orders([],0,c,{})[0].risk,.4);
 console.log('Afkapping en risicokeuze OK',part.size,'signalen, totaal',full.size,'geremd',[...full.values()].filter(v=>!v).length);
}
