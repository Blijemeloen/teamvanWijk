// Maakt het kantoorblok voor het resultaatlijn-filter van 1.2, 1.3 en de rustige trend: onderzoekscode (engP, stratH, stratG, stratA) ongewijzigd ingebed + schaduwberekening.
const fs=require('fs');const rd=f=>fs.readFileSync(__dirname+'/'+f,'utf8');
const euDST=rd('mkt.cjs').match(/const euDST=[^\n]*?;return t>=ls\(2\)&&t<ls\(9\)\};/)[0];
const mods={'./mkt.cjs':euDST+'\nmodule.exports={euDST};','./engP.cjs':rd('engP.cjs'),'./stratH.cjs':rd('stratH.cjs'),'./stratG.cjs':rd('stratG.cjs'),'./stratA.cjs':rd('stratA.cjs')};
for(const [k,v] of Object.entries(mods))if(/<\/script|require\('fs'\)|process\./.test(v))throw Error('niet inbedbaar: '+k);
const out=`// V27.41 · tactiek 1.2: resultaatlijn-filter. De rekencode hieronder is de onderzoekscode (o2/engP, stratH, stratG, stratA), ongewijzigd ingebed.
const tvwSim=(()=>{const cache={},src={
${Object.entries(mods).map(([k,v])=>JSON.stringify(k)+':function(module,exports,require){\n'+v+'\n}').join(',\n')}};
 const req=n=>{if(cache[n])return cache[n].exports;const m={exports:{}};cache[n]=m;src[n](m,m.exports,req);return m.exports};return {req};})();
const tvwShadowEF=60, tvwShadowEG=.5;
// Schaduwcurve: het challenge-pakket op vast risico (r1, plafond 4,5%/0,70, hoge kosten) over de lange MT5-historie. Stand voor vandaag:
// saldo bij de start van gisteren tegenover het gemiddelde van de 60 dagen ervoor (alleen verleden). Onder het gemiddelde: risico × 0,5.
// V27.48: met rust=true is het de resultaatlijn van de rustige trend zelf (r1, plafond 8,23%, onderzoek ronde 111), verder precies hetzelfde.
function tvwShadowCompute(gold,btc,now=Date.now(),rust=false){
  const {prep,phase}=tvwSim.req('./engP.cjs'),{donH,combo}=tvwSim.req('./stratH.cjs'),{gptA}=tvwSim.req('./stratA.cjs'),{euDST}=tvwSim.req('./mkt.cjs');
  const wrap=(s,rk)=>({...s,orders:(B,i,c,a)=>(s.orders.call(s,B,i,c,a)||[]).map(o=>({...o,risk:rk})),...(s.sub?{sub:(M,j,c,a)=>(s.sub.call(s,M,j,c,a)||[]).map(o=>({...o,risk:rk}))}:{})});
  const S=a=>(a||[]).map(b=>({...b,t:b.t+(euDST(b.t)?3:2)*36e5}));
  const xh=S(gold?.H1),xm=S(gold?.M15),bh=S(btc?.H1),bm=S(btc?.M15);
  if(xh.length<5000||xm.length<20000)return {ok:null,reason:"lange goudhistorie te kort ("+xh.length+" H1 / "+xm.length+" M15, nodig 5000 / 20000)"};
  if(bh.length<2500||bm.length<9000)return {ok:null,reason:"lange BTC-historie te kort ("+bh.length+" H1 / "+bm.length+" M15, nodig 2500 / 9000). Gebruik TeamVanWijk 2.23."};
  const XAU={sp:b=>Math.max(b.sp||0,8)/100,com:.00003,swL:.0002,swS:.00005},BTC={sp:b=>(b.sp||0)/100,com:.00005,swL:.0006,swS:.0006};
  const ruim=p=>{const D=donH({sk:3,step:1,tf:0,both:false,...p});return {...D,orders(B,i,c,a){return (D.orders.call(this,B,i,c,a)||[]).map(o=>({...o,sl:Math.min(c.xl[i],o.px-2*c.a[i])}));}};};
  const P=prep(rust?[{name:'XAU',H:xh,M:xm,cfg:XAU,S:wrap(ruim({N:48,X:24,U:4,tag:'T'}),.7),w:1},{name:'BTC5',H:bh,M:bm,cfg:BTC,S:ruim({N:144,X:36,U:3,tag:'B'}),w:.5}]:
   [{name:'XAU',H:xh,M:xm,cfg:XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:xm,N:120,thr:2}),.8)]),w:1},
    {name:'BTC5',H:bh,M:bm,cfg:BTC,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}]);
  const o={r:1,cost:'high',noLimit:true,rec:[],eqCap:rust?8.23:4.5/.7};phase(P,0,Infinity,1e9,o);
  const v=o.rec.map(x=>x[1]),d=o.rec.map(x=>x[0]),today=Math.floor((now+(euDST(now)?3:2)*36e5)/864e5);
  const i=d.at(-1)===today?v.length-1:v.length;
  if(i<tvwShadowEF+1)return {ok:null,reason:"te weinig dagen in de schaduwcurve ("+i+")"};
  let s=0;for(let j=i-tvwShadowEF;j<i;j++)s+=v[j];const mean=s/tvwShadowEF;
  return {ok:v[i-1]>=mean,last:v[i-1],mean,day:today,days:i};
}
`;
fs.writeFileSync(__dirname+'/shadow-block.js',out);console.log('blok',out.length,'tekens');
