// Ronde 11b: blok-bootstrap van dagrendementen (doorlopend 2023-01 t/m 2026-11, zonder grenzen) -> kans eruit binnen 12 mnd met uitbetaling elke 10 handelsdagen en rem 3/0,5.
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const H=MK.XAU.H(),M=MK.XAU.M(),endT=Date.UTC(2026,11,1);const cost=process.argv[2]||'high';const nm=process.argv[3]||'combi';
const S={combi:()=>combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M,N:120,thr:2}),.8)]),L48:()=>donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false})}[nm]();
const A=api([{name:'XAU',H,M,cfg:MK.XAU,S,w:1}]);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;
const o={r:1,cost,noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const days=[];for(let i=1;i<rec.length;i++){const [d0,ref0,]=rec[i-1],[d1,ref1,wmin]=rec[i];days.push({ret:ref1/ref0-1,dip:Math.min(0,wmin/ref0-1),y:new Date(d0*864e5).getUTCFullYear()})}
// let op: wmin van dag i is het dieptepunt tijdens dag i-1 (vastgelegd bij dagwissel)
const ann=y=>{const z=days.filter(x=>x.y===y);return (z.reduce((p,x)=>p*(1+x.ret),1)-1)*100};console.log(nm,cost,'doorlopend bij r=1 (0,9% cap): jaren',[2023,2024,2025,2026].map(y=>ann(y).toFixed(0)+'%').join(' '),'| slechtste dag',(Math.min(...days.map(x=>x.dip))*100).toFixed(2)+'%');
let seed=7;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;
for(const r of [.3,.4,.45,.5,.6]){let out=0,paid=0;const NS=4000;for(let s=0;s<NS;s++){let bal=100,p=0,step=0;const n=260;let i=0;while(i<n){const st=Math.floor(rnd()*(days.length-20));for(let k=0;k<20&&i<n;k++,i++){const x=days[st+k];const f=r*(bal<97?.5:1);
   const ref=bal;if(ref*(1+x.dip*f)<=ref-5||ref*(1+x.dip*f)<=90){out++;i=1e9;break}bal*=1+x.ret*f;if(bal<=90){out++;i=1e9;break}if(++step%10===0&&bal>100){p+=bal-100;bal=100}}}
  paid+=p}console.log(`  risico ${r} (fractie van 0,9%-inzet = ${(r).toFixed(2)}): eruit ${(out/NS*100).toFixed(1)}%  uitbetaald/mnd ${(paid/NS/12).toFixed(2)}%`)}
