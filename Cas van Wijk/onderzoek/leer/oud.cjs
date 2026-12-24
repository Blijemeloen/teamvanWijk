// Ronde 117 C: alle trades van één trendonderdeel van 1.3 bij FTMO-kosten, met het nummer van de eenheid, en de uurkoersen erbij.
// node leer/oud.cjs <T|B|A> <mt5|oud> <uitmap>   (oud: koersen in TVW_OUD; A = het Azië-deel, ronde 123; nr is daar de richting 1 of -1)
// Ronde 124, alleen bij oud: daarachter <beginjaar> en <wijdte> (stop en stap zoveel keer 3 en 1 ATR), voor koersen zonder hoog en laag: node leer/oud.cjs B oud <uitmap> 2014 2.2
const fs=require('fs'),R=require('path').join(__dirname,'..')+'/',{MK}=require(R+'o2/mkt.cjs'),{prep,phase}=require(R+'o2/engP.cjs'),{donH}=require(R+'o2/stratH.cjs'),{wrap}=require(R+'o2/cand2.cjs');
const [,,k,bron,uit,van,wijd]=process.argv,goud=k!=='B',f=wijd==null?1:+wijd;if(!/^[TBA]$/.test(k)||!/^(mt5|oud)$/.test(bron)||!uit||(van!=null&&(bron!=='oud'||!(+van>=2005&&+van<=2026)))||!(f>=.5&&f<=5)){console.error('Gebruik: node leer/oud.cjs T|B|A mt5|oud uitmap, bij oud ook [beginjaar] [wijdte]');process.exit(1)}
if(bron==='oud')require(R+'oud/laad.cjs').laad(MK,van!=null?+van:goud?2007:2018,2026,{deel:goud?'goud':'btc'});
const n=goud?'XAU':'BTC5',F=goud?{gs:1.45,gc:.14,sw:1.7}:{gs:.5,gc:6.5,sw:8.3},kk=1.6,cfg={...MK[n],sp:b=>F.gs*1e-4*b.c/kk,com:F.gc*1e-4/kk,swL:F.sw*1e-4,swS:0};
const basis=goud?{N:48,X:24,sk:3*f,U:4,step:f}:{N:96,X:24,sk:3*f,U:3,step:f},H=MK[n].H(),S0=k==='A'?wrap(require(R+'o2/stratA.cjs').gptA({M:MK.XAU.M(),N:120,thr:2}),.8):wrap(donH({...basis,tf:0,both:false,tag:k}),goud?.7:.5);
// het nummer van de eenheid reist mee met de order (ent is anders alleen het instapniveau)
const S={...S0,orders:(B,i,c,a)=>(S0.orders.call(S0,B,i,c,a)||[]).map(o=>({...o,group:{nr:a.pos.length}}))};
const P=prep([{name:n,H,M:MK[n].M(),cfg,S,w:1}]),rij=[];phase(P,0,Date.UTC(2026,11,19),1e9,{r:1,sw7:true,cost:'high',noLimit:true,book:{push(p){p.sl0=p.sl;rij.push(p)}}});
fs.writeFileSync(`${uit}/${k}-${bron}-trades.csv`,'tin,tout,nr,R\n'+rij.filter(p=>p.tc!=null&&(van==null||p.t>=Date.UTC(+van,0,1))).map(p=>[p.t,p.tc+9e5,k==='A'?p.d:p.group.nr,((p.net+p.u*(p.close-p.e)*p.d)/(p.u*Math.abs(p.e-p.sl0))).toFixed(5)].join(',')).join('\n'));
fs.writeFileSync(`${uit}/${k}-${bron}-uur.csv`,'t,o,h,l,c\n'+H.map(b=>[b.t,b.o,b.h,b.l,b.c].join(',')).join('\n'));console.log(k,bron,'trades',rij.length);
