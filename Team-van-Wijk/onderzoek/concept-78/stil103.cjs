const assert=require('node:assert/strict');
const {P,phase,DAY,end,at,stats,options}=require('./proef.cjs');
const cost=process.argv[2],cap=+process.argv[3];
assert(cap===3.5&&process.argv[4]==='gaps');
// Concept 103. Gelijke klok en gezamenlijke schaduw, alleen de toegelaten orders verschillen.
const settle=true,reserve=true,expireGold=true;
const refs=require('fs').readFileSync(__dirname+'/sluit98-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
assert.equal(refs.length,4);
const m15from=refs[0].m15from;
const saved=P.markets.map(m=>m.S);
assert.deepEqual(P.markets.map(m=>m.name),['XAU','BTC5']);
function auditStats(){return {...stats(),attempts:0,shortfall:0,denied:0,skippedBars:0,missed:0,missing:0,split:0,expired:0,events:[],invalid:0,fills:0,maxFill:0,over:0,A:0,B:0,T:0,R:0,D:0}}
const pause=process.argv[5]==='pause';
const {signal}=require('./herstel101.cjs');
const gold=P.markets[0];
const times=new Set((P.originalGold||gold.M).map(b=>b.t));
assert(pause);
const C=require('./motor.cjs').CM[cost];
const lookup=new Map((P.originalGold||gold.M).map(b=>[b.t,b]));
const refRows=require('fs').readFileSync(__dirname+'/proef102-'+cost+'.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.mode==='rand');
let shadow,blocked;
const clock=!!P.hourAudit;
const divergence=process.argv[6]==='divergence';
const extend=process.argv[7]==='extend';
const experiment=['smooth','equal','local','firsttrend'].includes(process.argv[7])?process.argv[7]:null;
function config(s,target){
 const o=options(s);
 if(wait144&&(!first145||target===10))o.wait144=wait144;
 if(!experiment||target!==10||experiment==='firsttrend')return o;
 if(experiment==='local')return require('./deel125.cjs').scale(o,s);
 if(experiment==='equal')return {...o,divide:require('./ruimte123.cjs').divide};
 if(experiment==='smooth')return require('./rem122.cjs').gradual(o,s);
 throw Error('Onbekende proef');
}
const earlyRule=['oppose','stale','confirm','secure'].includes(process.argv[7])?process.argv[7]:null;
const side=experiment||earlyRule?'keep':['keep','skip','cap2','middle'].includes(process.argv[7])?process.argv[7]:null;
let sideStats;
function earlyAttach(t,rule=earlyRule){
 if(rule==='secure')return require('./vasthouden141.cjs').attach(gold,t,sideStats,times);
 if(rule==='confirm')return require('./bevestig140.cjs').attach(gold,t,sideStats,lookup,C);
 if(rule==='stale')return require('./stilstand139.cjs').attach(gold,t,sideStats,times);
 return require('./richting138.cjs').attach(gold,rule,t,sideStats);
}
if(side)assert(process.argv[6]==='fine');
const first145=process.argv[7]==='first145';
const wait144=(first145||process.argv[7]==='wait144')?require('./kwart144.cjs'):null;
const london=process.argv[7]==='london149';
const crypto154=process.argv[7]==='crypto154';
const context151=crypto154||process.argv[7]==='context151';
const net159=process.argv[7]==="netto159";
const insight=net159||process.argv[7]==="inzicht156";
const flat164=process.argv[7]==='flat164';
const learn=flat164||process.argv[7]==='learn162';
const source147=learn||insight||crypto154||['context151','data147','lag147','london149'].includes(process.argv[7]);
const lag147=process.argv[7]==='lag147'?3:0;
const table147=learn?{get:t=>require('./signalen161.json').signals[new Date(t).toISOString().slice(0,10)]}:insight?require('./inzicht156.cjs').build(net159?require('./netto159.cjs'):null).out:context151?require('./context151.cjs').build(crypto154):source147?require('./bronnen146.cjs').build(lag147).table:null;
const addon=source147?require(london?'./londen149.cjs':'./data147.cjs'):null;
const inputs=london?addon.build(gold.H,table147):table147;
const modes147=flat164?['flat']:learn?['negative','stopRisk','both']:net159?['centered','edge','aligned']:insight?['sweep','vote','confirm']:crypto154?['lag','persistent','eth']:context151?['fed','jobs','inflation','btc','pair']:london?['range','active','flow']:source147?(lag147?['dollar','real','calm']:['plain','ticks','dollar','real','calm']):[null];
const combined=!!P.feed?.resolution||source147||!!wait144||!!earlyRule||process.argv[7]==='both';
if(combined)assert(process.argv[6]==='fine');
const restart=process.argv[7]==='restart';
const handoff=require('./doorstart113.cjs');
if(extend||restart)assert(process.argv[6]==='fine');
const cross=process.argv[6]==='cross';
const weakDays=cross?P.markets.map(m=>require('./zwakte106.cjs').weak(m.H)):null;
let withheld;
const shift=process.argv[6]==='shift'||process.argv[8]==='shift';
for(const kind of modes147)for(const variant of (clock?['stil']:divergence?['door','terug']:cross?['stil']:shift?['basis','stil']:process.argv[6]==='uur'?['uur']:['rand','stil'])){
 const mode=divergence?'stil':variant;
 if(divergence)require('./verschil108.cjs').attach(P,variant,m15from,saved[1]);
 const signals=gold.H.map((b,i)=>{
  if(![0,1,2,3].every(k=>times.has(b.t+k*900000)))return null;
  return signal(gold.H,i,"rand",pause);
 });
 gold.S={...saved[0],orders(B,i,c,acct){
  const usual=saved[0].orders(B,i,c,acct);
  if(mode==='basis'||acct.target!==10)return usual;
  if(mode==='stil'&&shadow){
   const end=B[i].t+3600000;
   for(let t=shadow.from;t<end;t+=900000){
    const b=lookup.get(t);
    if(!b)continue;
    const spread=gold.cfg.sp(b)*C.k;
    const L=shadow.dir>0;
    if(!shadow.active){
     if(L?b.o+spread<=shadow.sl:b.o>=shadow.sl){shadow=null;break}
     shadow.active=t;
    }
    const stop=L?b.l<=shadow.sl:b.h+spread>=shadow.sl;
    const profit=t!==shadow.active&&(L?b.h>shadow.tp:b.l+spread<shadow.tp);
    if(stop||profit){shadow=null;break}
   }
   if(shadow){shadow.from=end;blocked+=usual.length;return []}
  }
  if(acct.pos.some(p=>p.tag==='R'))return [];
  if(!signals[i]||acct.pos.length||usual.some(d=>d.tag==='A'))return usual;
  if(mode==='uur'){blocked+=usual.length;return []}
  if(mode==='stil'){
   shadow={...signals[i],from:B[i].t+3600000};
   blocked+=usual.length;return [];
  }
  return [{...signals[i]}];
 }};
if(process.argv[7]==='omit'){
 assert(process.argv[6]==='fine'&&mode==='stil');
 require('./weg143.cjs').run({P,phase,options,at,end,DAY,cost,shift,auditStats,gold,m15from,reset(){shadow=null;blocked=0}});
 continue;
}
if(process.argv[7]==='train161'){
 assert(cost==='high'&&process.argv[6]==='fine'&&!shift);
 require('./leer161.cjs').train({P,phase,options,at,end,auditStats,reset(){shadow=null;blocked=0}});
 continue;
}
if(process.argv[7]==='impact'){
 assert(process.argv[6]==='fine'&&mode==='stil'&&!shift);
 require('./invloed142.cjs').run({P,phase,options,at,end,cost,auditStats,earlyAttach,setStats(s){sideStats=s},reset(){shadow=null;blocked=0}});
 continue;
}
if(process.argv[7]==='early'){
 assert(process.argv[6]==='fine'&&mode==='stil'&&!shift);
 require('./vroeg137.cjs').run({P,phase,options,at,end,DAY,cost,auditStats,reset(){shadow=null;blocked=0}});
 continue;
}
if(process.argv[7]==='analyse'){
 assert(process.argv[6]==='fine'&&mode==='stil'&&!shift);
 require('./analyse120.cjs').run({P,phase,options,at,end,times,cost,auditStats,reset(){shadow=null;blocked=0}});
 continue;
}
const zones=side?require('./zij116.cjs').attach(gold,side,times,()=>sideStats):null;
if(extend)P.markets.forEach(require('./uitbreiding112.cjs').attach);
if(cross)for(const [mi,m] of P.markets.entries()){
 const old=m.S;
 m.S={...old,orders(B,i,c,acct){
  const list=old.orders(B,i,c,acct);
  const day=Math.floor(B[i].t/DAY);
  if(acct.target!==10||!weakDays[0].has(day)||!weakDays[1].has(day))return list;
  return list.filter(d=>{
   if((d.tag==='T'||d.tag==='B')&&acct.pos.some(p=>p.tag===d.tag)){
    withheld[mi]++;return false;
   }
   return true;
  });
 }};
}
for(let y=2023;y<=2026;y++){
 const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),end-90*DAY);
 const challenge=auditStats(),jaar=auditStats(),audit={},uitval={},starts=new Set();
 let ok=0;const rows=[];
 for(let q=0;q<61;q++){
  const original=k=>a+DAY*Math.round((b-a)/DAY*k/60);
  const t=!shift?original(q):q===60?b-DAY:original(q)+2*DAY;
  if(shift)assert(t>=a&&t<=b&&t!==original(q));
  const until=t+90*DAY;
  starts.add(t);assert(until<=end);
  let start=t;withheld=[0,0];shadow=null;blocked=0;
  const row={date:new Date(t).toISOString().slice(0,10),status:'ok'};
  if(side)sideStats=row.side={edits:0};
  if(cross)row.withheld=withheld;
  rows.push(row);
  let levels={};
  for(const target of [10,5]){
   const book=[];
   const undo=[];
   if(kind&&target===10)undo.push(addon.attach(gold,inputs,kind,row.side={}));
   if(earlyRule&&target===10)undo.push(earlyAttach(t));
   if(experiment==='firsttrend'&&target===10){
    undo.push(require('./start128.cjs').attach(gold,experiment,book,sideStats));
   }
   if(restart&&target===5)for(const [mi,tag] of ['T','B'].entries()){
    if(levels[tag])undo.push(handoff.attach(P.markets[mi],tag,levels[tag],start,book));
   }
   const o={...config(challenge,target),restart,extend,book,settle,reserve,m15from,preplan:true,expireGold};
   if(combined&&target===5){
    const counter=row.wait={edits:0};
    undo.push(require('./start128.cjs').attach(gold,'trend',book,counter));
    const sz=o.sz;
    o.protect132={triggered:false};
    o.sz=x=>sz(x)*(o.protect132.triggered&&x.bal>=105?.1:1);
   }
   const r=start>=until?{res:0}:phase(P,at(start),until,target,o);
   if(london){
    const filled=book.filter(p=>p.tag==='L');
    if(target===10){
     row.side.fills=filled.length;
     assert(filled.every(p=>row.side.times.includes(p.t)&&p.d*(p.tp-p.e)>0));
    }else assert(!filled.length);
   }
   if(wait144)assert(book.filter(p=>p.tag==='A').every(p=>p.t%3600000===(o.wait144?900000:0)));
   if(o.protect132)row.earlyGoal=o.protect132.triggered;
   for(const restore of undo)restore();
   if(side==='middle'){
    const filled=book.filter(p=>p.tag==='M');
    if(target===10){
     row.side.fills=filled.map(p=>({t:p.t,d:p.d,net:p.net+p.d*p.u*(p.close-p.e)}));
     assert(row.side.fills.every(p=>Number.isFinite(p.net)));
    }else assert(!filled.length);
   }
   if(side&&target===10){
    if(earlyRule==='confirm'){
     const fills=book.filter(p=>p.tag==='A'&&p.t<t+10*DAY);
     assert(fills.length<=sideStats.proposals);
     row.side.fills=fills.length;
     assert(fills.every(p=>sideStats.times.includes(Math.floor(p.t/3600000)*3600000)));
    }
    row.side.gain=book.filter(p=>p.m===0).reduce((v,p)=>v+p.net+p.d*p.u*(p.close-p.e),0);
    assert(Number.isFinite(row.side.gain));
   }
   if(restart&&target===10&&r.res===1){
    levels=handoff.levels(book,r.t);
    row.levels=Object.keys(levels);
   }
   if(restart&&target===5){
    row.restart=book.filter(p=>p.restart).map(p=>{
     assert(levels[p.tag]&&p.t>=start&&p.t<start+2*DAY);
     assert(book.find(x=>x.tag===p.tag)===p);
     return p.tag;
    });
   }
   if(extend){
    const adds=book.filter(p=>p.extension);
    assert(adds.every(p=>p.margin>=0));
    if(target===10){
     row.adds=adds.map(p=>({tag:p.tag,margin:p.margin,net:p.net+p.u*p.d*(p.close-p.e)}));
     assert(row.adds.every(p=>Number.isFinite(p.net)));
    }else assert(!adds.length);
   }
   if(divergence){
    const special=book.filter(p=>p.tag==='D');
    if(target===10){
     row.special=special.length;
     row.netD=special.reduce((v,p)=>v+p.net+p.d*p.u*(p.close-p.e),0);
     assert(Number.isFinite(row.netD));
    }else assert(!special.length);
   }
   const extra=book.filter(p=>p.tag==='R');
   if(target===10){
    row.trades=extra.length;
    if(mode!=='rand'){assert.equal(extra.length,0);row.blocked=blocked}
    row.pnl=extra.reduce((v,p)=>v+p.net+p.d*p.u*(p.close-p.e),0);
    assert(Number.isFinite(row.pnl));
    row.short=extra.filter(p=>p.d<0).length;
   }else assert.equal(extra.length,0);
   if(r.res!==1){
    const why=(target===10?'fase1-':'fase2-')+(r.why||'tijd');
    row.status=why;uitval[why]=(uitval[why]||0)+1;break;
   }
   if(settle)assert(r.settled>=100+target);
   assert(r.days>=4&&r.t<until);
   if(target===5)ok++;
   row[target===10?'first':'both']=1+Math.floor((r.t-t)/DAY);
   start=(Math.floor(r.t/DAY)+1)*DAY;
  }
 }
 let annualPhase;
 if(side||kind){
  shadow=null;blocked=0;sideStats={edits:0};
  const tracker={},s=auditStats(),annualBook=[];
  const undo=kind?addon.attach(gold,inputs,kind,sideStats):earlyRule?earlyAttach(a):experiment==='firsttrend'?require('./start128.cjs').attach(gold,experiment,annualBook,sideStats):null;
  const result=phase(P,at(a),Math.min(Date.UTC(y+1,0,1),end),10,{...config(s,10),...(undo?{book:annualBook}:{}),audit:tracker,preplan:true,expireGold,continueAfterTarget:true});
  if(undo)undo();
  annualPhase={mode:kind||earlyRule||experiment||side,edits:sideStats.edits,zones:kind?undefined:zones.filter((z,i)=>z&&gold.H[i].t>=a&&gold.H[i].t<Math.min(Date.UTC(y+1,0,1),end)).length,
   net:result.res===0?tracker.eq-100:result.why,plan:s.maxRisico,fill:s.maxFill,over:s.over};
  assert(s.maxRisico<=.90000001);
 }
 const annual=phase(P,at(a),Math.min(Date.UTC(y+1,0,1),end),1e9,{...options(jaar),wait144,audit,preplan:true,expireGold});
 assert(starts.size===61&&ok+Object.values(uitval).reduce((s,v)=>s+v,0)===61);
 assert(Math.max(challenge.maxRisico,jaar.maxRisico)<=.90000001);
 if(!clock)assert.equal(+((audit.eq-100).toFixed(5)),refs[y-2023].rendement);
 if(mode==='rand')for(const [i,r] of rows.entries()){
  const {pnl,...old}=r;
  assert.deepEqual(old,refRows[y-2023].rows[i]);
 }else if(mode!=='basis')assert(rows.some(r=>r.blocked));
 console.log(JSON.stringify({y,cost,kind:kind||undefined,extraDays:kind?lag147:undefined,first145:first145||undefined,wait144:wait144?true:undefined,earlyRule:earlyRule||undefined,combined:combined||undefined,experiment:experiment||undefined,annualPhase,feed:P.feed,hours:P.hourAudit,mode:variant,restart,extend,pause,shift,cross,rows,ok,uitval,challenge,jaar,rendement:annual.res===0?audit.eq-100:annual.why},
 (k,v)=>typeof v==='number'?+v.toFixed(5):v));
}
}
