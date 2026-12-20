// Zelfde regels op M15 (perioden ×4 zodat ze dezelfde tijd beslaan) en M30 (×2)
const {evalS,fund}=require('./engS.cjs'),{ser}=require('./all3.cjs'),{donH,fadeF,combo}=require('./stratH.cjs'),{wrap}=require('./cand2.cjs');
const K=(m,tw=.7)=>combo([wrap(donH({N:36*m,X:24*m,sk:4,U:4,step:.5,tf:0,an:48*m,tag:'T'}),tw),wrap(fadeF({a:0,b:6,c:20,x:23,e:.6,sk:1,tpR:.75,an:48*m,tag:'F'}),1)]);
const tf=process.argv[2],m={H1:1,M30:2,M15:4}[tf];const B=ser(tf);require('./stratH.cjs').setStep(36e5/m);
const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${v.ok}`).join(' ');
for(const cost of ['real','high']){console.log(tf,'challenge',cost,fmt(evalS(B,K(m),{r:.9,cost})));const f=fund(B,K(m),{r:.45,brake:5,bf:.3,cost});console.log(tf,'funded 0,45+rem',cost,'eruit',(f.out*100).toFixed(0)+'%',f.pm.toFixed(2)+'%/mnd')}
