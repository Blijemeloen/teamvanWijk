// Ronde 84 (Claude): macrofilter voor de goudtrend. FRED-reeks (data/fred/<id>.csv), verandering over L dagen,
// alleen waarden van vóór de handelsdag. Gunstig (reeks daalt) = risico ×1, ongunstig = risico × lo.
const fs=require('fs'),{DATA}=require('./paden.cjs');const DAY=864e5;
function series(id){return fs.readFileSync(DATA+'fred/'+id+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>{const [d,v]=l.split(',');return [Date.parse(d+'T00:00:00Z'),+v]}).filter(x=>!isNaN(x[1]))}
function macro(s,{id,L=20,lo=.5,dir=-1}){const S=series(id);const T=S.map(x=>x[0]);
 const at=t=>{let lo_=0,hi=T.length;while(lo_<hi){const m=(lo_+hi)>>1;if(T[m]<t)lo_=m+1;else hi=m}return lo_-1};// laatste waarde strikt vóór dag t
 const fav=t=>{const d=Math.floor(t/DAY)*DAY,i=at(d);if(i-L<0)return true;return Math.sign(S[i][1]-S[i-L][1])*dir>=0};
 return {...s,orders(B,i,c,a){const out=s.orders.call(s,B,i,c,a)||[];if(fav(B[i].t))return out;return out.map(o=>({...o,risk:(o.risk??1)*lo}))}}}
module.exports={macro,series};
