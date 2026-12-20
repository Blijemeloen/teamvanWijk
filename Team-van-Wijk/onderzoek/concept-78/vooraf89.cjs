// Concept 89. Alleen voor de beschermde combinatie met markt- en stoporders.
const {ruimte}=require('./bescherming.cjs');
function plan({orders,markets,lastC,bal,ref,pos,C,o,t,target}){
 let left=ruimte(bal,ref,pos,C.slip);
 for(const list of orders)for(const d of list)if(!d._done&&d.plan)left-=d.plan.risk;
 const pending=[];
 const ledger=o.local?require('./deel125.cjs').ledger(o.book,bal):null;
 for(const [mi,list] of orders.entries())for(const d of list){
  if(d._done||d.plan)continue;
  const m=markets[mi],side=d.dir;
  let px=lastC[mi]+(side>0?m._s:0);
  if(d.type==='stop')px=(side>0?Math.max(px,d.px):Math.min(px,d.px))*(1+side*C.slip);
  else if(d.type!=='mkt')throw Error('Onbekende order');
  const dist=side*(px-d.sl);
  if(!(dist>0)){d._done=true;o.stats.invalid++;continue}
  const rate=target===5?o.r2:o.r;
  const want=Math.min(.9,(d.risk??1)*m.w*rate*o.sz({bal,t,own:ledger?.[mi]}))*bal/100;
  pending.push({d,want,dist,px,m});
 }
 if(o.extend)pending.sort((a,b)=>Number(!!a.d.extension)-Number(!!b.d.extension));
 const requested=pending.reduce((v,p)=>v+p.want,0);
 const share=o.proRata&&pending.length>1&&requested>left&&requested>0?Math.max(0,left/requested):1;
 if(share<1&&left>.02)o.stats.split++;
 for(const {d,want,dist,px,m} of pending){
  const risk=Math.min(want*share,left);
  if(want>left)o.stats.beperkt++;
  if(risk<=.02){d._done=true;continue}
  if(d.extension){
   // left is de begrote stopwaarde minus de verliesvloer en overige plannen.
   const protectedBalance=left+Math.max(ref-4,91);
   if(protectedBalance-risk<100){d._done=true;o.stats.denied++;continue}
   d.margin=protectedBalance-risk-100;
  }
  const u=risk/(dist+Math.abs(d.sl)*C.slip+px*m.cfg.com*C.k);
  d.plan={u,risk,bal,t};
  left-=risk;
  o.stats.maxRisico=Math.max(o.stats.maxRisico,100*risk/bal);
 }
}
function fill(d,unit,t,s){
 const p=d.plan;
 if(!p||p.t>=t)throw Error('Geen voorafgaand plan');
 const risk=100*p.u*unit/p.bal;
 s.fills++;s.maxFill=Math.max(s.maxFill,risk);
 if(risk>.90000001){s.over++;s[d.tag]++;if(s.events)s.events.push({tag:d.tag,waitMinutes:(t-p.t)/60000,date:new Date(t).toISOString(),risk})}
 return p.u;
}
module.exports={plan,fill};
