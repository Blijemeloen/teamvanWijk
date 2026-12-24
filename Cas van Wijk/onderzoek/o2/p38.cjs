// Ronde 19: challenge binnen 90 d. Extra onderdelen + inhaalregel. JSON {r,a,mx,rem,cap,D,cost,gs,gsN,gsTf,bs,eth,aw,tw,bw}
const {MK}=require('./mkt.cjs'),{api,phase}=require('./engP.cjs'),{donH,combo}=require('./stratH.cjs'),{gptA}=require('./stratA.cjs'),{wrap}=require('./cand2.cjs');
const c=Object.assign({r:.7,a:0,mx:1.3,rem:1,cap:4.5,D:90,cost:'high',gs:0,gsN:48,gsTf:50,bs:0,eth:0,aw:.8,tw:.7,bw:.5},JSON.parse(process.argv[2]||'{}'));const DAY=864e5,endT=Date.UTC(2026,11,c.through18===true?19:1),JR=c.years||[2023,2024,2025,2026];
// Ronde 97: oud=true rekent op OANDA-goud en Binance-BTC (oud/laad.cjs), years = te tellen startjaren.
if(c.oud)require('../oud/laad.cjs').laad(MK,Math.min(...JR),Math.min(2026,Math.max(...JR)+Math.ceil(c.D/365)),{deel:c.oudDeel,mtSp:c.mtSp});
const shortOnly=s=>({...s,orders:(B,i,cc,a)=>(s.orders.call(s,B,i,cc,a)||[]).filter(o=>o.dir<0)});
// Ronde 95: btcF = BTC met FTMO-commissie (6,5 bp heen en terug, vast) en halve spread; altw = 10 crypto's met de BTC-trendregel.
if(c.btcF){const k={real:1,high:1.6,x3:2.5}[c.cost],s0=MK.BTC5.sp;MK.BTC5.com=.00065/k;MK.BTC5.sp=b=>s0(b)/2}
if(c.altw)c.ext=(c.ext||[]).concat((c.alts||['XRP','LTC','ADA','DOGE','DOT','SOL','AVAX','LINK','BNB','BCH']).map(m=>({m,N:c.altN||96,X:24,sk:3,U:c.altU||3,both:!!c.altB,w:c.altw})));
const XM=MK.XAU.M();const gold=[wrap(donH({N:48,X:24,sk:3,U:c.tu||4,step:c.ts||1,...c.kan?.T,tf:c.ttf||0,both:false,tag:'T'}),c.tw),wrap(gptA({M:XM,N:120,thr:2}),c.aw)];
// Ronde 110: az={...} = andere versies van het Azië-onderdeel (o2/p110.cjs). kan={T:{...},B:{...}} = andere kanaallengte, uitstap, stop, eenheden of stap voor goudtrend en BTC-trend, bijvoorbeeld {B:{X:36}}.
if(c.az)gold[1]=wrap(require('./p110.cjs').azie(XM,c.az),c.aw);
if(c.gs)gold.push(wrap(shortOnly(donH({N:c.gsN,X:24,sk:3,U:2,step:1,tf:c.gsTf,tag:'S'})),c.gs));
const btc=[wrap(donH({N:96,X:24,sk:3,U:3,step:1,...c.kan?.B,tf:c.btf||0,both:false,tag:'B'}),1)];if(c.bs)btc.push(wrap(shortOnly(donH({N:96,X:24,sk:3,U:2,step:1,tf:50,tag:'BS'})),c.bs/c.bw));
// Optioneel onderzoek, dezelfde ordergrootte als in de losse proef bij r=0,70.
if(c.impuls){
 if(![1,-1].includes(c.impuls))throw Error('impuls moet 1 of -1 zijn');
 gold.push(wrap(require('./p45.cjs').make(c.impuls,2).S,.5));
}
if(c.btcfase)btc[0]=wrap(require('./p107.cjs').btcfase(c.btcfase,{N:96,X:24,sk:3,U:3,step:1,tf:0,tag:'B'}),1);
if(c.gate){
 const {gate}=require('./p47.cjs');
 gold[0]=gate(gold[0],c.gate);
 btc[0]=gate(btc[0],c.gate);
}
if(c.reject)gold.push(wrap(require("./p49.cjs").rejection(c.reject),.5));
if(c.retest)gold.push(wrap(require("./p52.cjs").retest(c.retest),.5));
if(c.patient){if(c.value)throw Error("V dubbel");gold.push(require("./p63.cjs").patient(c.patient))}
if(c.value)gold.push(wrap(require("./p59.cjs").value(c.value),.5));
if(c.prot){const {protect}=require('./p94.cjs');gold[0]=protect(gold[0],c.prot);if(c.protB)btc[0]=protect(btc[0],c.prot)}
if(c.macro){const {macro}=require('./p96.cjs');gold[0]=macro(gold[0],c.macro);if(c.macroA)gold[1]=macro(gold[1],c.macro)}
// Ronde 90: risicofactor per onderdeel, richting en uur uit leer/model.py (alleen verleden). Uren zonder voorspelling: ×1.
if(c.meta){const F=JSON.parse(require('fs').readFileSync(c.meta,'utf8')),mt=s=>({...s,orders:(B,i,cc,a)=>(s.orders.call(s,B,i,cc,a)||[]).map(o=>({...o,risk:(o.risk??1)*(F[o.tag+'|'+o.dir+'|'+B[i].t]??1)}))});gold[0]=mt(gold[0]);gold[1]=mt(gold[1]);btc[0]=mt(btc[0])}
// Ronde 96: marktinformatie. info={T:bron,A:bron,B:bron,lo} halveert risico op ongunstige dagen; infoG/infoB={id,w,sk} = eigen koopsignaal.
if(c.info){const {gate}=require('./p100.cjs');if(c.info.T)gold[0]=gate(gold[0],c.info.T,c.info.lo);if(c.info.A)gold[1]=gate(gold[1],c.info.A,c.info.lo);if(c.info.B)btc[0]=gate(btc[0],c.info.B,c.info.lo)}
if(c.infoG)gold.push(wrap(require('./p100.cjs').eigen(c.infoG),c.infoG.w));if(c.infoB)btc.push(wrap(require('./p100.cjs').eigen(c.infoB),c.infoB.w/c.bw));
// Ronde 97: londen=gewicht, eigen onderdeel L (o2/p101.cjs). aw=0 of tw=0 zet Azië of goudtrend uit.
if(c.londen)gold.push(wrap(require('./p101.cjs').londen(c.lon||{}),c.londen));
// Ronde 94: nacht={w,b,sk} goud in de Aziatische uren; snel={w,N,X,sk,U} extra kortere goudtrend.
if(c.nacht)gold.push(wrap(require('./p99.cjs').nacht(c.nacht),c.nacht.w));
if(c.snel)gold.push(wrap(donH({N:c.snel.N||24,X:c.snel.X||12,sk:c.snel.sk||1.6,U:c.snel.U||1,step:1,tf:0,both:false,tag:'M'}),c.snel.w));
// Ronde 93: patroonsignalen erbij. pat={f:bestand,g:gewicht goud,b:gewicht BTC (telt nog mee met bw)}
if(c.pat){const {pattern}=require('./p98.cjs');if(c.pat.g)gold.push(wrap(pattern(c.pat.f,'XAU'),c.pat.g));if(c.pat.b)btc.push(wrap(pattern(c.pat.f,'BTC5'),c.pat.b/c.bw))}
if(c.confirm)gold[0]=require("./p67.cjs").confirm(gold[0],c.confirm);
if(c.pyramid)gold[0]=require("./p80.cjs").pyramid(gold[0],c.pyramid);
if(c.strength)gold[0]=require("./p86.cjs").strength(gold[0],c.strength);
if(c.failed)gold[0]=require('./p84.cjs').failed(gold[0],c.failed);
if(c.shape)gold[0]=require("./p82.cjs").shape(gold[0],c.shape);
if(c.replay)gold[1]=wrap(require("./p73.cjs").replay(XM,c.replay==="positief"),c.aw);
if(c.morning)gold[1]=require("./p76.cjs").morning(gold[1],c.morning);
if(c.health)gold[1]=require("./p77.cjs").health(gold[1],XM,c.health);
if(c.bias)gold[1]=require("./p78.cjs").bias(gold[1],c.bias);
if(c.omit){
 if(gold.map(s=>s.tag).join("")!=="TAV"||!["T","A","V"].includes(c.omit)||c.sg)throw Error("Verwacht TAV en één uitsluiting");
 gold.splice(gold.findIndex(s=>s.tag===c.omit),1);
}
// Ronde 103 B: snT/snB = [kanaallengtes] geeft elke trendeenheid van goud/BTC een eigen lengte in plaats van bijkopen.
if(c.snT)gold.splice(0,1,...require('./p103.cjs').snelheden(c.snT,'T').map(s=>wrap(s,c.tw)));if(c.snB)btc.splice(0,1,...require('./p103.cjs').snelheden(c.snB,'B').map(s=>wrap(s,1)));
// Ronde 110 E: ruim={T:[{N,X,U,step,smin,w}],B:[...]} vervangt goudtrend en BTC-trend door een of meer trends met de stop op de uitstapgrens (w = risico in % per trade bij r=1). plafIn=4.5: geen nieuwe trade als het open risico daarmee boven dit deel komt.
if(c.ruim){const {ruim}=require('./p110.cjs'),mak=(L,t)=>L.map((e,i)=>wrap(ruim({smin:2,step:1,U:2,...e,tag:t+(i||'')}),t==='B'?e.w/c.bw:e.w));if(c.ruim.T)gold.splice(0,1,...mak(c.ruim.T,'T'));if(c.ruim.B)btc.splice(0,1,...mak(c.ruim.B,'B'))}
// Ronde 111 E: kort={T:[{N,X,U,step,smin,w}],B:[...]} = verkoopkant met de stop op de uitstapgrens erbij (w = risico in % per trade bij r=1).
if(c.kort){const {ruim}=require('./p110.cjs');for(const [lijst,t] of [[gold,'T'],[btc,'B']])lijst.push(...(c.kort[t]||[]).map((e,i)=>wrap(ruim({smin:2,step:1,U:3,...e,kort:true,tag:t+'K'+i}),t==='B'?e.w/c.bw:e.w)))}
// Ronde 129: naast={T:[{N,X,U,w}],B:[...]} = zulke trends met ruimte erbij, naast de gewone (zelfde velden als ruim). Samen met de gewone trend één idee, dus dezelfde grens per idee.
if(c.naast){const {ruim}=require('./p110.cjs');for(const [lijst,t] of [[gold,'T'],[btc,'B']])lijst.push(...(c.naast[t]||[]).map((e,i)=>wrap(ruim({smin:2,step:1,U:2,...e,tag:t+'N'+i}),t==='B'?e.w/c.bw:e.w)))}
// Ronde 117: nieuw={T:{...},B:{...}} = veranderde goudtrend en BTC-trend (velden in o2/p117.cjs), ook in de resultaatlijn.
if(c.nieuw){const {verander}=require('./p117.cjs');if(c.nieuw.T)gold[0]=verander(gold[0],c.nieuw.T);if(c.nieuw.B)btc[0]=verander(btc[0],c.nieuw.B)}
// Ronde 120: poort={T:{premie:nr,doe:'hoger'},B:{...}} = instapvoorwaarde uit o2/p112.cjs op de goudtrend of BTC-trend (bestand in TVW_PREMIE), ook in de resultaatlijn.
if(c.poort){const {poort}=require('./p112.cjs');if(c.poort.T)gold[0]=poort(gold[0],c.poort.T);if(c.poort.B)btc[0]=poort(btc[0],c.poort.B)}
// Ronde 111 D: later={dag:90,T:[{...}],B:[{...}]} = na zoveel dagen vanaf de start openen alleen nog deze trends met ruimte (zelfde velden als ruim). Open posities lopen gewoon uit; de resultaatlijn blijft die van het gewone pakket.
if(c.later){const {ruim}=require('./p110.cjs'),na=t=>startT>0&&(t-startT)/DAY>=c.later.dag,poort=(S,w)=>({...S,orders(B,i,cc,a){return na(B[i].t)===w?S.orders.call(this,B,i,cc,a):[]}}),mak=(L,t)=>(L||[]).map((e,i)=>poort(wrap(ruim({smin:2,step:1,U:2,...e,tag:t+'R'+i}),t==='B'?e.w/c.bw:e.w),true));
 for(const [lijst,t] of [[gold,'T'],[btc,'B']]){lijst.forEach((S,i)=>lijst[i]=poort(S,false));lijst.push(...mak(c.later[t],t))}}
