// Ronde 97 F: Londen-uitbraak op goud (openbare regel, mql5.com blog 777540). Bereik van [a,b) uur servertijd, stoporders op beide kanten vanaf uur b,
// één trade per dag, stop = breedte van het bereik (hoogstens cap van de prijs), break-even bij be R, sluiten op uur x. Beslissen op H1, uitvoeren op M15.
const {hr}=require('./stratH.cjs');const DAY=864e5,HR=36e5;
function londen({a=3,b=8,x=21,be=1.5,lo=.003,hi=.016,cap=.006,tag='L'}={}){return {tag,
 init(B){const R=new Map();for(const q of B){const h=hr(q.t),d=Math.floor(q.t/DAY);if(h>=a&&h<b){const r=R.get(d)||{h:-1e9,l:1e9,n:0};r.h=Math.max(r.h,q.h);r.l=Math.min(r.l,q.l);r.c=q.c;r.n++;R.set(d,r)}else if(h>=b){const r=R.get(d);if(r){r.na??=[];r.na.push([q.t,q.h,q.l])}}}return R},
 orders(B,i,R,acct){const t=B[i].t,h=hr(t),d=Math.floor(t/DAY),wd=new Date(t).getUTCDay();if(wd%6===0||h<b-1||h>=x-1)return [];const r=R.get(d);if(!r||r.n<b-a||acct.pos.some(p=>p.tag===tag))return [];
  const w=(r.h-r.l)/r.c;if(w<lo||w>hi)return [];for(const [s,H,L] of r.na||[]){if(s>t)break;if(H>=r.h||L<=r.l)return []}// al uitgebroken: dag klaar
  const D=Math.min(r.h-r.l,cap*r.c),g={},mk=(dir,px)=>Object.defineProperty({dir,type:'stop',px,sl:px-dir*D,tag},'_done',{get:()=>g.v,set:v=>{g.v=v}});return [mk(1,r.h),mk(-1,r.l)]},
 manage(B,i,p){if(p.tag!==tag||!be)return null;p.x.d??=Math.abs(p.ent-p.sl);return (p.d>0?B[i].h-p.ent:p.ent-B[i].l)>=be*p.x.d?p.ent:null},
 exit(B,i,p){return p.tag===tag&&(hr(B[i].t)>=x-1||Math.floor(B[i].t/DAY)!==Math.floor(p.t/DAY))}}}
module.exports={londen};
