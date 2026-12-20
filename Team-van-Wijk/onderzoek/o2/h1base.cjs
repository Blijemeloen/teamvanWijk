// Referentie: bestaande H1-strategieën (Fase 2 snel e.a.) op beide fases binnen 90 dagen, 61 starts/jaar, 2023 t/m 2025 (H1 eindigt 2025-06-06).
process.argv[2]=require('./paden.cjs').DATA+'fz_XAU_1h_data.csv';process.env.ATR='sma48';
const C=require('path').join(__dirname,'..','checks')+'/';const {trades}=require(C+'tactieken.cjs'),{merge}=require(C+'fase1.cjs');
const DAY=864e5,O={office:true,sma48:true};
const asia=(st,rr)=>trades('rangeLive',st,rr,10000,{...O,a:0,b:7,c:7,d:14});const d20=(st,rr)=>trades('dDon',st,rr,10000,{...O,N:20,trend:'tema200',h0:7,h1:20});
const prep=L=>L.slice().sort((a,b)=>a.t1-b.t1).map(x=>({...x,d0:Math.floor(x.t1/DAY)}));
function phase(L,k,end,t,r){let bal=100,ds=100,cur=-1,td=new Set();for(;k<L.length&&L[k].t0<end;k++){const x=L[k];if(x.d0!==cur){cur=x.d0;ds=bal}if(ds-bal>=2)continue;
 const pnl=(bal<95?r/2:r)*x.R;td.add(x.d0);const low=bal+Math.min(0,pnl);if(low<=90||ds-low>=5)return {res:-1};bal+=pnl;if(bal>=100+t)return {res:1,t:x.t1+Math.max(0,4-td.size)*DAY}}return {res:0}}
function chal(L,s,r){const end=s+90*DAY;let k=L.findIndex(x=>x.t0>=s);const a=phase(L,k,end,10,r);if(a.res!==1)return false;k=L.findIndex(x=>x.t0>=a.t+DAY);if(k<0)return false;return phase(L,k,end,5,r).res===1}
const lists={'Fase 2 snel (Azië 1.5/4R + 20d 1.5/3R)':prep(merge(asia(1.5,4),d20(1.5,3))),'Azië 1.5/4R':prep(merge(asia(1.5,4))),'20d 1.5/3R':prep(merge(d20(1.5,3)))};
const last=Date.UTC(2025,5,6);
for(const [n,L] of Object.entries(lists)){const row=[];for(const y of [2023,2024,2025]){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),last-90*DAY);let ok=0;for(let j=0;j<61;j++){const s=a+Math.round((b-a)/DAY*j/60)*DAY;if(chal(L,s,.9))ok++}row.push(y+' '+ok+'/61')}
 const E=L.filter(x=>x.t0>=Date.UTC(2023,0,1));console.log(n.padEnd(42),row.join('  '),'| trades 2023+',E.length,'gem R',(E.reduce((s,x)=>s+x.R,0)/E.length).toFixed(3))}
