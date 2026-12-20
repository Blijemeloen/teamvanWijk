// Ronde 16: sluit-alles bij dagverlies (EA SluitBijDagverliesPct) echt in de motor. Per risico r: motor met drempel X/r, daarna bootstrap + echte volgorde.
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const X=+process.argv[2],r=+process.argv[3],cost=process.argv[4]||'high',BUF=+(process.argv[5]??3);const endT=Date.UTC(2026,11,1);const XH=MK.XAU.H(),XM=MK.XAU.M();
const mk=[{name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}];
const A=api(mk);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:1,cost,noLimit:true,rec:[]};if(X>0)o.eqStop=X/r;if(+process.argv[6])o.riskCap=+process.argv[6]/r;if(+process.argv[7])o.eqCap=+process.argv[7]/r;phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const days=[];for(let i=1;i<rec.length;i++){const [d0,r0]=rec[i-1],[,r1,wm]=rec[i];if(new Date(d0*864e5).getUTCDay()%6===0&&r1===r0)continue;days.push({ret:r1/r0-1,dip:Math.min(0,wm/r0-1)})}
const nd=Math.round(days.length/((endT-Date.UTC(2023,0,2))/864e5/365));const rule=bal=>bal<94?.1:bal<96?.25:bal<98?.4:bal<99.5?.7:1;const pay=bal=>bal>100+BUF?bal-100-BUF:0;
const res=[];for(const [seed,BL] of [[7,20],[23,10],[23,40]]){let sd=seed;const rnd=()=>(sd=(sd*1103515245+12345)%2147483648)/2147483648;const NS=4000;let dead=0,dk=0,paid=0;
 for(let s=0;s<NS;s++){let bal=100,p=0,step=0,i=0,dd=false;while(i<nd&&!dd){const st=Math.floor(rnd()*(days.length-BL));for(let k=0;k<BL&&i<nd;k++,i++){const x=days[st+k];const f=r*rule(bal);
  if(bal*(1+x.dip*f)<=bal-5){dd=true;dk++;break}if(bal*(1+x.dip*f)<=90){dd=true;break}bal*=1+x.ret*f;if(bal<=90){dd=true;break}if(++step%Math.round(nd/26)===0){const q=pay(bal);if(q>0){p+=q;bal-=q}}}}if(dd)dead++;paid+=p}
 res.push((dead/NS*100).toFixed(1)+'% (dag '+dk+') · '+(paid/NS/12).toFixed(2))}
let n=0,out=0,paid=0,minb=100;for(let s0=0;s0+nd<=days.length;s0+=5){n++;let bal=100,p=0,dd=false;for(let i=0;i<nd;i++){const x=days[s0+i],f=r*rule(bal);if(bal*(1+x.dip*f)<=bal-5||bal*(1+x.dip*f)<=90){dd=true;break}bal*=1+x.ret*f;minb=Math.min(minb,bal);if((i+1)%Math.round(nd/26)===0){const q=pay(bal);if(q>0){p+=q;bal-=q}}}if(dd)out++;paid+=p}
console.log('sluit bij '+X+'% · r'+r+' · '+cost+' · buffer '+BUF+' | bootstrap (zaad/blok 7/20, 23/10, 23/40): '+res.join(' ; ')+' | echt: '+out+'/'+n+' eruit, '+(paid/n/12).toFixed(2)+'%/mnd, laagste '+minb.toFixed(1)+' | geweigerd '+(o._capped||0)+' strakker '+(o._tight||0));
