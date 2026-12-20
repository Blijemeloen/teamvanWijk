// Ronde 12: portefeuille goud(L48+A) + crypto-trend, stresstest + strengere rem.
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const endT=Date.UTC(2026,11,1);const cost=process.argv[2],set=process.argv[3];
const XH=MK.XAU.H(),XM=MK.XAU.M();const gold=()=>({name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1});
const cr=(k,N,X,w)=>({name:k,H:MK[k].H(),M:MK[k].M(),cfg:MK[k],S:donH({N,X,sk:3,U:2,step:1,tf:0,both:false}),w});
const sets={goud:()=>[gold()],g_c3:()=>[gold(),cr('BTC5',96,24,.3),cr('ETH5',96,24,.3)],g_c5:()=>[gold(),cr('BTC5',96,24,.5),cr('ETH5',96,24,.5)],g_b5:()=>[gold(),cr('BTC5',96,24,.5)],g_c3s:()=>[gold(),cr('BTC5',168,48,.3),cr('ETH5',168,48,.3)]};
const A=api(sets[set]());const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:1,cost,noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const days=[];for(let i=1;i<rec.length;i++){const [d0,r0]=rec[i-1],[,r1,wm]=rec[i];if(new Date(d0*864e5).getUTCDay()%6===0&&r1===r0)continue;days.push({ret:r1/r0-1,dip:Math.min(0,wm/r0-1),y:new Date(d0*864e5).getUTCFullYear()})}
const ann=y=>{const z=days.filter(x=>x.y===y);return (z.reduce((p,x)=>p*(1+x.ret),1)-1)*100};
let seed=7;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;const nd=Math.round(days.length/((endT-Date.UTC(2023,0,2))/864e5/365));
const res=[];for(const [ra,rb] of [[3,.5],[2,.3]])for(const r of [.3,.4,.5]){seed=7;let out=0,paid=0;const NS=4000;for(let s=0;s<NS;s++){let bal=100,p=0,step=0,i=0;while(i<nd){const st=Math.floor(rnd()*(days.length-20));for(let k=0;k<20&&i<nd;k++,i++){const x=days[st+k];const f=r*(bal<100-ra?rb:1);
 if(bal*(1+x.dip*f)<=bal-5||bal*(1+x.dip*f)<=90){out++;i=1e9;break}bal*=1+x.ret*f;if(bal<=90){out++;i=1e9;break}if(++step%Math.round(nd/26)===0&&bal>100){p+=bal-100;bal=100}}}paid+=p}
 res.push(`rem ${ra}/${rb} r${r}: eruit ${(out/NS*100).toFixed(1)}% ${(paid/NS/12).toFixed(2)}%/mnd`)}
console.log(set,cost,'jaar',[2023,2024,2025,2026].map(y=>ann(y).toFixed(0)+'%').join(' '),'| dagen/jr',nd,'\n  '+res.join('\n  '));
