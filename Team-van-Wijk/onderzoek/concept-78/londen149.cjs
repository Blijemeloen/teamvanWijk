// Concept 149. London 08–09, volgens dezelfde serverklok als de ochtendstrategie.
const assert=require('node:assert/strict');
const {U}=require('../../../Cas van Wijk/onderzoek/o2/stratG.cjs');
const H=3600000;
const clock=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',hour:'2-digit',hourCycle:'h23'});
function build(B,table){
 const signals=new Map(),history=[];
 for(let i=6;i<B.length;i++){
  const b=B[i],when=b.t+H;
  if(!table.has(when)||Number(clock.format(U(b.t)))!==8)continue;
  const f=table.get(when);
  if(f.ticks==null||!(b.v>0))continue;
  const prev=history.slice(-20).sort((a,b)=>a-b);
  history.push(b.v);
  if(prev.length!==20)continue;
  const bars=B.slice(i-6,i);
  if(bars.some((p,j)=>p.t!==b.t-(6-j)*H||table.get(p.t+H)?.ticks==null))continue;
  const hi=Math.max(...bars.map(p=>p.h)),lo=Math.min(...bars.map(p=>p.l));
  const dir=b.c>hi?1:b.c<lo?-1:0;
  if(!dir)continue;
  const sl=dir>0?b.l:b.h,dist=dir*(b.c-sl);
  if(!(dist>0))continue;
  signals.set(when,{dir,sl,tp:b.c+dir*2*dist,active:b.v>(prev[9]+prev[10])/2,flow:f.ticks===dir});
 }
 return signals;
}
function attach(m,signals,kind,counter){
 const old=m.S,oldExit=m.groupExit;
 Object.assign(counter,{edits:0,seen:0,times:[],missing:0});
 m.groupExit=true;
 m.S={...old,orders(B,i,c,acct){
  const usual=old.orders(B,i,c,acct);
  if(acct.target!==10)return usual;
  if(acct.pos.some(p=>p.tag==='L'))return [];
  const when=B[i].t+H;
  const signal=signals.get(when);
  if(!signal||acct.pos.length||usual.length!==1||usual[0].tag!=='T'||usual[0].type!=='stop')return usual;
  counter.seen++;
  if(kind!=='range'&&!signal.active||kind==='flow'&&!signal.flow)return usual;
  const {dir,sl,tp}=signal;
  counter.edits++;counter.times.push(when);
  return [{tag:'L',type:'mkt',dir,sl,tp,risk:.4,london149:when,group:{start:null}}];
 },manage(B,i,p,c){
  if(p.tag!=='L')return old.manage(B,i,p,c);
  if(B[i].t+H>=p.t+6*H)p.exitNext=true;
  return null;
 }};
 return ()=>{m.S=old;m.groupExit=oldExit};
}
module.exports={attach,build};
if(require.main===module){
 const t=Date.UTC(2024,0,9,10),b=[{t}],c={},base=[{tag:'T',type:'stop'}];
 const m={S:{orders(){return base}}};
 const s={dir:1,sl:2,tp:5,active:true,flow:false};
 const undo=attach(m,new Map([[t+H,s]]),'flow',c);
 const run=(target=10,pos=[])=>m.S.orders(b,0,{}, {target,pos});
 assert.equal(run(),base);s.flow=true;
 assert.equal(run(5),base);assert.equal(run(10,[{tag:'A'}]),base);
 assert.equal(run()[0].tag,'L');assert.equal(run()[0].risk,.4);
 const p={tag:'L',t:t-4*H};
 assert.deepEqual(run(10,[p]),[]);
 m.S.manage(b,0,p,{});assert(!p.exitNext);
 m.S.manage([{t:t+H}],0,p,{});assert(p.exitNext);
 undo();assert(!m.groupExit);
 assert.equal(clock.format(U(t)),'08');
 assert.equal(clock.format(U(Date.UTC(2024,2,18,11))),'08');
 assert.equal(clock.format(U(Date.UTC(2024,6,9,10))),'08');
 console.log('Londonse uurgrens, seizoenswissel, gelijktijdige orders en vertrek na zes uur OK');
}
