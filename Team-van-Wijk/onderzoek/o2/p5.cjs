const {MK}=require('./mkt.cjs'),{api}=require('./engP.cjs'),{donH}=require('./stratH.cjs');
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);
const A=api([{name:'XAU',H,M,cfg:MK.XAU,S:donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false}),w:1}]);
const R=A.evalP({r:.9,cost:'real'},undefined,endT);for(const y in R)console.log(y,R[y].ok,JSON.stringify(R[y].why));
