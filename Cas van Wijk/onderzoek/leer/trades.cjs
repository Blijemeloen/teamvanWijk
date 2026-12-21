// Ronde 90: alle trades van pakket 1.3 (doorlopend, zonder rem, filter of verliesgrens) met uitkomst in R en uurkenmerken.
// Gebruik: node leer/trades.cjs <kosten> <uitmap>. Kenmerken op uur t gebruiken alleen balken t/m het slot van uur t.
const fs=require('fs'),path=require('path'),O=path.join(__dirname,'..','o2')+'/';
const {MK}=require(O+'mkt.cjs'),{prep,phase}=require(O+'engP.cjs'),{donH,combo}=require(O+'stratH.cjs'),{gptA}=require(O+'stratA.cjs'),{wrap}=require(O+'cand2.cjs');
const cost=process.argv[2]||'high',out=process.argv[3];
const XM=MK.XAU.M(),gold=[wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)];
const btc=[wrap(donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false,tag:'B'}),1)];
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo(gold),w:1},{name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:combo(btc),w:.5}];
const P=prep(mk),rows=[],endT=Date.UTC(2026,11,1);
phase(P,0,endT,1e9,{r:1,cost,noLimit:true,book:{push(p){p.sl0=p.sl;rows.push(p)}}});
const L=['tag,dir,tin,tout,R'];for(const p of rows){if(p.tc==null)continue;L.push([p.tag,p.d,p.t,p.tc+9e5,((p.net+p.u*(p.close-p.e)*p.d)/(p.u*Math.abs(p.e-p.sl0))).toFixed(5)].join(','))}
fs.mkdirSync(out,{recursive:true});fs.writeFileSync(out+`/trades-${cost}.csv`,L.join('\n'));
for(const m of mk)fs.writeFileSync(out+`/h1-${m.name}.csv`,'t,o,h,l,c\n'+m.H.map(b=>[b.t,b.o,b.h,b.l,b.c].join(',')).join('\n'));
console.log(cost,'posities',rows.length,'gesloten',L.length-1);
