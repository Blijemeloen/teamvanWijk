// Alleen voor tests: laat Date in dit proces lopen vanaf TVW_FAKE_NOW (ms), in echte snelheid.
const T=+process.env.TVW_FAKE_NOW;if(T>0){const RD=Date,OFF=T-RD.now();
 class D extends RD{constructor(...a){if(a.length===0)super(RD.now()+OFF);else super(...a)}static now(){return RD.now()+OFF}}
 globalThis.Date=D;}