// Ronde 105 L: tegen de massa (flow/massa.cjs, TVW_FLOW). massa=[{n:'BTC',w:.5},{n:'ETH',w:.5}]: BTC loopt mee in de BTC-markt, elke andere munt krijgt een eigen markt.
const LM=c.massa&&require('../flow/massa.cjs');if(LM)for(const e of c.massa)if(e.n==='BTC')btc.push(wrap(LM.deel(e),e.w/c.bw));
// Ronde 107 E: anders={gs,bs,ext,wissel} = onderdelen die alleen mogen instappen als de resultaatlijn van 1.3 zelf uit vorm is (gs/bs = goud/BTC-trend short met dat gewicht, ext = andere markten,
// wissel = dan geen nieuwe longtrend op goud en BTC). De resultaatlijn blijft die van 1.3 zonder deze onderdelen.
const AN=c.anders,slecht=t=>!!sh&&sh.get(Math.floor(t/DAY))===0,alsN=(s,n)=>({...s,orders(B,i,cc,a){return slecht(B[i].t+36e5)===n?s.orders.call(this,B,i,cc,a)||[]:[]}});let kaal=null;
if(AN){kaal=[combo(gold.slice()),combo(btc.slice())];if(AN.wissel){gold[0]=alsN(gold[0],false);btc[0]=alsN(btc[0],false)}
 if(AN.gs)gold.push(alsN(wrap(shortOnly(donH({N:48,X:24,sk:3,U:4,step:1,tf:0,tag:'S'})),AN.gs),true));if(AN.bs)btc.push(alsN(wrap(shortOnly(donH({N:96,X:24,sk:3,U:3,step:1,tf:0,tag:'BS'})),AN.bs/c.bw),true))}
