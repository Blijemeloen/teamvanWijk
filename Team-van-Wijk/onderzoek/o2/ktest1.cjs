// Pariteit: kantoorfuncties (fund.js) tegen onderzoeksregel stratA op MT5-data.
const fs=require('fs'),vm=require('vm');const ctx={Intl,Math,Map,Date,Number,Infinity,console};vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname+'/kantoor/fund.js','utf8')+';this.F={tvwFundRows,tvwFundPick,tvwFServerToUtc}',ctx);const F=ctx.F;
const {load}=require('./mt5.cjs');const {gptA}=require('./stratA.cjs');
const H=load('H1'),M=load('M15');
const conv=a=>a.map(b=>({...b,t:F.tvwFServerToUtc(b.t)}));
let t0=Date.now();const rows=F.tvwFundRows(conv(H),conv(M));console.log('rijen',rows.length,'ms',Date.now()-t0);
const A=gptA({M,N:120,thr:2});const c=A.init(H);
let same=0,diff=0,miss=0,ex=[];const cnt={1:0,'-1':0,0:0};
for(const [d,k] of c.pick){const r=F.tvwFundPick(rows,d);if(!rows.some(x=>x.d===d)){miss++;continue}cnt[r.pick]++;if(r.pick===k)same++;else{diff++;if(ex.length<5)ex.push([new Date(d*864e5).toISOString().slice(0,10),k,r.pick,r.sa?.toFixed(2),r.sb?.toFixed(2)])}}
console.log({same,diff,miss,cnt,ex});
// Afgekapte geschiedenis zoals de EA die levert: laatste 7000 H1 en 28000 M15 op diverse momenten.
let ok=0,bad=0;const Hu=conv(H),Mu=conv(M);
for(let back=0;back<400;back+=20){const end=Hu.length-1-back*23;const tEnd=Hu[end].t;const h=Hu.slice(Math.max(0,end-7000),end+1),mEnd=Mu.findIndex(b=>b.t>tEnd);const m=Mu.slice(Math.max(0,mEnd-28000),mEnd);
 const r=F.tvwFundRows(h,m);const last=r.at(-1);if(!last)continue;const p=F.tvwFundPick(r,last.d).pick,q=c.pick.get(last.d);if(p===q)ok++;else{bad++;console.log('verschil',new Date(last.d*864e5).toISOString().slice(0,10),p,q)}}
console.log('afgekapt gelijk',ok,'anders',bad);
