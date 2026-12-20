const {ser}=require('./all3.cjs'),{fund}=require('./engS.cjs'),{K2}=require('./cand2.cjs');const B=ser('H1');const part=+process.argv[2],np=+process.argv[3];let j=0;
const o={r:.45,brake:5,bf:.3};
if(process.argv[4]==='jaar'){for(const cost of ['real','high','x3'])for(const y of [2023,2024,2025]){const x=fund(B,K2(),{...o,cost},12,y,y+1);console.log('per startjaar',y,cost,'| eruit',(x.out*100).toFixed(0)+'%','|',x.pm.toFixed(2)+'%/mnd n',x.n)}
 for(const cost of ['real','high'])for(const m of [6,9]){const x=fund(B,K2(),{...o,cost},m,2023,2027);console.log(m+' mnd',cost,'| eruit',(x.out*100).toFixed(0)+'%','|',x.pm.toFixed(2)+'%/mnd n',x.n)}}
else{const V=[['basis',{}],['e0.3',{e:.3}],['e0.9',{e:.9}],['sk0.75',{sk:.75}],['sk1.25',{sk:1.25}],['tp0.5',{tpR:.5}],['tp1',{tpR:1}],['b7',{b:7}],['c18',{c:18}],['c22',{c:22}],['x21',{x:21}],['x22',{x:22}]];
 for(const [n,f] of V){if(j++%np!==part)continue;const x=fund(B,K2(.7,f),{...o,cost:'high'});console.log('buur',n.padEnd(7),'hoog | eruit',(x.out*100).toFixed(0)+'%','|',x.pm.toFixed(2)+'%/mnd')}}