// Ronde 108: orb={sessies,doel,trend,w,alleen} zet TVW-ORB naast 1.3 (gewicht w), of alleen TVW-ORB op de rekening.
if(c.orb){const o=wrap(require('../orb/naast.cjs').orb({M:XM,...c.orb}),c.orb.w);if(c.orb.alleen){gold.splice(0);btc.splice(0)}gold.push(o)}
// Ronde 118: vol={schuif:'stop'|'half'|'instap',T:6,B:5,azMax:1,azVrij:true,az0:true} = bij elke bijkoop de eerdere stops naar de stop van de nieuwe eenheid of naar hun eigen instap; T en B = meer eenheden; az* = Azië minder of geen ruimte. De resultaatlijn blijft die van 1.3.
if(c.vol){if(AN)throw Error('vol en anders gaan niet samen');kaal=[combo(gold.slice()),combo(btc.slice())];if(c.vol.T)gold[0]=wrap(donH({N:48,X:24,sk:3,U:c.vol.T,step:1,tf:0,both:false,tag:'T'}),c.tw);if(c.vol.B)btc[0]=wrap(donH({N:96,X:24,sk:3,U:c.vol.B,step:1,tf:0,both:false,tag:'B'}),1);if(c.vol.az0)gold.splice(1,1)}
const mk=[{name:'XAU',H:MK.XAU.H(),M:XM,cfg:MK.XAU,S:combo(gold),w:1},{name:'BTC5',H:MK.BTC5.H(),M:MK.BTC5.M(),cfg:MK.BTC5,S:combo(btc),w:c.bw}];
if(LM)for(const e of c.massa)if(e.n!=='BTC'){const g=e.n==='ETH'&&!c.oud?MK.ETH5:LM.markt(e.n);mk.push({name:e.n,H:g.H(),M:g.M(),cfg:g,S:LM.deel(e),w:e.w})}
if(c.failed)mk[0].groupExit=true;
if(c.reentry){
 if(c.failed!=="twee"||!["dag","top"].includes(c.reentry))throw Error("Herinstap vereist twee slotstanden");
 mk[0].reentry=c.reentry;
}
if(c.eth)mk.push({name:'ETH5',H:MK.ETH5.H(),M:MK.ETH5.M(),cfg:MK.ETH5,S:donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),w:c.eth});
// Ronde 75: externe markten erbij. ext=[{m:'US500',N:96,X:24,U:3,both:false,tf:0,w:.5}]; extOnly: zonder goud/BTC.
if(c.ext){const {MKX}=require('./mktX.cjs');if(c.extOnly)mk.splice(0);for(const e of c.ext){const g=MKX[e.m];if(!g)throw Error('onbekende markt '+e.m);mk.push({name:e.m,H:g.H(),M:g.M(),cfg:g,S:e.kind==='dip'?require('./p95.cjs').dip({...e,tag:'D'+e.m}):donH({N:e.N||96,X:e.X||24,sk:e.sk||3,U:e.U||3,step:1,tf:e.tf||0,both:!!e.both,tag:'E'+e.m}),w:e.w??.5})}}
if(AN?.ext){const {MKX}=require('./mktX.cjs');for(const e of AN.ext){const g=MKX[e.m];if(!g)throw Error('onbekende markt '+e.m);mk.push({name:e.m,H:g.H(),M:g.M(),cfg:g,S:alsN(donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:true,tag:'E'+e.m}),true),w:e.w})}}
if(c.coverage)for(const m of mk)m.ready=require("./p48.cjs").coverage(m,c.coverage);
if(c.goldOnly){
 mk.splice(1);
 if(c.goldOnly==="M5")mk[0].M=require("./mt5.cjs").load("M5");
 else if(c.goldOnly!=="M15")throw Error("goldOnly");
}
if((c.quarterTarget||c.quarterCap)&&c.goldOnly!=="M5")throw Error("Alleen M5 goud");
let events,startT=0,sh=null,shV=null;
const skip=c.cross?require("./p72.cjs").skip.bind(null,c.cross):undefined;
const A=api(mk),P=A.P,T=P.T;const at=t0=>{let lo=0,hi=T.length;while(lo<hi){const m=(lo+hi)>>1;if(T[m]<t0)lo=m+1;else hi=m}return lo};
// Ronde 110: mee='TB', 'T' of 'B' neemt bij de start van elke fase de open trendposities van de resultaatlijn over, dagR='winst' of 'beide' = plafond vanaf het begin van de dag.
const SN=c.mee?new Map():undefined,MEE=t=>c.mee?(SN.get(Math.floor(t/DAY))||[]).filter(p=>c.mee.includes(p.tag)):undefined;
if(c.mee&&!c.ef)throw Error('mee vereist ef');
// Ronde 116: filter=bestand {serverdag:[0 of 1, verhouding]} = de filterstand die het kantoor zelf uitrekent, in plaats van die van de test. Dagen met verhouding 0 (geen lijn) tellen niet mee.
if(c.ef){const o0={snap:SN,sw7:c.sw7,woe:c.woe,skip,netRisk:c.netRisk,quarterCap:c.quarterCap&&!c.shadow15,r:1,cost:c.cost,noLimit:true,rec:[]};if(c.cap)o0.eqCap=c.shCap??c.cap/c.r;if(c.shadow15&&c.goldOnly!=="M5")throw Error("shadow15 vereist M5");
 const PS=kaal?require('./engP.cjs').prep([{...mk[0],S:kaal[0]},{...mk[1],S:kaal[1]}]):c.shadow15?require('./engP.cjs').prep([{...mk[0],M:XM}]):c.sg?require('./engP.cjs').prep([{...mk[0],S:combo([wrap(donH({N:48,X:24,sk:3,U:c.tu||4,step:c.ts||1,tf:0,both:false,tag:'T'}),c.tw),wrap(gptA({M:XM,N:120,thr:2}),c.aw)])}]):P;phase(PS,0,endT,1e9,o0);sh=new Map();shV=new Map();const v=o0.rec.map(x=>x[1]);const days=o0.rec.map(x=>x[0]);
 for(let i=0;i<v.length;i++){let ok=1;if(i>=c.ef){let m=0;for(let j=i-c.ef;j<i;j++)m+=v[j];m/=c.ef;ok=v[i-1]>=m?1:0}if(c.dd&&i>0){let hi=0;for(let j=Math.max(0,i-(c.ddl||60));j<i;j++)hi=Math.max(hi,v[j]);if(v[i-1]<hi*(1-c.dd/100))ok=0}sh.set(days[i],ok);shV.set(days[i],v[i])}
 if(c.filter){let n=0,m=0;for(const [d,[x,q]] of Object.entries(JSON.parse(require('fs').readFileSync(c.filter,'utf8'))))if(q&&sh.has(+d)){m++;if(sh.get(+d)!==x)n++;sh.set(+d,x)}console.log('filter van het kantoor op',m,'dagen, anders op',n)}}
