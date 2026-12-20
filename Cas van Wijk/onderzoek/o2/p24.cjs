// eruit-kans bij 6/9/12 mnd: stresstest goud+BTC, rem 2/0,3
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const endT=Date.UTC(2026,11,1);const cost=process.argv[2],withB=process.argv[3]==='btc';const XH=MK.XAU.H(),XM=MK.XAU.M();
const mk=[{name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:.5,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1}];
if(withB)mk.push({name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:2,step:1,tf:0,both:false}),w:.5});
const A=api(mk);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:1,cost,noLimit:true,rec:[]};phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const days=[];for(let i=1;i<rec.length;i++){const [d0,r0]=rec[i-1],[,r1,wm]=rec[i];if(new Date(d0*864e5).getUTCDay()%6===0&&r1===r0)continue;days.push({ret:r1/r0-1,dip:Math.min(0,wm/r0-1)})}
const nd=Math.round(days.length/((endT-Date.UTC(2023,0,2))/864e5/365));let seed=7;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;
for(const r of [.3,.4,.5]){seed=7;const NS=4000;const outAt=[0,0,0];let paid=0;for(let s=0;s<NS;s++){let bal=100,p=0,step=0,i=0,dead=-1;while(i<nd&&dead<0){const st=Math.floor(rnd()*(days.length-20));for(let k=0;k<20&&i<nd;k++,i++){const x=days[st+k];const f=r*(bal<98?.3:1);
 if(bal*(1+x.dip*f)<=bal-5||bal*(1+x.dip*f)<=90){dead=i;break}bal*=1+x.ret*f;if(bal<=90){dead=i;break}if(++step%Math.round(nd/26)===0&&bal>100){p+=bal-100;bal=100}}}
 paid+=p;if(dead>=0){if(dead<nd/2)outAt[0]++;if(dead<nd*.75)outAt[1]++;outAt[2]++}}
 console.log(withB?'goud+BTC':'goud',cost,'r'+r,'eruit na 6/9/12 mnd:',outAt.map(v=>(v/NS*100).toFixed(1)+'%').join(' / '),'| uitbetaald',(paid/NS/12).toFixed(2)+'%/mnd')}
