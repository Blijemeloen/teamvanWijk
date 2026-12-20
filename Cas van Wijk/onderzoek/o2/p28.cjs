// Ronde 14: oorzaak van uitval en structurele varianten (eenheden, stap, kanalen, BTC-instellingen). Rem3, hoge kosten, bootstrap.
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const V=JSON.parse(process.argv[2]),cost=V.cost||'high';const endT=Date.UTC(2026,11,1);const XH=MK.XAU.H(),XM=MK.XAU.M();
const T0={N:48,X:24,sk:3,U:4,step:.5,...(V.T||{})},B0={N:96,X:24,sk:3,U:2,step:1,...(V.B||{})};
const parts=[wrap(donH({...T0,tf:0,both:false,tag:'T'}),V.wT??.7),wrap(gptA({M:XM,N:120,thr:2}),V.wA??.8)];
if(V.T2)parts.push(wrap(donH({X:24,sk:3,U:2,step:.5,...V.T2,tf:0,both:false,tag:'T2'}),V.wT2||.3));
const mk=[{name:'XAU',H:XH,M:XM,cfg:MK.XAU,S:combo(parts),w:1}];
if((V.wB??.5)>0)mk.push({name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({...B0,tf:0,both:false}),w:V.wB??.5});
const A=api(mk);const T=A.P.T;let k0=0;while(T[k0]<Date.UTC(2023,0,2))k0++;const o={r:1,cost:V.cost||cost,noLimit:true,rec:[]};if(V.dayStop)o.sz=a=>a.eqNow()<a.ref*(1-V.dayStop/100)?(V.dayF??0):1;phase(A.P,k0,endT,1e9,o);const rec=o.rec;
const days=[];for(let i=1;i<rec.length;i++){const [d0,r0]=rec[i-1],[,r1,wm]=rec[i];if(new Date(d0*864e5).getUTCDay()%6===0&&r1===r0)continue;days.push({ret:r1/r0-1,dip:Math.min(0,wm/r0-1)})}
const PB=V.pay||{B:0,mode:'buf'};const pay=bal=>PB.mode==='buf'?(bal>100+PB.B?bal-100-PB.B:0):(bal>=100+PB.B?bal-100:0);const nd=Math.round(days.length/((endT-Date.UTC(2023,0,2))/864e5/365));const rule=V.deep?bal=>bal<V.deep[0]?V.deep[1]:bal<96?.25:bal<98?.4:bal<99.5?.7:1:bal=>bal<96?.25:bal<98?.4:bal<99.5?.7:1;
const worst=days.map(x=>x.dip).sort((a,b)=>a-b).slice(0,3).map(v=>(v*100).toFixed(1));
const out=[];for(const r of (V.rs||[.45,.5,.55])){let seed=V.seed||7;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;const NS=4000;let dead12=0,dayK=0,totK=0,paid=0;
 for(let s=0;s<NS;s++){let bal=100,p=0,step=0,i=0,dead=-1;while(i<nd&&dead<0){const st=Math.floor(rnd()*(days.length-(V.bl||20)));for(let k=0;k<(V.bl||20)&&i<nd;k++,i++){const x=days[st+k];const f=r*rule(bal);if(V.eqStop&&x.dip*f<=-V.eqStop/100*100/bal){bal-=V.eqStop*(1+(V.slipE||0));const q=pay(bal);if(++step%Math.round(nd/26)===0&&q>0){p+=q;bal-=q}continue}
  if(bal*(1+x.dip*f)<=bal-5){dead=i;dayK++;break}if(bal*(1+x.dip*f)<=90){dead=i;totK++;break}bal*=1+x.ret*f;if(bal<=90){dead=i;totK++;break}if(++step%Math.round(nd/26)===0){const q=pay(bal);if(q>0){p+=q;bal-=q}}}}
  paid+=p;if(dead>=0)dead12++}
 out.push('r'+r+' eruit '+(dead12/NS*100).toFixed(1)+'% (dag '+dayK+' / totaal '+totK+') · '+(paid/NS/12).toFixed(2)+'%/mnd')}
console.log(process.argv[3]||process.argv[2],'| slechtste dagdal(%) bij volle inzet',worst.join(' '),'|',out.join(' | '));
if(V.real){const res=[];for(const r of (V.rs||[.5])){let n=0,out=0,paid=0,minb=100;for(let s0=0;s0+nd<=days.length;s0+=5){n++;let bal=100,p=0,dead=false;for(let i=0;i<nd;i++){const x=days[s0+i],f=r*rule(bal);if(V.eqStop&&x.dip*f<=-V.eqStop/100*100/bal){bal-=V.eqStop*(1+(V.slipE||0));minb=Math.min(minb,bal);continue}if(bal*(1+x.dip*f)<=bal-5||bal*(1+x.dip*f)<=90){dead=true;break}bal*=1+x.ret*f;minb=Math.min(minb,bal);if(bal<=90){dead=true;break}if((i+1)%Math.round(nd/26)===0){const q=pay(bal);if(q>0){p+=q;bal-=q}}}if(dead)out++;paid+=p}
 res.push('r'+r+': starts '+n+', eruit '+out+', gem. '+(paid/n/12).toFixed(2)+'%/mnd, laagste saldo '+minb.toFixed(1))}console.log('ECHTE VOLGORDE',res.join(' | '))}
