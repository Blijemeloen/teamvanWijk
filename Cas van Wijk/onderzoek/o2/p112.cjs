// Ronde 112: voorwaarde bij elke instap van een trendonderdeel. Alleen gegevens van afgesloten uren.
// {volume:1|4|24,doe:'hoger'|'lager'}  volume van de laatste N uur tegen het gemiddelde van dezelfde uren in de laatste 20 handelsdagen
// {premie:24|72|168,doe:'hoger'|'lager'} dollarpremie van BTC (mini/premie.py, bestand in TVW_PREMIE): gemiddelde van N uur boven of onder dat van 30 dagen; zonder koers geen instap
//   Zelfde vorm voor andere bronnen, zoals de weekposities uit mini/cot.py (ronde 115): 'premie' is dan het nummer van de voorwaarde in dat bestand.
//   Ronde 127: anders:0.5 = als de voorwaarde niet klopt half risico in plaats van overslaan.
const HR=36e5;let PR=null;
function stand(B,z){const n=B.length,ok=new Uint8Array(n),hoog=z.doe==='hoger';if(!hoog&&z.doe!=='lager')throw Error('doe moet hoger of lager zijn');
 if(z.volume){const N=z.volume,oud=Array.from({length:24},()=>[]);let s=0;for(let i=0;i<n;i++){s+=B[i].v||0;if(i>=N)s-=B[i-N].v||0;const L=oud[Math.floor(B[i].t/HR)%24];if(L.length>=20){const g=L.reduce((p,q)=>p+q,0)/L.length;ok[i]=g>0&&(hoog?s>g:s<g)?1:0}L.push(s);if(L.length>20)L.shift()}return ok}
 if(z.premie){PR??=JSON.parse(require('fs').readFileSync(process.env.TVW_PREMIE,'utf8'));const k=PR.n.indexOf(z.premie);if(k<0)throw Error('onbekend aantal uren');for(let i=0;i<n;i++){const v=PR.t[B[i].t]?.[k];ok[i]=v!=null&&(hoog?v>0:v<0)?1:0}return ok}
 throw Error('onbekende voorwaarde')}
function poort(S,z){return {...S,init(B){const c=S.init(B);c.pt=stand(B,z);return c},orders(B,i,c,a){if(!c.pt[i]&&!z.anders)return [];const o=S.orders.call(this,B,i,c,a)||[];return c.pt[i]?o:o.map(x=>({...x,risk:(x.risk??1)*z.anders}))}}}
// Vorm per onderdeel of per pakket (via p38, optie kies). Elke lijn is een doorlopende rekening zonder limieten met een deel van het pakket; {dag: stand bij het begin van die dag}.
// groei(lijn,dag,N) = stand van deze dag gedeeld door die van N dagen eerder, dus alleen verleden.
function lijn(phase,P,endT,o){const x={...o,r:1,noLimit:true,rec:[]};phase(P,0,endT,1e9,x);const v=x.rec.map(q=>q[1]),d=x.rec.map(q=>q[0]),m=new Map(d.map((k,i)=>[k,v[i]]));
 return {v,d,op:k=>{for(let j=k;j>k-6;j--)if(m.has(j))return m.get(j)},filter(ef){const f=new Map();for(let i=0;i<v.length;i++){let ok=1;if(i>=ef){let g=0;for(let j=i-ef;j<i;j++)g+=v[j];ok=v[i-1]>=g/ef?1:0}f.set(d[i],ok)}return f}}}
const groei=(l,k,N)=>{const x=l.op(k),y=l.op(k-N);return x!=null&&y!=null?x/y:0};
module.exports={poort,stand,lijn,groei};
