// Ronde 27. Extra trendorders afhankelijk van de stop van het eerste nog open deel.
const assert=require('node:assert/strict');
function gate(s,mode){
  assert(['basis','eerste','portefeuille','half','goud','btc'].includes(mode));
  if(mode==='basis'||(mode==='goud'&&s.tag!=='T')||(mode==='btc'&&s.tag!=='B'))return s;
  return {...s,orders(B,i,ctx,account){
    const planned=s.orders(B,i,ctx,account);
    if(!planned.length)return planned;
    const pos=account.pos.filter(p=>p.tag===s.tag);
    if(!pos.length)return planned;
    const secured=p=>(p.sl-p.e)*p.d*p.u;
    const cover=mode==='portefeuille'?pos.reduce((v,p)=>v+secured(p),0):secured(pos[0]);
    if(cover>=0)return planned;
    // De gewichten van wrap en de markt worden al doorgegeven. Nooit vergroten.
    return mode==='half'?planned.map(o=>({...o,risk:(o.risk??1)*.5})):[];
  }};
}
module.exports={gate};
if(require.main===module){
  const pos=[{tag:'T',sl:99,e:100,d:1,u:1}];
  const s={tag:'T',orders:()=>[{risk:.7}]};
  const run=m=>gate(s,m).orders([],0,null,{pos});
  assert.equal(run('eerste').length,0);
  assert.equal(run('half')[0].risk,.35);
  assert.equal(run('btc')[0].risk,.7);
  pos[0].sl=101;
  pos.push({...pos[0],sl:98});
  assert.equal(run('eerste').length,1);
  assert.equal(run('portefeuille').length,0);
  pos.length=0;
  assert.equal(run('eerste').length,1);
  console.log('p47 controles OK');
}
