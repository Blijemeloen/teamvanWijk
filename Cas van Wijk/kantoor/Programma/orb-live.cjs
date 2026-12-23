'use strict'
// Live stand van TVW-ORB: uit gesloten M15-candles van MT5 en, als hij draait, de EA TVW-ORB.mq5. Alleen rekenen: leest geen bestanden en plaatst geen orders.
const O=require('./orb-motor.cjs')
const {MIN,HR,DAG,M15,STATUS}=O
const CODE={azie:'AZI',londen:'LON',newyork:'NYK',beurs:'BRS'},SOORT=['dollar','rr','atr','range'],STANDEN=new Set(Object.values(STATUS))
const weekend=d=>new Date(d).getUTCDay()%6===0
// Eerstvolgende sessiedag, zelfde regel als de EA: na middernacht plaatselijke tijd, in het weekend vast naar maandag.
function sessiedag(id,t){let d=O.lokaleDag(id,t);while(weekend(d))d+=DAG;return d}
function volgendeOpening(id,t){let d=sessiedag(id,t);while(weekend(d)||O.tijden(id,d).open<=t)d+=DAG;return O.tijden(id,d).open}
// Een candle telt pas als er een nieuwere is, of als MT5 het bestand pas na zijn einde schreef. Zo kan een lopende candle nooit een uitbraak geven.
const gesloten=(K,geschreven)=>K.filter((k,i)=>i<K.length-1||geschreven>=k.t+M15+5000)
// Stand van de EA: tekst van stand-<rekening>.json. Alles wat niet klopt telt als ontbrekend.
function leesEa(tekst,nu=Date.now()){
 let d;try{d=JSON.parse(tekst)}catch{return null}
 const g=x=>typeof x==='number'&&Number.isFinite(x)?x:0,s=(x,n=200)=>typeof x==='string'?x.slice(0,n):'',c=d?.contract||{}
 if(!(g(d?.tijd)>0)||!/^\d{1,20}$/.test(d.rekening)||!Array.isArray(d.sessies))return null
 const contract={tickSize:g(c.tickSize),tickValue:g(c.tickValue),punt:g(c.punt),grootte:g(c.grootte),minLot:g(c.minLot),maxLot:g(c.maxLot),lotStap:g(c.lotStap),commissiePerLot:g(c.commissiePerLot)}
 return {tijd:g(d.tijd)*1000,vers:nu-g(d.tijd)*1000<10000&&g(d.tijd)*1000-nu<5000,versie:s(d.versie,10),rekening:d.rekening,demo:d.demo===true,handelt:d.handelt===true,waarom:s(d.waarom),symbool:s(d.symbool,40),valuta:s(d.valuta,12),vermogen:g(d.vermogen),vandaag:g(d.vandaag),terugval:g(d.terugval),
  bid:g(d.bid),ask:g(d.ask),koersTijd:g(d.koersTijd)*1000,contract,doel:SOORT.includes(d.doelSoort)&&g(d.doelWaarde)>0?{soort:d.doelSoort,waarde:g(d.doelWaarde)}:null,risicoPct:g(d.risicoPct),tweede:d.tweede===true,kennis:d.kennis===true,
  sessies:d.sessies.slice(0,4).filter(x=>x&&Object.values(CODE).includes(x.code)&&STANDEN.has(x.status)).map(x=>({code:x.code,start:g(x.start),dag:g(x.dag)*1000,open:g(x.open)*1000,sluit:g(x.sluit)*1000,status:x.status,hoog:g(x.hoog),laag:g(x.laag),richting:Math.sign(g(x.richting)),signaal:g(x.signaal)*1000,
   instap:g(x.instap),stop:g(x.stop),doel:g(x.doel),lots:g(x.lots),risico:g(x.risico),positie:g(x.positie),reden:s(x.reden)}))}
}
// Eén sessie uit de candles, zelfde regels als de EA: status, range en eerste uitbraak.
function sessie(id,dicht,nu,ea=null){
 const s=O.nieuweSessie(id,sessiedag(id,nu));if(ea&&ea.dag===s.dag&&ea.sluit>ea.open&&ea.open>0){s.open=ea.open;s.range=ea.open+2*M15;s.eind=ea.sluit}
 let e=null
 for(const k of dicht){if(k.t<s.open)continue;if(k.t>=s.eind||e||s.status===STATUS.af)break;e=O.voerKaars(s,k)}
 if(nu>=s.eind)s.status=STATUS.af
 else if(e)s.status=STATUS.bevestigd
 else if(nu<s.open)s.status=STATUS.wacht
 else if(s.hoog==null&&s.status!==STATUS.af){s.status=STATUS.bouw;if(nu>s.range+5*MIN){s.status=STATUS.af;s.reden='Geen koersen in de eerste twee M15-candles.'}}
 return {...s,uitbraak:e}
}
// Contractgegevens: van de ORB-EA, anders contractgrootte en decimalen die TeamVanWijk uit MT5 doorgeeft.
function contract(ea,q,valuta,quotes={}){
 if(ea?.vers&&ea.contract.tickSize>0&&ea.contract.tickValue>0)return {...ea.contract,bron:'MT5 via de ORB-EA'}
 if(!q||!(q.contract>0)||!(q.digits>=0))return null
 const naar=valuta==='USD'?1:quotes[valuta+'USD']?.bid>0?1/quotes[valuta+'USD'].bid:quotes['USD'+valuta]?.bid>0?quotes['USD'+valuta].bid:null
 if(naar==null)return null
 const tickSize=10**-q.digits;return {tickSize,tickValue:q.contract*tickSize*naar,punt:tickSize,grootte:q.contract,minLot:.01,maxLot:1,lotStap:.01,commissiePerLot:q.contract*q.bid*.00003*naar,bron:'MT5 via TeamVanWijk, commissie geschat op 0,003%'}
}
const euro=(valuta,quotes)=>valuta==='EUR'?1:valuta==='USD'?quotes.EURUSD?.bid>0?1/quotes.EURUSD.bid:null:null
// Alles voor de pagina. k: M15-candles (bied) met volume, q: koers van XAUUSD, ea: uitkomst van leesEa of null.
function live({nu,K,geschreven=nu,q,quotes={},ea,rekening,instelling}){
 const E=ea?.vers?ea:null,koers=q&&(!E||q.time>=E.koersTijd)?{bid:q.bid,ask:q.ask,tijd:q.time,digits:q.digits}:E&&E.bid>0?{bid:E.bid,ask:E.ask,tijd:E.koersTijd,digits:2}:null
 const doel=E?.doel||instelling.doel,risicoPct=E?.risicoPct||instelling.risicoPct,geld=E?{vermogen:E.vermogen,valuta:E.valuta}:rekening,c=contract(E,q,geld?.valuta,quotes),wissel=geld?euro(geld.valuta,quotes):null
 const dicht=gesloten(K,geschreven),F=dicht.length>14?O.kenmerken(dicht):[],verschil=[]
 const plan=(s,d,instap,atr)=>{const stop=d>0?s.laag:s.hoog,risico=d*(instap-stop);if(!(risico>0))return null
  const a=O.doelAfstand(doel,{risico,atr,range:s.hoog-s.laag}),l=c&&geld?O.lots({...c,vermogen:geld.vermogen,risicoPct,afstand:risico}):{lots:0,reden:'Contractgegevens of saldo ontbreken.'}
  return {richting:d,instap,stop,doel:a?instap+d*a:null,lots:l.lots,risico:l.lots?l.risico:0,reden:l.reden}}
 const uit=Object.keys(O.SESSIES).map(id=>{
  const e=E?.sessies.find(x=>x.code===CODE[id]),s=sessie(id,dicht,nu,e),u=s.uitbraak,mee=e&&e.dag===s.dag,sp=koers?koers.ask-koers.bid:0,atr=(u?F[dicht.indexOf(u.kaars)]:F.at(-1))?.atr
  const r={id,naam:O.SESSIES[id].naam,zone:O.SESSIES[id].zone,dag:s.dag,open:s.open,range:s.range,eind:s.eind,volgende:volgendeOpening(id,nu),actief:nu>=s.open&&nu<s.eind,status:s.status,reden:s.reden,hoog:s.hoog,laag:s.laag,kaarsen:s.kaarsen.map(k=>[k.t,k.o,k.h,k.l,k.c]),
   richting:u?.richting||0,signaal:u?.t||0,atr:atr||null,bron:'kantoor',trade:null,plan:null}
  if(s.hoog!=null){
   if(u){const n=dicht[dicht.indexOf(u.kaars)+1]||K[K.indexOf(u.kaars)+1];r.trade=plan(s,u.richting,(n?n.o:u.kaars.c)+(u.richting>0?sp:0),atr);if(r.trade)r.trade.echt=false}
   else if(r.actief)r.plan={buy:plan(s,1,s.hoog+sp,atr),sell:plan(s,-1,s.laag,atr)}
  }
  if(mee){
   const zelf={status:s.status,hoog:s.hoog,laag:s.laag,richting:r.richting,signaal:r.signaal}
   Object.assign(r,{bron:'ea',status:e.status,reden:e.reden||s.reden,...(e.hoog>e.laag?{hoog:e.hoog,laag:e.laag}:{}),richting:e.richting,signaal:e.signaal})
   r.trade=null // de EA is leidend; na een herstart vult orb.cjs de instap aan uit zijn logboek
   if(e.instap>0)r.trade={richting:e.richting,instap:e.instap,stop:e.stop,doel:e.doel,lots:e.lots,risico:e.risico,reden:'',echt:e.positie>0||[STATUS.open,STATUS.dicht].includes(e.status)}
   if(K.length&&zelf.hoog!=null&&e.hoog>e.laag&&Math.max(Math.abs(e.hoog-zelf.hoog),Math.abs(e.laag-zelf.laag))>.05)verschil.push(r.naam+': de EA heeft een andere range dan het kantoor ('+e.laag+' tot '+e.hoog+' tegenover '+zelf.laag+' tot '+zelf.hoog+').')
   else if(K.length&&zelf.hoog!=null&&e.signaal!==zelf.signaal&&nu-Math.max(e.signaal,zelf.signaal)>90000&&!E.tweede)verschil.push(r.naam+': de EA en het kantoor zien een andere uitbraak.')
  }else if(u)r.reden=(u.richting>0?'De candle sloot boven de range: BUY bevestigd.':'De candle sloot onder de range: SELL bevestigd.')+(E?'':' De ORB-EA draait niet, dus er is geen trade geplaatst.')
  if(koers&&r.hoog!=null)r.afstand={boven:r.hoog-koers.bid,onder:koers.bid-r.laag}
  r.balken=K.filter(k=>k.t>=s.open-8*M15&&k.t<Math.min(s.eind,nu)).map(k=>[k.t,k.o,k.h,k.l,k.c])
  for(const p of [r.trade,r.plan?.buy,r.plan?.sell])if(p)p.euro=wissel&&p.risico>0?p.risico*wissel:null
  return r
 })
 return {nu,koers,slot:Math.ceil(nu/M15)*M15,doel,doelNaam:O.doelNaam(doel),risicoPct,geld,wissel,contract:c,sessies:uit,verschil,ea}
}
module.exports={CODE,sessiedag,volgendeOpening,gesloten,leesEa,sessie,contract,euro,live}