// Ronde 112 E: kies={N,per:'fase'|'dag',pak:[[tw,aw,bw],...]} = een keuze uit pakketten met andere gewichten; gekozen wordt het pakket waarvan de eigen resultaatlijn over N dagen het meest steeg. Het eerste pakket hoort dat van tw/aw/bw te zijn.
// los={N,lo} = elk onderdeel (goudtrend, Azië, BTC) telt voor lo mee zolang zijn eigen lijn over N dagen niet steeg. Elk pakket heeft zijn eigen 60-dagenfilter.
let KZ=null;if(c.kies||c.los){const V=require('./p112.cjs'),{prep}=require('./engP.cjs'),TG=['T','A','B'],wo={sw7:c.sw7,woe:c.woe,cost:c.cost,eqCap:c.shCap??c.cap/c.r};
 const deel=g=>prep([{...mk[0],S:combo(gold.map((s,i)=>({...s,orders(B,j,cc,a){return (s.orders.call(s,B,j,cc,a)||[]).map(o=>({...o,risk:(o.risk??1)*g[i]}))}})))},{...mk[1],w:c.bw*g[2]}]);
 if(gold.length!==2||btc.length!==1||!c.ef)throw Error('kies en los werken alleen op het pakket van 1.3 met filter');const nu=[c.tw,c.aw,c.bw],mem=new Map();
 if(c.kies){const L=c.kies.pak.map(p=>{const f=p.map((w,i)=>w/nu[i]),l=V.lijn(phase,deel(f),endT,wo);return {f,l,sh:l.filter(c.ef)}}),beste=k=>{if(!mem.has(k)){let b=L[0];for(const x of L)if(V.groei(x.l,k,c.kies.N)>V.groei(b.l,k,c.kies.N))b=x;mem.set(k,b)}return mem.get(k)};
  KZ=ts=>(t,tag)=>{const d=Math.floor(t/DAY),b=beste(c.kies.per==='dag'?d:Math.floor(ts/DAY));return b.f[TG.indexOf(tag)]*(b.sh.get(d)===0?(c.eg??.3):1)}}
 else{const L=TG.map((_,i)=>V.lijn(phase,deel(TG.map((_,j)=>i===j?1:0)),endT,wo));KZ=()=>(t,tag)=>{const d=Math.floor(t/DAY),k=d*4+TG.indexOf(tag);if(!mem.has(k))mem.set(k,V.groei(L[TG.indexOf(tag)],d,c.los.N)>1?1:c.los.lo);return mem.get(k)*(sh.get(d)===0?(c.eg??.3):1)}}}
