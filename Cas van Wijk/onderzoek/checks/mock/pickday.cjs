// Kies de laatste werkdag in de MT5-data met een Azië-keuze (mee of tegen) en geef het tijdstip 02:00:30 UTC.
const fs=require('fs'),vm=require('vm');const O2=require('path').join(__dirname,'..','..','o2')+'/';
const ctx={Intl,Math,Map,Date,Number,Infinity,console};vm.createContext(ctx);
vm.runInContext(fs.readFileSync(O2+'kantoor/fund.js','utf8')+';this.F={tvwFundRows,tvwFundPick}',ctx);
const {load}=require(O2+'mt5.cjs'),{U}=require(O2+'stratG.cjs');
const H=load('H1').map(b=>({...b,t:U(b.t)})),M=load('M15').map(b=>({...b,t:U(b.t)}));const rows=ctx.F.tvwFundRows(H,M);
for(let k=rows.length-1;k>0;k--){const p=ctx.F.tvwFundPick(rows,rows[k].d);if(p.pick){console.log(JSON.stringify({d:rows[k].d,at:rows[k].d*864e5+2*36e5+30000,pick:p.pick,dir:rows[k].s.dir,dist:rows[k].s.dist,why:p.why}));break}}
