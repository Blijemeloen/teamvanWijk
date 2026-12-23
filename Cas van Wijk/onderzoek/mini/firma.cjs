// Ronde 109: 1.2 of 1.3 met de kosten van een firma.
// node mini/firma.cjs '<json voor o2/p38.cjs>' <goudspread> <goudcommissie> <btc-spread> <btc-commissie> <glijden: laag|hoog|x3>
// Spread en commissie in basispunten (0,01%) heen en terug; een - als spread laat die markt op ons eigen kostenmodel.
// Glijden bij stoporders per kant: laag 0,2 bp, hoog 0,6 bp, x3 1 bp.
const path=require('path'),[,,json,gs,gc,bs,bc,slip]=process.argv,Q=f=>require(path.join(__dirname,'..','o2',f));
const G={laag:[1,'real'],hoog:[1.6,'high'],x3:[2.5,'x3']}[slip],fout=m=>{console.error(m);process.exit(1)};let c;
try{c=JSON.parse(json)}catch{fout('Geef eerst de instelling voor p38 als JSON.')}
if(!G)fout('Kies glijden: laag, hoog of x3.');
const {MK}=Q('mkt.cjs'),[k,cost]=G;
for(const [m,s,x] of [['XAU',gs,gc],['BTC5',bs,bc]]){if(s==='-')continue;if(!(+s>=0&&+x>=0&&+s<100&&+x<100))fout('Spread en commissie van '+m+' moeten getallen in basispunten zijn.');MK[m].sp=b=>+s*1e-4*b.c/k;MK[m].com=+x*1e-4/k}
process.argv=[process.argv[0],path.join(__dirname,'..','o2','p38.cjs'),JSON.stringify({...c,cost})];Q('p38.cjs');