// Ronde 81: startmoment. Alleen starten als de schaduwlijn (bekend op de startdag) 'in vorm' is.
// startIf 'sh': schaduw boven 60-daags gemiddelde; 'up': schaduw hoger dan k dagen terug (c.sk).
const startOk=t0=>{if(!sh)throw Error('startIf vereist ef');const d=Math.floor(t0/DAY);if(c.startIf==='sh')return sh.get(d)!==0;if(c.startIf==='up'){const v=shV.get(d-1),w=shV.get(d-1-(c.sk||20));return v!=null&&w!=null&&v>w}throw Error('startIf')};
// Ronde 85: risico afstemmen op verwachte beweeglijkheid. volT={id:'GVZ'|'VIX',W:250,p:1,lo:.5,hi:1.5,ref:'med'|'ma20'}
// factor = (normaal / gisteren)^p, begrensd. Normaal = mediaan over W dagen of 20-daags gemiddelde. Alleen data van vóór de handelsdag.
let volF=()=>1;if(c.volT){const v=c.volT,S=require('./p96.cjs').series(v.id),T=S.map(x=>x[0]),X=S.map(x=>x[1]),memo=new Map();
 volF=t=>{const d=Math.floor(t/DAY);if(memo.has(d))return memo.get(d);let lo=0,hi=T.length;while(lo<hi){const m=(lo+hi)>>1;if(T[m]<d*DAY)lo=m+1;else hi=m}const i=lo-1;let f=1;
  if(i>=20){const W=v.ref==='ma20'?20:(v.W||250),w=X.slice(Math.max(0,i-W),i).slice().sort((a,b)=>a-b);const n=v.ref==='ma20'?w.reduce((a,b)=>a+b,0)/w.length:w[w.length>>1];f=Math.min(v.hi??1.5,Math.max(v.lo??.5,Math.pow(n/X[i],v.p??1)))}
  memo.set(d,f);return f}}
