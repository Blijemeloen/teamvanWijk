// Forex-geheugen: rekenkern. Zelfde regels als onderzoek/niveau/motor.cjs (ronde 100), maar balk voor balk:
// zo groeit het geheugen door met nieuwe koersen. Werkt in de browser en in Node.
// Tijden zijn servertijd in seconden (New York + 7 uur). Een dag loopt dus van 17.00 tot 17.00 uur New York.
(function(wereld){'use strict';
const G=5,W=.1,MAX=2880,N=45000,E=1e-9,DAG=86400;
const STERK=2.5,MINST=5; // sterk niveau: minstens 5 draaipunten en duidelijk meer dan in de omgeving
const DUUR={M5:300,M15:900,H1:3600,H4:14400,D1:DAG};
const pipVan=p=>p.endsWith('JPY')?.01:.0001;

// Orderblock: de laatste tegengestelde kaars voor een uitbraak (slot voorbij de laatste top of bodem).
// z[0] = steun, z[1] = weerstand. n = aantal keer teruggeraakt, s = grootte van de uitbraak in ATR.
class Blok{
  constructor(m,s){this.m=m;this.k=null;this.b=[];this.sh=null;this.sl=null;this.z=[[],[]];if(s)Object.assign(this,s);}
  raak(h,l,c){
    for(const r of[0,1])this.z[r]=this.z[r].filter(z=>{
      if(r?c>z.h:c<z.l)return false;
      const i=r?h>=z.l:l<=z.h;if(i&&!z.i)z.n++;z.i=i;return true;});
  }
  balk(ts,duur,dag,o,h,l,c,at){
    if(duur>this.m*60){ // gat in de fijne koersen: bestaande blokken bijwerken, geen nieuwe zoeken
      if(this.k!==null)this.klaar(at);
      this.raak(h,l,c);this.b=[];this.k=this.sh=this.sl=null;return;
    }
    const k=Math.floor(ts/60/this.m);
    if(k!==this.k){if(this.k!==null)this.klaar(at);this.k=k;this.b.push([o,h,l,c,dag]);return;}
    const q=this.b[this.b.length-1];if(h>q[1])q[1]=h;if(l<q[2])q[2]=l;q[3]=c;
  }
  klaar(at){
    const b=this.b,j=b.length-1,q=j-2,H=x=>b[x][1],L=x=>b[x][2],c=b[j][3];
    this.raak(H(j),L(j),c);
    if(j<4||!at)return;
    if(H(q)>H(q-1)&&H(q)>H(q-2)&&H(q)>=H(j-1)&&H(q)>=H(j))this.sh=[q,H(q)];
    if(L(q)<L(q-1)&&L(q)<L(q-2)&&L(q)<=L(j-1)&&L(q)<=L(j))this.sl=[q,L(q)];
    if(this.sh&&c>this.sh[1]){
      const s=this.sh[0];let m=s;for(let x=s;x<=j;x++)if(L(x)<L(m))m=x;
      let y=m;while(y>s&&b[y][3]>=b[y][0])y--;if(b[y][3]>=b[y][0])y=m;
      this.nieuw(0,b[y],(c-H(y))/at);this.sh=null;
    }
    if(this.sl&&c<this.sl[1]){
      const s=this.sl[0];let m=s;for(let x=s;x<=j;x++)if(H(x)>H(m))m=x;
      let y=m;while(y>s&&b[y][3]<=b[y][0])y--;if(b[y][3]<=b[y][0])y=m;
      this.nieuw(1,b[y],(L(y)-c)/at);this.sl=null;
    }
    const t=Math.min(j-4,this.sh?this.sh[0]:j,this.sl?this.sl[0]:j);
    if(t>0){b.splice(0,t);if(this.sh)this.sh[0]-=t;if(this.sl)this.sl[0]-=t;}
  }
  nieuw(r,b,s){const z={l:b[2],h:b[1],n:0,i:false,s,d:b[4]};this.z[r].push(z);if(this.meld)this.meld(this.m,r,z);}
  staat(){const{m,k,b,sh,sl,z}=this;return{m,k,b,sh,sl,z};}
}

class Geheugen{
  constructor(paar,s){
    this.paar=paar;this.pip=pipVan(paar);
    this.s=s?JSON.parse(JSON.stringify(s)):{dag:null,nd:0,at:0,tr:[],vc:null,zr:0,open:[],tot:0,h4:null,d1:null};
    this.h4=new Blok(240,this.s.h4);this.d1=new Blok(1440,this.s.d1);
    this.draai=[];this.oud=[];this.bez=[];this.dagen=[];this.weken=[]; // draai/oud: [pip, dag, 1 = top of -1 = bodem], bez: [niveau, dag, kant, uitkomst]
    this.a=new Float64Array(N);this.som_=new Float64Array(N+1);this.vers=false;
  }
  plus(pip,dag,soort){this.draai.push([pip,dag,soort]);if(pip>=0&&pip<N){this.a[pip]++;this.vers=false;}}
  som(l,h){
    if(!this.vers){for(let i=0,q=0;i<N;i++)this.som_[i+1]=q+=this.a[i];this.vers=true;}
    l=Math.max(0,l);h=Math.min(N-1,h);return h<l?0:this.som_[h+1]-this.som_[l];
  }
  venster(){return Math.max(G/2,W*this.s.at/this.pip);}
  // hoe vaak draaide de prijs op dit niveau, en hoeveel is gewoon in de omgeving (1,5 ATR)?
  sterkte(k){
    const x=k*G,r=1.5*this.s.at/this.pip,w=this.venster(),lo=Math.ceil(x-w),hi=Math.floor(x+w),rl=Math.ceil(x-r),rh=Math.floor(x+r),m=hi-lo+1;
    const n=this.som(lo,hi),o=(this.som(rl,rh)-n)/(rh-rl+1-m)*m;
    return{n,o,z:(n-o)/Math.sqrt(Math.max(o,.5)),lo,hi};
  }
  zones(van,tot){
    const uit=[];let z=null;
    for(let k=Math.floor(van/this.pip/G);k<=Math.ceil(tot/this.pip/G);k++){
      const q=this.sterkte(k);if(q.z<STERK||q.n<MINST)continue;
      if(z&&k-z.k2<=2){z.k2=k;if(q.z>z.z)Object.assign(z,q,{k});}else uit.push(z={k,k1:k,k2:k,...q});
    }
    return uit;
  }
  // één afgesloten balk
  balk(ts,duur,o,h,l,c){
    const s=this.s,p=this.pip,dag=Math.floor(ts/DAG),av=s.at;
    if(s.dag===null){const k=Math.floor(c/p/G);Object.assign(s,{dag,dop:o,dh:h,dl:l,dc:c,st:k,we:k+1,tot:ts+duur});return;}
    if(dag!==s.dag){this.sluitDag();s.dag=dag;s.dop=o;s.dh=h;s.dl=l;}else{if(h>s.dh)s.dh=h;if(l<s.dl)s.dl=l;}
    s.dc=c;const at=s.at;
    this.h4.balk(ts,duur,dag,o,h,l,c,av);this.d1.balk(ts,duur,dag,o,h,l,c,av);
    if(s.open.length)s.open=s.open.filter(b=>{b.u+=duur/300;return!this.beslis(b,h,l);});
    const kl=Math.ceil(l/p/G-E),kh=Math.floor(h/p/G+E);
    for(let k=s.st-1;k>=kl;k--)this.bezoek(k,1,h,l,ts);if(kl<s.st)s.st=kl;
    for(let k=s.we+1;k<=kh;k++)this.bezoek(k,-1,h,l,ts);if(kh>s.we)s.we=kh;
    if(at){
      const x=Math.floor((c-at)/p/G)+1,y=Math.ceil((c+at)/p/G)-1;if(x>s.st)s.st=x;if(y<s.we)s.we=y;
      this.zigzag(h,l,at,dag);
    }
    s.tot=ts+duur;
  }
  sluitDag(){
    const s=this.s;s.tr.push(s.vc===null?s.dh-s.dl:Math.max(s.dh,s.vc)-Math.min(s.dl,s.vc));if(s.tr.length>20)s.tr.shift();
    s.vc=s.dc;s.nd++;s.at=s.tr.length>=20?s.tr.reduce((x,y)=>x+y)/20:0;this.dagen.push([s.dag,s.dop,s.dh,s.dl,s.dc]);
  }
  // draaipunt: een top of bodem telt zodra de prijs er 1 ATR van is teruggelopen
  zigzag(h,l,at,dag){
    const s=this.s,b=x=>Math.round(x/this.pip);
    if(!s.zr){s.zr=1;s.zh=h;s.zl=l;s.zd=dag;return;}
    if(s.zr>0){if(h>=s.zh){s.zh=h;s.zd=dag;}else if(s.zh-l>=at){this.plus(b(s.zh),s.zd,1);s.zr=-1;s.zl=l;s.zd=dag;}}
    else if(l<=s.zl){s.zl=l;s.zd=dag;}else if(h-s.zl>=at){this.plus(b(s.zl),s.zd,-1);s.zr=1;s.zh=h;s.zd=dag;}
  }
  // bezoek: de prijs raakt een niveau nadat hij er minstens 1 ATR vandaan was. kant 1 = steun (van boven), -1 = weerstand (van onder)
  bezoek(k,r,h,l,ts){
    const s=this.s;if(!s.at||s.nd<60)return;
    if(this.opBezoek)this.opBezoek(k,r,ts);
    const b={k,r,d:s.dag,g:.5*s.at,u:0};if(!this.beslis(b,h,l,true))s.open.push(b);
  }
  // D = draaide een halve ATR terug, B = brak een halve ATR door, O = beide in dezelfde balk, X = na tien dagen nog niet beslist
  beslis(b,h,l,eerst){
    const p=b.k*G*this.pip,br=b.r>0?l<=p-b.g:h>=p+b.g,te=b.r>0?h>=p+b.g:l<=p-b.g;
    const u=!eerst&&b.u>=MAX?'X':br?(te?'O':'B'):te&&!eerst?'D':'';
    if(u)this.bez.push([b.k,b.d,b.r,u]);return!!u;
  }
  // welke niveaus raakt de lopende balk voor het eerst sinds de prijs weg was?
  kijk(h,l){
    const s=this.s,uit=[],kl=Math.ceil(l/this.pip/G-E),kh=Math.floor(h/this.pip/G+E);
    if(!s.at)return uit;
    for(let k=s.st-1;k>=kl;k--)uit.push([k,1]);for(let k=s.we+1;k<=kh;k++)uit.push([k,-1]);return uit;
  }
  // wat is er bijzonder aan niveau k? sterk = vaak gedraaid, blok = vers en sterk orderblock (H4/D1) aan de goede kant
  aankomst(k,r){
    const q=this.sterkte(k),p=k*G*this.pip,b=this.blokken().filter(z=>z.kant===r&&!z.n&&z.s>=1&&p>=z.l&&p<=z.h).sort((x,y)=>y.s-x.s)[0]||null;
    return{sterk:q.z>=STERK&&q.n>=MINST?q:null,blok:b};
  }
  blokken(){
    const uit=[];for(const[tf,b]of[['H4',this.h4],['D1',this.d1]])for(const r of[0,1])for(const z of b.z[r])uit.push({tf,kant:r?-1:1,...z});return uit;
  }
  staat(){return{...this.s,h4:this.h4.staat(),d1:this.d1.staat()};}
  // groei sinds het vaste geheugen
  groei(){const v=this.vast||{draai:0,bez:0,dagen:0};return{s:this.staat(),draai:this.draai.slice(v.draai),bez:this.bez.slice(v.bez),dagen:this.dagen.slice(v.dagen)};}
  static van(j,groei){
    const g=new Geheugen(j.paar,groei?groei.s:j.s);
    const lijst=(q,f)=>{let d=0;q.p.forEach((p,i)=>f(Math.abs(p),d+=q.d[i],p>0?1:-1));};
    lijst(j.draai,(p,d,r)=>g.plus(p,d,r));lijst(j.oud,(p,d,r)=>g.oud.push([p,d,r]));
    for(const[k,t]of Object.entries(j.bez)){let d=12784;for(const[,x,y]of t.matchAll(/([0-9a-z]*)([A-H])/g)){const i='ABCDEFGH'.indexOf(y);d+=parseInt(x||'0',36);g.bez.push([+k,d,i<4?1:-1,'DBOX'[i%4]]);}}
    g.dagen=j.dagen.map(x=>[x[0],...x.slice(1).map(y=>y*g.pip/10)]);g.weken=j.weken.map(x=>[x[0],...x.slice(1).map(y=>y*g.pip/10)]);
    g.vast={draai:g.draai.length,bez:g.bez.length,dagen:g.dagen.length};g.basis=j.s.tot;
    if(groei){groei.draai.forEach(x=>g.plus(...x));g.bez.push(...groei.bez);g.dagen.push(...groei.dagen);}
    return g;
  }
  pak(){ // compact opslaan
    const lijst=q=>{const s=[...q].sort((a,b)=>a[1]-b[1]);let v=0;return{p:s.map(x=>x[0]*x[2]),d:s.map(x=>{const y=x[1]-v;v=x[1];return y;})};};
    const bez={},per=new Map;for(const b of this.bez){if(!per.has(b[0]))per.set(b[0],[]);per.get(b[0]).push(b);}
    for(const k of[...per.keys()].sort((a,b)=>a-b)){let v=12784;bez[k]=per.get(k).sort((a,b)=>a[1]-b[1]).map(b=>{const x=(b[1]-v).toString(36);v=b[1];return(x==='0'?'':x)+'ABCDEFGH'[(b[2]>0?0:4)+'DBOX'.indexOf(b[3])];}).join('');}
    const t=x=>Math.round(x/this.pip*10),r=q=>q.map(x=>[x[0],...x.slice(1).map(t)]);
    return{paar:this.paar,draai:lijst(this.draai),oud:lijst(this.oud),bez,dagen:r(this.dagen.slice(-520)),weken:r(this.weken),s:this.staat()};
  }
}

// Van MT5-kaarsen naar één rij balken vanaf 'tot': steeds de fijnste periode die er is. frames = {M5:[[t,o,h,l,c],...],...} in servertijd
function keten(frames,tot,nu){
  const F=Object.keys(DUUR).filter(f=>frames[f]&&frames[f].length),uit=[];let x=tot;
  for(let ronde=0;ronde<F.length;ronde++){
    let i=F.findIndex(f=>frames[f][0][0]<=x);if(i<0){i=F.length-1;if(i<0)break;x=frames[F[i]][0][0];}
    const f=F[i],d=DUUR[f],fijn=i?Math.min(...F.slice(0,i).map(q=>frames[q][0][0])):Infinity;
    for(const b of frames[f])if(b[0]>=x&&b[0]<fijn&&b[0]+d<=nu){uit.push([b[0],d,...b.slice(1,5)]);x=b[0]+d;}
    if(!i)break;if(x<fijn)x=fijn;
  }
  return uit;
}
// MT5-tekst van de EA. De EA schrijft UTC met de huidige verschuiving; de dagbalken vertellen hoe groot die is.
function leesKaarsen(tekst){
  const frames={},uit={};
  for(const r of tekst.split(/\r?\n/)){
    const[f,...x]=r.split(';'),v=x.slice(0,5).map(Number);
    if(!DUUR[f]||v.length<5||!v.every(Number.isFinite)||!(v[0]>0&&v[3]>0&&v[2]>=Math.max(v[1],v[4])&&v[3]<=Math.min(v[1],v[4])))continue;
    (frames[f]??=[]).push(v);
  }
  if(!frames.D1)return null;
  const tel={};frames.D1.forEach(b=>{const y=(DAG-b[0]%DAG)%DAG;tel[y]=(tel[y]||0)+1;});
  let v=+Object.entries(tel).sort((a,b)=>b[1]-a[1])[0][0];if(v>43200)v-=DAG;
  for(const f of Object.keys(frames))uit[f]=frames[f].map(b=>[b[0]+v,...b.slice(1)]).sort((a,b)=>a[0]-b[0]);
  return{frames:uit,verschuiving:v};
}
// Koersregels uit status.txt van de EA (elke 3 seconden nieuw). Alleen de koersen van deze paren gaan verder:
// rekening, saldo en posities staan in hetzelfde bestand en worden hier nooit gelezen of doorgegeven.
function leesKoersen(tekst,paren){
  const r=tekst.split(/\r?\n/),kop=r[0].split(';'),q={};if(kop[0]!=='2.0')return null;
  for(const x of r.slice(1)){
    const[s,p,b,a,c,,t]=x.split(';'),v=[b,a,c,t].map(Number);
    if(s==='Q'&&paren.includes(p)&&v.every(Number.isFinite)&&v[0]>0&&v[1]>=v[0]&&v[2]>=0&&v[2]<=8&&v[3]>0)q[p]=v; // [bied, laat, cijfers, tijd in UTC-seconden]
  }
  return{verbonden:kop[6]==='1',q};
}
// verwerkt een live koers in de lopende kaarsen. ts = servertijd van de koers
function tik(frames,prijs,ts){
  for(const f of Object.keys(frames)){
    const z=frames[f],b=z[z.length-1],t=Math.floor(ts/DUUR[f])*DUUR[f];if(!b||t<b[0])continue;
    if(t>b[0]){z.push([t,prijs,prijs,prijs,prijs]);z.shift();continue;}
    if(prijs>b[2])b[2]=prijs;if(prijs<b[3])b[3]=prijs;b[4]=prijs;
  }
}
// aankomst op een sterk niveau of vers, sterk orderblock in het logboek: één regel per niveau per aankomst. Geeft de nieuwe regels terug.
function noteer(log,g,k,r,t,dag,live){
  const{sterk,blok}=g.aankomst(k,r),paar=g.paar,zelfde=(x,s)=>x.soort===s&&x.paar===paar&&x.kant===r,nieuw=[];
  if(sterk&&!log.some(x=>zelfde(x,'niveau')&&Math.abs(x.k-k)<=4&&Math.abs(x.dag-dag)<=1))nieuw.push({soort:'niveau',n:sterk.n,gewoon:sterk.o});
  if(blok&&!log.some(x=>zelfde(x,'blok')&&x.l===blok.l&&x.h===blok.h))nieuw.push({soort:'blok',tf:blok.tf,l:blok.l,h:blok.h,s:blok.s,van:blok.d});
  for(const x of nieuw)log.push(Object.assign(x,{id:[paar,x.soort,k,r,dag].join('_'),paar,k,kant:r,t,dag,live,uit:null}));
  return nieuw;
}
// vult de uitkomst in zodra het geheugen die kent. Geeft het aantal nieuwe uitkomsten terug.
function uitslagen(log,g){
  let n=0;
  for(const e of log)if(!e.uit&&e.paar===g.paar)for(let i=g.bez.length-1;i>=0&&g.bez[i][1]>=e.dag-15;i--){const b=g.bez[i];if(b[0]===e.k&&b[2]===e.kant&&b[1]===e.dag){e.uit=b[3];n++;break;}}
  return n;
}
wereld.Kern={G,DAG,DUUR,STERK,MINST,pipVan,Blok,Geheugen,keten,leesKaarsen,leesKoersen,tik,noteer,uitslagen};
if(typeof module!=='undefined'&&module.exports)module.exports=wereld.Kern;
})(typeof window==='undefined'?globalThis:window);
