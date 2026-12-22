// Ronde 97: resultaat per onderdeel (T goudtrend, A Azië, B BTC-trend, L Londen-uitbraak) en jaar, zonder rem, filter of plafond. node oud/delen.cjs <van> <tot> <high|x3> [mt5|oud] [onderdelen]
const {MK}=require('../o2/mkt.cjs'),{api,phase}=require('../o2/engP.cjs'),{donH}=require('../o2/stratH.cjs'),{gptA}=require('../o2/stratA.cjs');
const [van,tot,cost='high',bron,alleen]=process.argv.slice(2),a=+van,z=+tot;if(bron!=='mt5')require('./laad.cjs').laad(MK,a,z);const X=MK.XAU.M();
const L={T:['XAU',donH({N:48,X:24,sk:3,U:4,step:1,tf:0,both:false,tag:'T'}),.7],A:['XAU',gptA({M:X,N:120,thr:2}),.8]};L.L=['XAU',require('../o2/p101.cjs').londen(),.8];if(a>=2018)L.B=['BTC5',donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:false}),.5];
// Ronde 99: K = verkoopkant BTC zoals bs in p38, Q = koopregel van BTC gespiegeld zonder dagfilter.
const so=x=>({...x,orders:(B,i,c,q)=>(x.orders.call(x,B,i,c,q)||[]).filter(o=>o.dir<0)});if(a>=2018){L.K=['BTC5',so(donH({N:96,X:24,sk:3,U:2,step:1,tf:50,tag:'BS'})),.5];L.Q=['BTC5',so(donH({N:96,X:24,sk:3,U:3,step:1,tf:0,both:true})),.5]}
for(const [k,[n,S,w]] of Object.entries(L)){if(alleen&&!alleen.includes(k))continue;const P=api([{name:n,H:MK[n].H(),M:n==='XAU'?X:MK[n].M(),cfg:MK[n],S,w}]).P,o={r:1,cost,noLimit:true,rec:[],book:[]};phase(P,0,Date.UTC(z+1,0,1),1e9,o);const Y={},N={};
 for(let i=1;i<o.rec.length;i++){const y=new Date(o.rec[i-1][0]*864e5).getUTCFullYear();if(y>=a)(Y[y]??=[]).push(o.rec[i][1]/o.rec[i-1][1]-1)}for(const p of o.book){const y=new Date(p.t).getUTCFullYear();N[y]=(N[y]||0)+1}
 const sh=x=>{const m=x.reduce((s,v)=>s+v,0)/x.length,s=Math.sqrt(x.reduce((q,v)=>q+(v-m)**2,0)/x.length);return m/s*Math.sqrt('BKQ'.includes(k)?365:260)};
 console.log(k,cost,bron||'oud',Object.entries(Y).map(([y,x])=>`${y} ${((x.reduce((q,v)=>q*(1+v),1)-1)*100).toFixed(0)}% S${sh(x).toFixed(1)} n${N[y]||0}`).join(' | '),'| Sharpe alles',sh(Object.values(Y).flat()).toFixed(2))}
