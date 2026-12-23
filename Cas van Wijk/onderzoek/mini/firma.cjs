// Ronde 109: 1.2 of 1.3 met de kosten van een firma.
// node mini/firma.cjs '<json voor o2/p38.cjs>' <goudspread> <goudcommissie> <btc-spread> <btc-commissie> <glijden: laag|hoog|x3>
// Spread en commissie in basispunten (0,01%) heen en terug; een - als spread laat die markt op ons eigen kostenmodel.
// Glijden bij stoporders per kant: laag 0,2 bp, hoog 0,6 bp, x3 1 bp.
// Ronde 110: daarachter mag de rente per nacht voor een koop (bp): <rente goud> <rente btc> [<rente btc-verkoop>]. Dan tellen ook de nachten goed (goud 7 per week, woensdag drie keer; BTC elke dag).
// FTMO, december 2026: 1.45 .14 .5 6.5 hoog 1.7 8.3 . Werkt ook met "oud":true (map met oude koersen in TVW_OUD).
const path=require('path'),[,,json,gs,gc,bs,bc,slip,rg,rb,rk]=process.argv,Q=f=>require(path.join(__dirname,'..','o2',f));
const G={laag:[1,'real'],hoog:[1.6,'high'],x3:[2.5,'x3']}[slip],fout=m=>{console.error(m);process.exit(1)};let c;
try{c=JSON.parse(json)}catch{fout('Geef eerst de instelling voor p38 als JSON.')}
if(!G)fout('Kies glijden: laag, hoog of x3.');
const {MK}=Q('mkt.cjs'),[k,cost]=G;
const tal=(x,m)=>{if(!(x!==''&&+x>=0&&+x<100))fout(m+' moet een getal in basispunten zijn.');return +x*1e-4};
const zet=()=>{for(const [m,s,x,r] of [['XAU',gs,gc,rg],['BTC5',bs,bc,rb]]){if(s!=='-'){const sp=tal(s,'Spread van '+m)/k;MK[m].com=tal(x,'Commissie van '+m)/k;MK[m].sp=b=>sp*b.c}if(r!=null)MK[m].swL=tal(r,'Rente van '+m)}if(rk!=null)MK.BTC5.swS=tal(rk,'Rente van een BTC-verkoop')};zet();
const L=Q('../oud/laad.cjs'),laad=L.laad;L.laad=(...a)=>{const r=laad(...a);zet();return r};// oude koersen zetten hun eigen kosten terug
process.argv=[process.argv[0],path.join(__dirname,'..','o2','p38.cjs'),JSON.stringify({...c,cost,...(rg!=null?{sw7:true}:{})})];Q('p38.cjs');
