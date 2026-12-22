// Schrijft H1-balken met spread (prijsdollars) voor goud en BTC. Gebruik: node patronen/data.cjs <uitmap>
const {MK}=require('../o2/mkt.cjs'),fs=require('fs'),out=process.argv[2];fs.mkdirSync(out,{recursive:true});
for(const n of ['XAU','BTC5']){const m=MK[n],H=m.H().filter(b=>b.t>=Date.UTC(2023,0,1));fs.writeFileSync(`${out}/${n}.csv`,'t,o,h,l,c,sp\n'+H.map(b=>[b.t,b.o,b.h,b.l,b.c,m.sp(b)].join(',')).join('\n'));console.log(n,H.length)}
