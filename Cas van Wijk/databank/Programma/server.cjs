'use strict';
// Databank: lokaal programma. Haalt openbare cijfers op, bewaart ze op deze computer en laat je erin zoeken. Plaatst geen orders en stuurt niets van jou naar internet.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),K=require('./kern.cjs'),L=require('./lezers.cjs'),{BRONNEN,AGENDA,REEKSEN}=require('./bronnen.cjs');
const poort=+process.env.DATABANK_POORT||18775,wortel=path.join(__dirname,'..'),op=new K.Opslag(process.env.DATABANK_MAP||path.join(wortel,'gegevens'));
const overzichtPad=process.env.DATABANK_MAP?path.join(process.env.DATABANK_MAP,'OVERZICHT.md'):path.join(wortel,'OVERZICHT.md');
let bezig=null,uitslag=null;
const alle=()=>[...REEKSEN,...op.eigen().map(e=>({id:e.id,naam:e.naam,thema:'Eigen bestanden',eenheid:'',uitleg:'Zelf neergezet in de map gegevens\\eigen.',getest:'',bron:'eigen bestand',site:'',na:0}))];
function lijst(){const s=op.stand();return alle().map(r=>{const R=op.lees(r.id),P=K.laatste(R),n=P.length,l=P[n-1],v=P[n-2];return{id:r.id,naam:r.naam,thema:r.thema,eenheid:r.eenheid,uitleg:r.uitleg,getest:r.getest,bron:r.bron,site:r.site,na:r.na,rust:r.rust||1e9,aantal:n,vanaf:n?P[0][0]:null,datum:l?.[0]??null,waarde:l?.[1]??null,vorige:v?.[1]??null,herzien:R.length-n,...s[r.id]};});}
function koersen(){const uit=[];for(const m of['marktdata-mt5','marktdata-extern']){let F=[];try{F=fs.readdirSync(path.join(wortel,'..',m));}catch{}for(const f of F.filter(x=>x.endsWith('.csv'))){const p=path.join(wortel,'..',m,f),n=fs.statSync(p).size,h=fs.openSync(p,'r'),a=Buffer.alloc(Math.min(400,n)),b=Buffer.alloc(Math.min(300,n));fs.readSync(h,a,0,a.length,0);fs.readSync(h,b,0,b.length,n-b.length);fs.closeSync(h);
  const d=x=>/^(\d{4})\.(\d\d)\.(\d\d)/.exec(x||'')?.slice(1,4).join('-')??'',[markt,tijd]=f.replace(/_{2,}/g,'_').split('_');uit.push({markt:markt.replace('+',''),tijd,bestand:`${m}/${f}`,van:d(a.toString('latin1').split('\n')[1]),tot:d(b.toString('latin1').trim().split('\n').pop()),mb:Math.round(n/1e5)/10});}}return uit;}
function start(){if(bezig)return;bezig={klaar:0,totaal:BRONNEN.length+1,nu:''};K.bijwerken({op,bronnen:BRONNEN,agenda:AGENDA,meld:(k,t,n,f)=>{bezig={klaar:k,totaal:t,nu:n};console.log(`${k}/${t} ${n}${f?' - NIET GELUKT: '+f:''}`);}}).then(u=>{uitslag={...u,tijd:Date.now()};fs.writeFileSync(overzichtPad,K.overzicht(op,REEKSEN,AGENDA));}).catch(e=>{uitslag={fout:1,goed:0,erbij:0,herzien:0,fouten:[String(e.message||e)],tijd:Date.now()};}).finally(()=>{bezig=null;});}
if(process.argv.includes('--bijwerken')){start();const t=setInterval(()=>{if(!bezig){clearInterval(t);console.log(JSON.stringify(uitslag,null,1));process.exitCode=uitslag.goed?0:1;}},200);}
else{
const server=http.createServer((q,a)=>{
  const stuur=(code,type,t,extra={})=>{a.writeHead(code,{'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:",...extra});a.end(t);},json=(o,c=200)=>stuur(c,'application/json',JSON.stringify(o));
  try{
    if(!['127.0.0.1:'+poort,'localhost:'+poort].includes(q.headers.host))return stuur(403,'text/plain','niet toegestaan');
    const u=new URL(q.url,'http://127.0.0.1'),p=u.pathname,csv=(naam,t)=>stuur(200,'text/csv',t,{'Content-Disposition':`attachment; filename="${naam}.csv"`});
    if(q.method==='POST'&&p==='/api/bijwerken'){if(q.headers['x-databank']!=='1')return stuur(403,'text/plain','niet toegestaan');start();return json({ok:true});}
    if(q.method!=='GET')return stuur(405,'text/plain','alleen lezen');
    if(p==='/')return stuur(200,'text/html',fs.readFileSync(path.join(__dirname,'index.html')));
    if(p==='/pagina.js')return stuur(200,'text/javascript',fs.readFileSync(path.join(__dirname,'pagina.js')));
    if(p==='/api/lijst')return json({reeksen:lijst(),koersen:koersen(),bezig,uitslag});
    if(p==='/api/stand')return json({bezig,uitslag});
    if(p==='/api/agenda')return json(op.agenda());
    const id=u.searchParams.get('id')||'',r=alle().find(x=>x.id===id);
    if(p==='/api/reeks')return r?json({punten:K.laatste(op.lees(id))}):stuur(404,'text/plain','onbekende reeks');
    if(p==='/reeks.csv')return r?csv(id,K.naarTekst(op.lees(id))):stuur(404,'text/plain','onbekende reeks');
    if(p==='/api/dag'){const d=u.searchParams.get('d')||'';if(!L.geldig(d))return stuur(400,'text/plain','geen geldige datum');return json(Object.fromEntries(alle().map(x=>[x.id,K.opDag(op.lees(x.id),d,x.na)])));}
    if(p==='/alles.csv'){const van=u.searchParams.get('van')||'2016-01-01';if(!L.geldig(van))return stuur(400,'text/plain','geen geldige datum');const X=alle().map(x=>({x,R:op.lees(x.id)})).filter(y=>y.R.length),tot=L.dag(Date.now()),regels=['dag,'+X.map(y=>y.x.id).join(',')];
      const H=X.map(({x,R})=>{const M=new Map();let vd=null;for(const r of R){const k=r[0]===vd?(r[2]>K.plus(r[0],x.na)?r[2]:K.plus(r[0],x.na)):K.plus(r[0],x.na);vd=r[0];if(!M.has(k))M.set(k,[]);M.get(k).push(r);}return M;}),nu=X.map(()=>null);
      const eerste=X.map((y,i)=>[...H[i].keys()].sort()[0]).sort()[0];for(let d=eerste<van?eerste:van;d<=tot;d=K.plus(d,1)){H.forEach((M,i)=>{for(const r of M.get(d)||[])if(!nu[i]||r[0]>=nu[i][0])nu[i]=r;});if(d>=van)regels.push(d+','+nu.map(r=>r?r[1]:'').join(','));}
      return csv('databank-alles-per-dag',regels.join('\n')+'\n');}
    stuur(404,'text/plain','niet gevonden');
  }catch(e){console.error(e);stuur(500,'text/plain','er ging iets mis');}
});
server.on('error',e=>{console.error(e.code==='EADDRINUSE'?'De databank draait al: open http://127.0.0.1:'+poort:e.message);process.exit(1);});
server.listen(poort,'127.0.0.1',()=>{const url='http://127.0.0.1:'+poort;console.log('Databank draait op '+url);if(process.argv.includes('--open')&&process.platform==='win32')spawn('cmd',['/c','start','',url],{detached:true,stdio:'ignore'}).unref();});
}
