// Ronde 112 E: een andere tactiek per fase. node mini/paar.cjs <map> <starts> [tactieken voor de vormkeuze, bv. 'v13,R;v13,R,zA' [lengtes in dagen, bv. 20,60,120]] : elk bestand <tactiek>.json in de map komt uit p38 met "duur".
// Geeft per paar (tactiek fase 1 / tactiek fase 2) het aantal starts per jaar dat beide fases binnen D dagen haalt, met hetzelfde startrooster als p38. x = rekening kwijt.
const fs=require('fs'),path=require('path'),[,,map,st,vorm,lengtes]=process.argv,DAY=864e5,Q=+st||183;
const N=fs.readdirSync(map).filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5)).sort(),T=Object.fromEntries(N.map(n=>[n,JSON.parse(fs.readFileSync(path.join(map,n+'.json'),'utf8'))]));
const {jaren,D,endT}=T[N[0]];
// kies1 en kies2 geven bij een startdag de naam van de tactiek; een start telt als beide fases vóór het einde klaar zijn.
function tel(kies1,kies2){const uit=[];let weg=0;for(const y of jaren){const a=Date.UTC(y,0,1),b=Math.min(Date.UTC(y,11,31),endT-D*DAY);let ok=0;for(let q=0;q<Q;q++){const d0=a/DAY+Math.round((b-a)/DAY*q/(Q-1)),e=(d0+D)*DAY,f=T[kies1(d0)].dagen[d0][0];
  if(f[0]<0){if(f[1]<e)weg++;continue}if(f[0]!==1||f[1]>=e)continue;const d2=Math.floor(f[2]/DAY)+1;if(d2*DAY>=e)continue;const g=T[kies2(d2)].dagen[d2][1];if(g[0]===1&&g[1]<e)ok++;else if(g[0]<0&&g[1]<e)weg++}
  uit.push(ok)}return {uit,som:uit.reduce((p,q)=>p+q,0),weg:+(weg/Q/jaren.length*100).toFixed(1)}}
const R=[];for(const p of N)for(const q of N)R.push({naam:p+' / '+q,...tel(()=>p,()=>q)});
// Vorm: de tactiek waarvan de resultaatlijn over L dagen het meest steeg (stand van de startdag tegen L dagen eerder, dus alleen verleden).
const groei=(n,d,L)=>{const x=T[n].dagen[d]?.[2],y=T[n].dagen[d-L]?.[2];return x!=null&&y!=null?x/y:0};
if(vorm)for(const set of vorm.split(';')){const S=set.split(',');for(const L of (lengtes||'20,60,120').split(',').map(Number)){const k=d=>S.reduce((m,n)=>groei(n,d,L)>groei(m,d,L)?n:m,S[0]);R.push({naam:'vorm '+L+' uit '+S.join('+'),...tel(k,k)})}}
process.stdout.write(JSON.stringify(R));