const shF=t=>{if(!sh)return 1;const d=Math.floor(t/DAY);return sh.get(d)===0?(c.eg??.3):(c.eu??1)};
// Ronde 102: nieuws=[930,1020] = groot dollarnieuws op elke werkdag op die minuten (servertijd). Zoals het kantoor: 30 min ervoor tot 15 min erna geen instap, in de 4 uur ervoor half risico.
const nwF=t=>{const wd=new Date(t).getUTCDay();if(!c.nieuws||wd===0||wd===6)return 1;const m=t%DAY/6e4;let f=1;for(const e of c.nieuws){if(m>=e-30&&m<=e+15)return 0;if(m>=e-240&&m<e)f=.5}return f};
// Ronde 122: efOnder=100 laat het filter alleen tellen zolang het gesloten saldo onder die grens staat (100 = startsaldo).
// Ronde 91: b1/b2 = eigen remstappen [98-99,5 | 96-98 | 94-96 | onder 94] voor fase 1 en fase 2.
const remF=(b,target)=>{const R=(target===5?c.b2:c.b1)||[.7,.4,.25,c.rn??.1];return b<94?R[3]:b<96?R[2]:b<98?R[1]:b<99.5?R[0]:1};
// inhaalregel: voortgang over het totale doel (15%) tegen verstreken tijd van de D dagen; achter → risico × (1 + a × achterstand), max mx. Rem gaat voor.
// Ronde 103 A: leer={uit,L} schrijft een stuurtabel uit de dagresultaten van deze jaren; stuur=bestand gebruikt hem in plaats van rem en filterfactor.
if(c.leer){const Q=require('./p103.cjs'),X=Q.dagen({P,phase,sh,k0:at(Date.UTC(JR[0],0,2)),tEnd:Math.min(endT,Date.UTC(JR.at(-1)+1,0,1)),opts:{r:1,cost:c.cost,eqCap:c.cap,sw7:c.sw7,woe:c.woe}});if(c.leer.dagen)require('fs').writeFileSync(c.leer.dagen,JSON.stringify(X));for(const L of [].concat(c.leer.L)){const t=Q.leer(X,{L,D:c.D,later:c.leer.later});require('fs').writeFileSync(c.leer.uit+'-L'+L+(c.leer.later?'a'+c.leer.later:'')+'.json',JSON.stringify(t));console.log('dagen',X.length,'uit vorm',X.filter(x=>!x.s).length,'gem. per dag',(X.reduce((q,x)=>q+x.ret,0)/X.length*1e4).toFixed(1)+'bp','L',L,'waarde uit/in vorm',t.waarde.map(v=>v.toFixed(3)).join('/'))}process.exit()}
// {jaar} in de bestandsnaam = een eigen tabel per startjaar (geleerd zonder dat jaar).
const stJ={},ST=c.stuur?.includes('{jaar}')?x=>{const y=new Date(startT).getUTCFullYear();return (stJ[y]??=require('./p103.cjs').stuur(c.stuur.replace('{jaar}',y)))(x)}:c.stuur?require('./p103.cjs').stuur(c.stuur):c.regel?require('./p103.cjs').regel(c.regel):null;
// Ronde 128: regelTot=90 = het risicoplan (regel of stuur) geldt alleen de eerste 90 dagen na de start, daarna de gewone rem en het filter. wachtVorm=[60,30] = de gewone rekening, maar buiten vorm geen instap zolang er in fase 1 / fase 2 nog meer dan zoveel dagen van de 90 over zijn. remEq = de rem kijkt naar het vermogen (met open winst en verlies) in plaats van het gesloten saldo.
const EL=t=>(t-startT)/DAY,OVER=(t,left)=>c.regelTot?c.regelTot-EL(t):left;
// Ronde 106: prak={...} bootst het echte kantoor na (hele loten, leerfilter, nieuws, stilstand, kijkmomenten). Zie praktijk.cjs.
// Ronde 107: idee={max,hef} meet of begrenst het risico per idee, dl en dagbal = andere daggrens, wacht = extra dagen tussen fase 1 en 2,
// idee.strak = ook na afronden op loten nooit boven die grens (alleen met prak.lot). Ronde 116: kijk=true = orders zoals het kantoor ze plaatst, op het kijkmoment zelf en nooit als order die een uur blijft staan (zie engP.cjs).
// poging={K,plan} of {K,b} = hoogstens K rekeningen na elkaar binnen dezelfde D dagen, met een plan (o2/p107.cjs) of vast risico b. PK = pogingen die nog over zijn.
// Ronde 119: poging.een=[0,1] = welke poging een FTMO 1-Step is (een fase, regels van o.one).
let PK=0,ONE=!!c.one;const PG=c.poging,P107=PG||c.idee?require('./p107.cjs'):null,plJ={},PL=PG?.plan?x=>{const f=PG.plan.replace('{jaar}',new Date(startT).getUTCFullYear());return (plJ[f]??=P107.stuur(f))({...x,k:PK})}:PG?.b?()=>PG.b:null;
const PR=c.prak?require('./praktijk.cjs').maak({...c.prak,oud:c.oud},mk):null;
// Ronde 120: stroom={bestand,k:[..]} = dagwinst van een los onderdeel erbij: bestand {serverdag:[deel van het saldo per reeks]}, k = grootte per reeks. Geboekt om middernacht, keer de rem van de rekening (niet het filter). Verlies binnen de dag telt niet mee.
const SR=c.stroom&&JSON.parse(require('fs').readFileSync(c.stroom.bestand,'utf8'));if(SR&&c.poging)throw Error('stroom kan nog niet samen met poging');
let MT=[];const mko=ts=>{const kz=KZ&&KZ(ts),o={sw7:c.sw7,woe:c.woe,skip,events,netRisk:c.netRisk,lock:c.lock,quarterTarget:c.quarterTarget,quarterCap:c.quarterCap,r:c.r,r2:c.r2,cost:c.cost,strictDays:c.strictDays===true,one:ONE,wk:c.wk,wkDicht:c.wkDicht};if(SR)o.bij=(dy,bal,target)=>{const x=SR[dy];return x?x.reduce((q,v,i)=>q+v*(c.stroom.k[i]||0),0)*(c.rem?remF(bal,target):1):0};if(c.cap)o.eqCap=c.cap;if(c.dagR)o.dagR=c.dagR;if(c.plafIn)o.riskCap=c.plafIn;if(c.bd)o.bd=c.bd;if(c.over)o.over=c.over;if(c.dl)o.dl=c.dl;if(c.dagbal)o.dagbal=true;if(c.wknd)o.wknd=true;if(c.idee){o.book=[];o.mt=P107.meter(c.idee);MT.push(o.mt);if(c.idee.strak)o.strak=true}if(PG?.plan)o.op=x=>PL({...x,s:sh.get(Math.floor(x.t/DAY))===0?0:1})==='op';if(c.kijk)o.kijk=true;if(c.vol){if(c.vol.schuif)o.schuif=(pos,mi,od)=>{const w=[];for(const p of pos)if(p.m===mi&&p.tag===od.tag){const n=c.vol.schuif==='stop'?od.sl:c.vol.schuif==='half'?(p.sl+od.sl)/2:p.e;if((n-p.sl)*p.d>0){w.push([p,p.sl]);p.sl=n}}return ()=>{for(const [p,x] of w)p.sl=x}};if(c.vol.azMax)o.azMax=c.vol.azMax;if(c.vol.azVrij)o.azVrij=true}if(c.fixedBudget)o.fixedBudget=true;o.sz=({bal,target,left,t,eqNow,tag})=>{const nw=nwF(t);if(!nw)return 0;if(kz)return nw*(c.rem?remF(bal,target):1)*kz(t,tag);if(PL){const f=PL({eq:eqNow(),target,left,s:sh.get(Math.floor(t/DAY))===0?0:1});return f==='op'?0:nw*f}if(ST&&OVER(t,left)>0)return nw*ST({eq:eqNow(),target,left:OVER(t,left),el:EL(t),s:sh.get(Math.floor(t/DAY))===0?0:1});if(c.wachtVorm&&sh.get(Math.floor(t/DAY))===0&&OVER(t,left)>c.wachtVorm[target===5?1:0])return 0;const rm=nw*volF(t)*(c.rem?remF(ONE&&c.trail!==0?100+bal-Math.max(100,o._hb??100):c.remEq?eqNow():bal,target):1)*(c.efOnder&&bal>=c.efOnder?1:shF(t))*(c.fixedBudget?Math.min(1,100/bal):1);if(!c.a||rm<1)return rm;const prog=((target===5?10:0)+bal-100)/15,tf=1-left/c.D;return Math.min(c.mx,1+c.a*Math.max(0,tf-prog))};return PR?PR.zet(o):o};
if(c.ledger){
 require('./p81.cjs').ledger(P,at,mko,endT,c);
 process.exitCode=0;
 return;
}
// Ronde 102: wkStat=true telt per jaar hoe vaak de weekgrens ingreep en hoe diep fase 1 zakte.
let WS=null;let peaks;const een=(t0,tEnd)=>{const opts=mko(t0);opts.mee=MEE(t0);if(c.peaks||WS)opts.audit={};const a=phase(P,at(t0),tEnd,c.t1??10,opts);if(WS){WS.wk+=opts._wn||0;WS.laag.push(a.res<0?90:opts.audit.laag??100);if(a.res!==1)WS.eind.push(a.res<0?90:opts.audit.eq??100)}if(c.peaks&&a.res===0){const v=opts.audit.peak;peaks[v<105?0:v<108?1:v<110?2:3]++}if(a.res!==1)return {ok:false,t:a.t,why:a.res===-2?'f1-op':a.res<0?'f1-'+a.why:'f1-tijd'};if(ONE)return {ok:true,d:(a.t-t0)/DAY};const t2=(Math.floor(a.t/DAY)+1+(c.wacht||0))*DAY;if(t2>=tEnd)return {ok:false,why:'f1-tijd'};const o2=mko(t2);o2.mee=MEE(t2);if(WS)o2.audit={};const b=phase(P,at(t2),tEnd,c.t2??5,o2);if(WS&&b.res!==1)WS.eind.push(b.res<0?90:o2.audit.eq??100);if(b.res!==1)return {ok:false,t:b.t,why:b.res===-2?'f2-op':b.res<0?'f2-'+b.why:'f2-tijd'};return {ok:true,d:(b.t-t0)/DAY}};
const run=t0=>{startT=t0;MT=[];const tEnd=c.y26&&t0>=Date.UTC(2026,0,1)?endT:t0+c.D*DAY;if(!PG)return een(t0,tEnd);let t=t0,n=0,r;for(PK=PG.K-1;PK>=0&&t<tEnd;PK--){if(PG.een)ONE=!!PG.een[PG.K-1-PK];n++;r=een(t,tEnd);if(r.ok)return {...r,n,d:r.d+(t-t0)/DAY};if(/tijd/.test(r.why))break;t=(Math.floor(r.t/DAY)+(/op$/.test(r.why)?0:1))*DAY}return {...r,n}};
// Ronde 97: maand=true → bruto winst per maand in % van het startsaldo als funded account over D dagen (geen doel, elke 14 dagen uitbetalen boven 100+pbuf), 61 starts per jaar.
if(c.maand){for(const y of JR){const a=Date.UTC(y,0,1),b=y===2026?Date.UTC(2026,2,1):Math.min(Date.UTC(y,11,31),endT-c.D*DAY),V=[],W={};let weg=0;for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY,e=Math.min(t0+c.D*DAY,endT),o=mko();o.audit={};o.payout=true;o.pbuf=c.pbuf??3;const x=phase(P,at(t0),e,1e9,o);if(x.res<0){weg++;const k=x.why+' '+new Date(x.t).toISOString().slice(0,16);W[k]=(W[k]||0)+1}V.push(((o._paid||0)+(x.res<0?0:o.audit.eq-100))/((e-t0)/DAY/30.44))}
 V.sort((p,q)=>p-q);const g=V.reduce((p,q)=>p+q,0)/61;console.log(y,'gemiddeld',g.toFixed(2),'midden',V[30].toFixed(2),'slechtste 10%',V[6].toFixed(2),'in de min',Math.round(V.filter(v=>v<0).length/.61)+'%','kwijt',(weg/.61).toFixed(0)+'%',weg?JSON.stringify(W):'')}process.exit()}
