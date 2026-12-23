// Alleen voor tests: laat Date in dit proces lopen vanaf TVW_FAKE_NOW (ms), in echte snelheid.
// TVW_SPRONG = bestand met milliseconden die erbij komen. Zo zet een test de klok van MT5 en de brug tegelijk vooruit.
const T=+process.env.TVW_FAKE_NOW;if(T>0){const RD=Date,BASIS=T-RD.now(),F=process.env.TVW_SPRONG;let OFF=BASIS,gezien=0;
 const nu=()=>{const t=RD.now();if(F&&t-gezien>100){gezien=t;try{OFF=BASIS+(+require('fs').readFileSync(F,'utf8')||0)}catch{}}return t+OFF};
 class D extends RD{constructor(...a){if(a.length===0)super(nu());else super(...a)}static now(){return nu()}}
 globalThis.Date=D;}
