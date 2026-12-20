// Ware uitgangssituatie op M15 met strenge uitvoering (geen doel in de instapbar, stop vóór doel, echte spread)
const {evalS,fund}=require('./engS.cjs'),{ser}=require('./all3.cjs'),SH=require('./stratH.cjs');SH.setStep(9e5);const {donH,donC}=SH;const B=ser('M15');
const fmt=x=>Object.entries(x).map(([y,v])=>y+' '+v.ok).join(' ');const m=4;
const cands={'#5 trend 4×0,9':()=>donH({N:36*m,X:24*m,sk:4,U:4,step:.5,tf:0,an:48*m})};
for(const [n,f] of Object.entries(cands))for(const cost of ['real','high']){console.log(n,'M15',cost,'challenge',fmt(evalS(B,f(),{r:.9,cost,noSameTP:true})));for(const [r,U] of [[.3,2],[.45,2],[.45,4]]){const x=fund(B,donH({N:36*m,X:24*m,sk:4,U,step:.5,tf:0,an:48*m}),{r,brake:5,bf:.3,cost,noSameTP:true});console.log('   funded',U+'×'+r,'+rem',cost,'eruit',(x.out*100).toFixed(0)+'%',x.pm.toFixed(2)+'%/mnd')}}
