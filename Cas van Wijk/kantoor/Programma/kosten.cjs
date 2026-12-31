'use strict';
// V27.58: wat handelen bij jouw broker echt kost, naast wat de test ervoor rekent. Leest elke 15 seconden mee en kan niets handelen.
// Drie metingen per markt: de spread (een keer per minuut), hoeveel slechter een stop sluit dan ingesteld, en hoeveel later dan het instappunt een trend-trade begint.
// Alles in honderdste procenten van de koers, zodat het klopt bij elke goudprijs. Een nieuwe rekening krijgt een eigen bestand.
const MARKT={XAUUSD:'Goud',BTCUSD:'Bitcoin'}, KANT={LONG:1,SHORT:-1};
// De test (onderzoek/losse-robot/mt5.hpp): spread en commissie samen, en wat een stop slechter sluit. Dat is een vaste aanname, geen meting.
const TEST={XAUUSD:{kosten:1.59,stop:.6},BTCUSD:{kosten:7,stop:.6}};
const leeg=()=>({spread:{n:0,som:0,uren:Array.from({length:24},()=>[0,0])},stop:{n:0,som:0},instap:{n:0,som:0}});
const goed=x=>x&&Number.isInteger(x.n)&&x.n>=0&&Number.isFinite(x.som);
const tel=(m,x)=>{m.n++;m.som+=x;};
// Het instappunt staat in de reden die het kantoor bij de order bewaarde. Alleen de trend heeft er een.
const instappunt=r=>{const x=/^Koers raakt (?:.*\((\d+(?:\.\d+)?)\)\.|eenheid \d+ van \d+ bij (\d+(?:\.\d+)?))/.exec(r||'');return x?+(x[1]||x[2]):0;};

module.exports=function({status,portfolio,sleutel,optionalRead,writeAtomic,map='kantoor-hulp'}){
  let k='',d=null,stops=new Map(),gezien=new Set(),spreadOp=0,bezig=false;
  const bestand=()=>'kosten-'+k+'.json';
  async function laad(nieuw){
    k=nieuw;stops=new Map();gezien=new Set();d={vanaf:Date.now(),markt:{},gezien:[]};
    let q=null;try{q=JSON.parse(await optionalRead(map,bestand())||'null');}catch{}
    if(q&&q.vanaf>0&&q.markt&&typeof q.markt==='object'){
      d.vanaf=q.vanaf;gezien=new Set(Array.isArray(q.gezien)?q.gezien.map(String):[]);
      for(const m of Object.keys(MARKT)){const x=q.markt[m];if(x&&goed(x.spread)&&goed(x.stop)&&goed(x.instap)&&x.spread.uren?.length===24)d.markt[m]=x;}
    }
  }
  async function meet(nu=Date.now()){
    if(bezig)return;
    bezig=true;
    try{
      const t=await status(false),s=sleutel(t);
      if(!s)return;
      if(s!==k)await laad(s);
      let anders=false;
      if(nu-spreadOp>=6e4){
        spreadOp=nu;
        for(const m of Object.keys(MARKT)){
          const q=t.quotes[m];
          if(!q||nu-q.time>6e4||!(q.ask>=q.bid))continue;
          const x=(d.markt[m]??=leeg()).spread,bp=(q.ask-q.bid)/q.bid*1e4,u=x.uren[new Date(nu).getUTCHours()];
          x.n++;x.som+=bp;u[0]++;u[1]+=bp;anders=true;
        }
      }
      const p=await portfolio().catch(()=>null);
      if(p?.live&&String(p.account)===String(t.account)){
        for(const x of p.positions){
          if(!MARKT[x.market])continue;
          if(x.sl>0)stops.set(x.id,x.sl);
          const punt=instappunt(x.reason);
          if(punt>0&&!gezien.has('i'+x.id)){
            gezien.add('i'+x.id);anders=true;
            const bp=(x.entry-punt)*KANT[x.side]/punt*1e4;
            // Meer dan 2% ernaast is geen instap op dit punt.
            if(Math.abs(bp)<200)tel((d.markt[x.market]??=leeg()).instap,bp);
          }
        }
        for(const x of p.closed){
          if(!stops.has(x.id))continue;
          const sl=stops.get(x.id);stops.delete(x.id);
          const bp=(sl-x.exit)*KANT[x.side]/sl*1e4;
          // Veel beter dan de laatst geziene stop: die was net opgeschoven. Dat telt niet.
          if(x.exitReason==='Stop-loss'&&MARKT[x.market]&&bp>-20){tel((d.markt[x.market]??=leeg()).stop,bp);anders=true;}
        }
      }
      if(anders)await writeAtomic(map,bestand(),JSON.stringify({vanaf:d.vanaf,markt:d.markt,gezien:[...gezien].slice(-300)}));
    }finally{bezig=false;}
  }
  const gem=x=>x.n?x.som/x.n:null;
  // Per markt een regel voor de controle, in gewone bedragen bij de koers van nu.
  function regels(t){
    if(!d||sleutel(t)!==k)return [];
    const nl=(n,c)=>new Intl.NumberFormat('nl-NL',{minimumFractionDigits:c,maximumFractionDigits:c}).format(n);
    return Object.entries(d.markt).filter(([m,x])=>x.spread.n>=30&&t.quotes[m]).map(([m,x])=>{
      const koers=t.quotes[m].bid,T=TEST[m],geld=bp=>{const g=bp*koers/1e4;return m==='XAUUSD'?nl(g*100,0)+' cent':nl(g,2)+' dollar';},s=gem(x.spread),duurder=s>T.kosten;
      const uren=x.spread.uren.map(([n,som],u)=>[u,n>=30?som/n:0]).sort((a,b)=>b[1]-a[1])[0],klok=u=>String(u).padStart(2,'0')+'.00';
      const deel=['Spread gemiddeld '+geld(s)+'. De test rekent '+geld(T.kosten)+' voor spread en commissie samen. Rekent je broker ook commissie, dan komt die er nog bij.'];
      if(uren[1]>2*s)deel.push('Het duurste uur begint om '+klok(new Date(Date.UTC(2026,0,1,uren[0])).toLocaleString('nl-NL',{timeZone:'Europe/Amsterdam',hour:'2-digit',hourCycle:'h23'}).match(/\d+/)[0])+' uur: '+geld(uren[1])+'.');
      if(x.stop.n)deel.push('Stops sloten gemiddeld '+geld(Math.abs(gem(x.stop)))+(gem(x.stop)<0?' beter':' slechter')+' dan ingesteld (test '+geld(T.stop)+' slechter, '+x.stop.n+' gemeten).');
      if(x.instap.n)deel.push('De trend stapte gemiddeld '+geld(Math.abs(gem(x.instap)))+(gem(x.instap)<0?' onder':' boven')+' het instappunt in ('+x.instap.n+' gemeten).');
      const slechteStop=x.stop.n>=5&&gem(x.stop)>3*T.stop;
      return {naam:'Kosten '+MARKT[m].toLowerCase(),stand:duurder||slechteStop?'let':'goed',tekst:deel.join(' '),
        doe:duurder?'Handelen kost hier meer dan in de test. Dan blijft er minder over. Vergelijk met een andere soort rekening of een andere broker.':slechteStop?'Stops sluiten hier veel slechter dan in de test. Vergelijk met een andere soort rekening of een andere broker.':''};
    });
  }
  return {meet,regels,stand:()=>d};
};
Object.assign(module.exports,{instappunt,TEST});
