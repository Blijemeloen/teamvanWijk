// Ronde 17: challenge met funded-portefeuille, instelbare looptijd. args: JSON {r,r2,cap,rem(0/1/'zacht'),D,cost}
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const c=Object.assign({r:.6,r2:0,cap:4.5,rem:1,D:90,cost:'high'},JSON.parse(process.argv[2]||'{}'));const DAY=864e5,endT=Date.UTC(2026,11,1);const XM=MK.XAU.M();
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo([wrap(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7),wrap(gptA({M:XM,N:120,thr:2}),.8)]),w:1},
 {name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:.5}];
const A=api(mk),P=A.P,T=P.T;const at=t0=>{let lo=0,hi=T.length;while(lo<hi){const m=(lo+hi)>>1;if(T[m]<t0)lo=m+1;else hi=m}return lo};
const remF={1:b=>b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:1,zacht:b=>b<94?.2:b<96?.5:b<98?.75:1,nood:b=>b<94?.25:1,boost:b=>b<94?.1:b<96?.25:b<98?.4:b<99.5?.7:b>=102?1.25:1};
const mko=()=>{const o={r:c.r,cost:c.cost};if(c.r2)o.r2=c.r2;if(c.cap)o.eqCap=c.cap;if(c.rem)o.sz=({bal})=>remF[c.rem](bal);return o};
const run=t0=>{const tEnd=c.y26&&t0>=Date.UTC(2026,0,1)?endT:t0+c.D*DAY;const a=phase(P,at(t0),tEnd,10,mko());if(a.res!==1)return {ok:false,why:a.res<0?'f1-'+a.why:'f1-tijd'};const t2=(Math.floor(a.t/DAY)+1)*DAY;if(t2>=tEnd)return {ok:false,why:'f1-tijd'};const b=phase(P,at(t2),tEnd,5,mko());if(b.res!==1)return {ok:false,why:b.res<0?'f2-'+b.why:'f2-tijd'};return {ok:true,d:(b.t-t0)/DAY}};
const out=[];let all=0,okA=0,dd=[];for(const y of [2023,2024,2025,2026]){const a=Date.UTC(y,0,1),b=y===2026&&c.y26?Date.UTC(2026,2,1):Math.min(Date.UTC(y,11,31),endT-c.D*DAY);if(b<a)continue;let ok=0,n=0,why={};
 for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY;const r=run(t0);n++;if(r.ok){ok++;dd.push(r.d)}else why[r.why]=(why[r.why]||0)+1}all+=n;okA+=ok;out.push(`${y} ${ok}/${n}${b<Date.UTC(y,11,31)?'*':''} ${JSON.stringify(why)}`)}
dd.sort((x,y)=>x-y);const verlies=out.join(' ').match(/(max|dag)":(\d+)/g)?.reduce((s,x)=>s+ +x.split(':')[1],0)||0;
console.log(JSON.stringify(c),'|',out.join(' | '),`| totaal ${(okA/all*100).toFixed(0)}% geslaagd, ${(verlies/all*100).toFixed(0)}% door verlies, mediaan ${dd[dd.length>>1]?.toFixed(0)} d, p90 ${dd[Math.floor(dd.length*.9)]?.toFixed(0)} d`);