// Demo-meter (kantoor V27.45): lijn=[3,6,...] → JSON met per start de stand en het aantal instappen op die dagen. doel=10 (fase 1) of 5 (fase 2).
if(c.lijn){const uit=[];for(const y of JR){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),endT-c.D*DAY);for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY,r={y,v:[],n:[]};let vast=null;for(const N of c.lijn){if(vast===null){events=[];const o=mko();o.audit={};const x=phase(P,at(t0),t0+N*DAY,c.doel??10,o);r.v.push(x.res===1?100+(c.doel??10):x.res<0?90:o.audit.eq);r.n.push(x.res===0?events.filter(e=>e[2]==='in').length:null);if(x.res!==0)vast=r.v.at(-1)}else{r.v.push(vast);r.n.push(null)}}uit.push(r)}}
 process.stdout.write(JSON.stringify(uit));process.exit()}
// Ronde 112 E: duur=bestand schrijft per kalenderdag als startdag [afloop, tijd, tijd met de verplichte vier handelsdagen] van fase 1 en van fase 2, los van elkaar, plus de stand van de resultaatlijn.
// Ronde 115: pad=true schrijft er per fase het pad bij: [dag na de start, stand aan het begin van die dag], en waarom een rekening kwijt is (invoer voor mini/optijd.py).
// Daarmee rekent mini/paar.cjs elk paar tactieken (een voor fase 1, een voor fase 2) uit. woe=1.64: goud dicht vóór de driedubbele woensdagnacht.
if(c.duur){const uit={},a=Date.UTC(JR[0],0,1),b=Math.min(Date.UTC(JR.at(-1)+1,0,1)+c.D*DAY,endT);for(let t0=a;t0<b;t0+=DAY){startT=t0;uit[t0/DAY]=[10,5].map(d=>{const o=mko(t0);if(c.pad)o.rec=[];const x=phase(P,at(t0),Math.min(t0+c.D*DAY,b),d,o),r=x.res===1?[1,x.kaal??x.t,x.t]:[x.res,x.t??0];if(c.pad)r.push(o.rec.map(q=>[q[0]-t0/DAY,+q[3].toFixed(3)]),x.why??'');return r}).concat(shV?.get(t0/DAY)??null)}
 require('fs').writeFileSync(c.duur,JSON.stringify({jaren:JR,D:c.D,endT,dagen:uit,lijn:shV?[...shV]:[]}));process.exit()}
// Ronde 96: na=N → stand van fase 1 na N dagen (100 = start), over dezelfde 61 starts per jaar.
if(c.na){for(const y of JR){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),endT-c.D*DAY),V=[];let tr=0;for(let q=0;q<61;q++){const t0=a+Math.round((b-a)/DAY*q/60)*DAY;events=[];const o=mko();o.audit={};const x=phase(P,at(t0),t0+c.na*DAY,10,o);V.push(x.res===1?110:x.res<0?90:o.audit.eq);tr+=events.filter(e=>e[2]==='in').length}
 events=undefined;V.sort((p,q)=>p-q);const k=f=>V[Math.round(60*f)].toFixed(1);console.log(y,'na',c.na,'dagen | 10% slechtste',k(.1),'| midden',k(.5),'| 10% beste',k(.9),'| onder start',Math.round(V.filter(v=>v<100).length/.61)+'%','| instappen per start',(tr/61).toFixed(0))}process.exit()}
