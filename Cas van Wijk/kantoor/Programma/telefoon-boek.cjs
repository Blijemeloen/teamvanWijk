'use strict';
// V27.59: grafieken en geschiedenis voor de telefoon (telefoon.cjs). Leest de candles en trades die MT5 al doorgeeft en rekent niets over het handelen.
// De EA stuurt alleen de laatste 25 gesloten trades. Het kantoor bewaart ze hier per rekening, zodat oudere trades op je telefoon blijven staan.
const TIJDEN={M15:9e5,H1:36e5,H4:144e5,D1:864e5}, HOOG=600, BEWAAR=3000, STUUR=500;

// De candles van MT5, met achteraan de candle die nog loopt. Die volgt de koers van nu (bied, net als in MT5).
function reeks({tijd,lang,kort,live,quote}){
  const uit=[],duur=TIJDEN[tijd],zet=b=>{const k=uit.at(-1),r=[b.t,b.o,b.h,b.l,b.c];if(k&&b.t<k[0]||!r.slice(1).every(x=>x>0&&Number.isFinite(x)))return;if(k&&b.t===k[0])uit[uit.length-1]=r;else uit.push(r);};
  const begin=kort?.[tijd]?.[0]?.t??Infinity;
  for(const b of lang?.[tijd]||[])if(b.t<begin)zet(b);
  for(const b of kort?.[tijd]||[])zet(b);
  for(const b of live?.[tijd]||[])if(uit.length)zet(b);
  const k=uit.at(-1),bod=quote?.bid;
  if(k&&bod>0&&quote.time>=k[0]){
    const stap=Math.floor((quote.time-k[0])/duur);
    if(stap)uit.push([k[0]+stap*duur,bod,bod,bod,bod]);else uit[uit.length-1]=[k[0],k[1],Math.max(k[2],bod),Math.min(k[3],bod),bod];
  }
  return uit;
}
// De periode die bij een gesloten trade past: zo klein mogelijk, met hoogstens 60 candles tussen in en uit, en alleen als de koersen zo ver terug gaan.
function rondTrade(x,perTijd){
  for(const [tijd,duur] of Object.entries(TIJDEN)){
    const b=perTijd[tijd];if((x.tot-x.van)/duur>60&&tijd!=='D1'||!b?.length||b[0][0]>x.van)continue;
    const voor=q=>{let i=b.findIndex(c=>c[0]>q);return (i<0?b.length:i)-1;},a=voor(x.van),z=voor(x.tot);
    return {tijd,bars:b.slice(Math.max(0,a-24),z+13)};
  }
  return {tijd:'',bars:[]};
}
const goed=x=>x&&typeof x.id==='string'&&/^[A-Z0-9]{3,12}$/.test(x.markt)&&[x.van,x.tot,x.instap,x.uit,x.winst,x.lots].every(Number.isFinite);
// Een trade die er al in staat blijft zoals hij was. Alleen een reden die eerst ontbrak komt er nog bij.
function vulAan(boek,nieuw){
  const ken=new Map(boek.map(x=>[x.id,x]));let anders=false;
  for(const x of nieuw){
    if(!goed(x))continue;
    const oud=ken.get(x.id);
    if(!oud){ken.set(x.id,x);anders=true;}else if(!oud.meer?.length&&x.meer.length){ken.set(x.id,{...oud,deel:x.deel,waarom:x.waarom,meer:x.meer,stop:x.stop});anders=true;}
  }
  return anders?[...ken.values()].sort((a,b)=>b.tot-a.tot||(b.id>a.id?1:-1)).slice(0,BEWAAR):boek;
}

module.exports=function({portfolio,lees,bewaar,candles,lang,waaromTrade,waaromDicht}){
  let rekening='',boek=[],rij=Promise.resolve(),mist={naam:'',at:0};
  const regel=x=>({id:x.id,markt:x.market,kant:x.side,lots:x.volume,van:x.opened,tot:x.closed,instap:x.entry,uit:x.exit,winst:x.pnl,deel:x.strategy||'',door:x.exitReason||'',stop:+x.plan?.stop||0,...waaromTrade(x),sluit:waaromDicht(x)});
  // Een voor een, zodat twee lezers het bestand nooit door elkaar schrijven.
  const bij=p=>rij=rij.catch(()=>{}).then(async()=>{
    p??=await portfolio();
    if(!p||!/^\d{1,20}$/.test(p.account||''))return boek;
    const naam='geschiedenis-'+p.account+'.json';
    const nieuw=(p.closed||[]).map(regel);
    if(rekening!==p.account){
      const d=await lees(naam);
      // Niets gelezen kan ook betekenen dat Windows het bestand even vasthield. Pas als het na een minuut nog zo is, beginnen we een nieuw boek.
      if(!d){if(mist.naam!==naam)mist={naam,at:Date.now()};if(Date.now()-mist.at<6e4){rekening='';return boek=vulAan([],nieuw);}}
      boek=Array.isArray(d?.trades)?d.trades.filter(goed):[];rekening=p.account;
    }
    const n=vulAan(boek,nieuw);
    if(n!==boek){await bewaar(naam,{trades:n});boek=n;}
    return boek;
  });
  const dun=({meer,...x})=>x;
  const cijfers=q=>Math.min(5,q?.digits??2);
  async function alles(markt,p,quote,ver=true){
    const [kort,l]=await Promise.all([candles(markt),ver?lang(markt):null]);
    return tijd=>reeks({tijd,lang:l,kort,live:p?.liveBars?.[markt],quote});
  }
  return {
    bij,
    // Verandert als er een trade bij komt; dan haalt de telefoon de geschiedenis opnieuw op.
    merk:vanaf=>{const b=boek.filter(x=>x.tot>vanaf);return b.length+'.'+(b[0]?.id||'');},
    lijst:async(vanaf,quotes)=>(await bij()).filter(x=>x.tot>vanaf).slice(0,STUUR).map(x=>({...dun(x),cijfers:cijfers(quotes?.[x.markt])})),
    // n = hoeveel candles vanaf achteren; de telefoon vraagt eerst alles en daarna alleen de laatste paar. Die staan in het kleine bestand, dan blijft het grote dicht.
    async grafiek({markt,tijd,n,p,quote,koopt,vanaf}){
      const b=(await alles(markt,p,quote,!n||n>60))(tijd).slice(-Math.min(HOOG,n||HOOG)),eerste=b[0]?.[0]??Infinity;
      return {markt,tijd,bars:b,cijfers:cijfers(quote),bod:quote?.bid||null,at:quote?.time||0,koopt:koopt||null,
        open:(p?.positions||[]).filter(x=>x.market===markt).slice(0,40).map(x=>({kant:x.side,lots:x.volume,van:x.opened,instap:x.entry,stop:x.sl,doel:x.tp,winst:x.pnl+(+x.swap||0),trend:/^Koers raakt /.test(x.reason||'')})),
        dicht:boek.filter(x=>x.markt===markt&&x.tot>vanaf&&x.tot>=eerste).slice(0,60).map(({kant,van,tot,instap,uit,winst})=>({kant,van,tot,instap,uit,winst}))};
    },
    async trade(id,p,quotes){
      const x=(await bij()).find(q=>q.id===id);if(!x)return null;
      const f=await alles(x.markt,p,null);
      return {...x,cijfers:cijfers(quotes?.[x.markt]),...rondTrade(x,Object.fromEntries(Object.keys(TIJDEN).map(t=>[t,f(t)])))};
    }
  };
};
Object.assign(module.exports,{TIJDEN,reeks,rondTrade,vulAan});
