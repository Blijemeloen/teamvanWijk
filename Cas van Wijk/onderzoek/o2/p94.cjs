// Ronde 76 (Claude): idee uit ChatGPT-ronde 128 op tactiek 1.3. Bijkopen in een trend alleen als de oudste open positie
// van hetzelfde onderdeel al een stop op of boven de instap heeft (beschermd). mode: 'f2' alleen fase 2, 'f1' alleen fase 1, 'all'.
function protect(s,mode){const ok=t=>mode==='all'||(mode==='f2'?t===5:t===10);
 return {...s,orders(B,i,c,acct){const out=s.orders.call(s,B,i,c,acct)||[];if(!ok(acct.target))return out;
  const mine=acct.pos.filter(p=>p.tag===s.tag);if(!mine.length)return out;const o=mine.reduce((a,b)=>a.t<=b.t?a:b);
  const safe=o.d>0?o.sl>=o.e:o.sl<=o.e;return safe?out:out.filter(x=>x.tag!==s.tag)}}}
module.exports={protect};