// Ronde 99: hz=[365,730,1095] telt per termijn hoeveel starts binnen zoveel dagen slagen (D = langste termijn).
const HZ=c.hz?JR.map(()=>c.hz.map(()=>0)):null;
const Q=c.starts||61;// starts=N: dichter startrooster per jaar
const PN=JR.map(()=>[0,0,0,0,0,0]),ID=JR.map(()=>[]);// ronde 107: aantal gekochte rekeningen per start, en per start het slechtste idee en de hoogste marge
const VEC=c.vec?{}:null;// Ronde 106: vec=bestand schrijft per jaar een teken per start: 1 = geslaagd, 0 = tijd op, x = rekening kwijt
const out=[];let all=0,okA=0,ver=0,mn=Infinity;for(const y of JR){const a=Date.UTC(y,0,1),b=y===2026&&c.y26?Date.UTC(2026,2,1):Math.min(Date.UTC(y,11,31),endT-c.D*DAY);if(b<a)continue;let ok=0,n=0;const why={};if(c.wkStat)WS={wk:0,laag:[],eind:[]};peaks=c.peaks?[0,0,0,0]:undefined;
 for(let q=0;q<Q;q++){const t0=a+Math.round((b-a)/DAY*q/(Q-1))*DAY;if(c.startIf&&!startOk(t0))continue;n++;if(c.trace)events=[];const r=run(t0);if(PG)PN[JR.indexOf(y)][r.n]++;if(c.idee)ID[JR.indexOf(y)].push([MT.reduce((m,q)=>Math.min(m,q.slechtste()),0),MT.reduce((m,q)=>Math.max(m,q.T.marge),0)]);if(VEC)VEC[y]=(VEC[y]||'')+(r.ok?1:/max|dag/.test(r.why)?'x':0);if(HZ&&r.ok)c.hz.forEach((h,i)=>{if(r.d<=h)HZ[JR.indexOf(y)][i]++});
 if(c.trace){console.log(JSON.stringify({t0,ok:r.ok,why:r.why,events}));events=undefined}
 if(!r.ok)why[r.why]=(why[r.why]||0)+1;all++;if(r.ok)ok++;else if(/max|dag/.test(r.why))ver++}okA+=ok;mn=Math.min(mn,ok);out.push(y+' '+ok+(c.startIf?'/'+n+' ('+Math.round(ok/n*100)+'%)':''));if(c.why)console.log(y,JSON.stringify(why));if(WS){WS.laag.sort((p,q)=>p-q);console.log('WS',JSON.stringify({y,ok,weg:Object.entries(why).filter(([k])=>/max|dag/.test(k)).reduce((q,x)=>q+x[1],0),grens:+(WS.wk/Q).toFixed(2),diep10:+WS.laag[Math.round((Q-1)*.1)].toFixed(1),diep50:+WS.laag[(Q-1)>>1].toFixed(1),bijnaKwijt:WS.eind.filter(v=>v<92).length,eindMidden:+(WS.eind.sort((p,q)=>p-q)[WS.eind.length>>1]??0).toFixed(1)}))}
 if(c.audit){
  const audit={},until=Math.min(Date.UTC(y+1,0,1),endT);
  const x=phase(P,at(a),until,1e9,{...mko(),audit});
  if(ok+Object.values(why).reduce((s,n)=>s+n,0)!==61)throw Error('aantal starts');
  console.log(y,JSON.stringify({ok,why,peaks,jaar:x.res===0?+(audit.eq-100).toFixed(2):x.why,totExclusief:new Date(until).toISOString().slice(0,10)}));
 }
}
if(VEC)require('fs').writeFileSync(c.vec,JSON.stringify(VEC));
if(PG)console.log('rekeningen per start:',JR.map((y,i)=>y+' '+(PN[i].reduce((q,n,j)=>q+n*j,0)/Q).toFixed(2)).join(' | '),'| samen',(PN.reduce((q,r)=>q+r.reduce((a,n,j)=>a+n*j,0),0)/all).toFixed(2));
if(c.idee)for(let i=0;i<JR.length;i++){const k=(v,f)=>v.slice().sort((a,b)=>a-b)[Math.round((v.length-1)*f)],d=ID[i].map(x=>x[0]),m=ID[i].map(x=>x[1]),deel=g=>Math.round(d.filter(x=>x<-g).length/d.length*100)+'%';console.log('idee',JR[i],'slechtste idee per start: midden',k(d,.5).toFixed(2),'diepste',k(d,0).toFixed(2),'| starts met een idee onder -1/-1,5/-2/-3%:',[1,1.5,2,3].map(deel).join(' / '),c.idee.hef?'| marge midden '+Math.round(k(m,.5)*100)+'% hoogste '+Math.round(k(m,1)*100)+'% boven 100%: '+Math.round(m.filter(x=>x>1).length/m.length*100)+'%':'')}
if(PR&&c.prak.stat)console.log('praktijk',JSON.stringify(PR.T));
if(HZ)console.log('binnen '+c.hz.join('/')+' dagen:',JR.map((y,i)=>y+' '+HZ[i].join('/')).join(' | '),'| samen',c.hz.map((h,i)=>(HZ.reduce((q,x)=>q+x[i],0)/all*100).toFixed(0)+'%').join('/'),'| verloren',(ver/all*100).toFixed(1)+'%');
const k=Object.entries(c).filter(([x,v])=>v!==({ef:undefined,r:.7,a:0,mx:1.3,rem:1,cap:4.5,D:90,cost:'high',gs:0,gsN:48,gsTf:50,bs:0,eth:0,aw:.8,tw:.7,bw:.5})[x]).map(([x,v])=>x+'='+v).join(' ')||'basis';
console.log(k.padEnd(34),'|',out.join(' | '),`| ${(okA/all*100).toFixed(0)}% · min ${mn} · verlies ${(ver/all*100).toFixed(1)}%`);
