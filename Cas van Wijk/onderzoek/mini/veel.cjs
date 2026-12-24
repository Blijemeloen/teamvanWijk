// Ronde 128: veel versies van 1.3 Plus in één proces, ruim vier keer sneller. node mini/veel.cjs <meting> <jaar> < versies.txt   (oude jaren: zet TVW_OUD)
// Elke regel in versies.txt is een naam met wat er anders is dan 1.3 Plus, bijvoorbeeld:  C2 {"wachtVorm":[45,20],"regelTot":90}   Alleen een naam = 1.3 Plus zelf.
// meting = oud-ftmo, oud-eigen (2018-2022), nieuw-ftmo, nieuw-eigen of nieuw-glij (2023+, glij = extra glijden). Rekenen doen mini/firma.cjs en o2/p38.cjs zelf.
// Koersen, voorbereiding en resultaatlijn worden één keer gemaakt zolang alleen de grootte van trades verandert (sleutels in GROOTTE), anders opnieuw.
const R=require('path').resolve(__dirname,'..')+'/',fs=require('fs');const [,,meting,jaar]=process.argv;process.chdir(R);
const GROOTTE=new Set(['r','r2','eg','regel','stuur','b1','b2','wachtVorm','remEq','regelTot','D','hz','starts','wkStat','why','vec','rn','efOnder']);
const {MK}=require(R+'o2/mkt.cjs'),L=require(R+'oud/laad.cjs'),E=require(R+'o2/engP.cjs');
const memo=()=>{for(const m of ['XAU','BTC5'])for(const f of ['H','M']){const x=MK[m][f];let v;MK[m][f]=()=>v??=x()}};
const laad0=L.laad;let klaar=null;const laad=(...a)=>{const k=JSON.stringify(a.slice(1));if(klaar===k)return;if(klaar)throw Error('andere periode in één proces: '+k+' na '+klaar);klaar=k;laad0(...a);memo()};
const oud=/^(oud|oanda)-/.test(meting);if(!oud)memo();
const api0=E.api,phase0=E.phase,apiM=new Map(),lijnM=new Map();let sleutel='';
E.api=mk=>{if(!sleutel)return api0(mk);if(!apiM.has(sleutel))apiM.set(sleutel,api0(mk));return apiM.get(sleutel)};
E.phase=(P,k0,tEnd,target,o)=>{if(target===1e9&&o.noLimit&&o.rec&&sleutel){const k=sleutel+[k0,tEnd,o.eqCap,o.cost,o.sw7];if(!lijnM.has(k)){const n=o.rec.length;phase0(P,k0,tEnd,target,o);lijnM.set(k,o.rec.slice(n))}else o.rec.push(...lijnM.get(k));return {res:0}}return phase0(P,k0,tEnd,target,o)};
const basis={...(oud?{oud:true}:{}),years:[+jaar],r:1.25,r2:1.25,cap:4.5,ef:60,eg:.5,shCap:6.428571428571429,D:90,starts:183,wacht:2,idee:{max:2}};
const kosten={ftmo:'hoog',glij:'x3'}[meting.split('-')[1]],log=console.log;
for(const regel of fs.readFileSync(0,'utf8').split('\n').filter(Boolean)){const i=regel.indexOf(' '),naam=i<0?regel:regel.slice(0,i),x=i<0?{}:JSON.parse(regel.slice(i+1));
 sleutel=Object.keys(x).every(k=>GROOTTE.has(k))?'g':'';const j={...basis,...x},f=R+(kosten?'mini/firma.cjs':'o2/p38.cjs');
 process.argv=kosten?[process.argv[0],f,JSON.stringify(j),'1.45','.14','.5','6.5',kosten,'1.7','8.3']:[process.argv[0],f,JSON.stringify({...j,sw7:true})];
 L.laad=laad;const uit=[];console.log=(...a)=>uit.push(a.join(' '));for(const q of ['mini/firma.cjs','o2/p38.cjs','o2/p103.cjs'])delete require.cache[R+q];
 try{require(f)}finally{console.log=log}
 const r=uit.at(-1).replace(/^.*\| (20\d\d) /,'$1 '),ws=uit.find(l=>l.startsWith('WS')),hz=uit.find(l=>l.startsWith('binnen'));log(naam,meting,r+(hz?' # '+hz:'')+(ws?' # '+ws:''))}
