// Stand van de echte EA-code tegenover de live stand van het kantoor, duizenden momenten over een paar maanden ticks.
// node stand.cjs <werkmap van proef.cjs> <M5.bar> <tickmap> [van] [tot]. Draai eerst proef.cjs: die bouwt de EA en m15.bar.
const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),P=path.join(__dirname,'../../../kantoor/Programma/'),L=require(P+'orb-live.cjs'),O=require(P+'orb-motor.cjs');
const [werk,bar,ticks,van='2023-03',tot='2023-05']=process.argv.slice(2),MIN=6e4,M15=O.M15;
const b=fs.readFileSync(werk+'/m15.bar'),F=new Float64Array(b.buffer,b.byteOffset,b.length/8),K=[];for(let i=0;i<F.length;i+=7)K.push({t:F[i],o:F[i+1],h:F[i+2],l:F[i+3],c:F[i+4],v:F[i+5]});
const draai=(naam,extra)=>new Promise((ok,nee)=>{const m=werk+'/stand-'+naam;fs.rmSync(m,{recursive:true,force:true});fs.mkdirSync(m+'/TvW/orb',{recursive:true});const k=spawn(werk+'/sim',[bar,ticks,m,van,tot,...Object.entries({AlleenMeekijken:0,DemoRekening:5001,RisicoPct:.25,Doel:3,saldo:1e5,...extra}).map(x=>x.join('='))],{env:{...process.env,STANDELK:20,STANDLOG:m+'/standen.txt'},stdio:'ignore'});
 k.on('close',c=>c?nee(Error(naam+' code '+c)):ok(fs.readFileSync(m+'/standen.txt','utf8').trim().split('\n')))});
(async()=>{const S=[['gewoon',{}],['meekijken',{AlleenMeekijken:1}],['tweede',{TweedeInstap:1,Doel:0}],['klein',{saldo:300}]];let mis=0;
 await Promise.all(S.map(async([naam,extra])=>{const R=await draai(naam,extra),telt={};let n=0,j=0,fout=[],range=0,trades=0;
  for(const regel of R){const d=JSON.parse(regel),nu=d.tijd*1000,ea=L.leesEa(regel,nu);if(!ea||!ea.vers){fout.push('niet leesbaar '+regel.slice(0,80));continue}
   while(j<K.length&&K[j].t<=nu)j++;const g=Math.floor(nu/MIN)*MIN,k=K.slice(Math.max(0,j-150),j);if(k.length<60)continue;
   const w=L.live({nu,K:k,geschreven:g,q:{bid:ea.bid,ask:ea.ask,time:nu,digits:3,contract:100},ea,rekening:null,instelling:{doel:{soort:'rr',waarde:1},risicoPct:.25}}),los=L.gesloten(k,g);n++;
   if(w.verschil.length)fout.push(new Date(nu).toISOString()+' '+w.verschil.join(' '));
   for(const e of ea.sessies){const id=Object.keys(L.CODE).find(i=>L.CODE[i]===e.code),u=w.sessies.find(x=>x.id===id),z=L.sessie(id,los,nu,e);telt[e.status]=(telt[e.status]||0)+1;
    if(u.bron!=='ea')fout.push('andere dag '+id+' '+new Date(nu).toISOString());if(z.hoog!=null)range++;
    // Tot een minuut na het sluiten van een candle mag het kantoor achterlopen; daarna moet de status kloppen.
    const net=(nu-e.open)%M15<70000,k=z.status,mag=e.status===k||k==='BREAKOUT BEVESTIGD'&&['TRADE GEOPEND','TRADE GESLOTEN','TRADE AFGEWEZEN'].includes(e.status)||k==='SESSIE AFGEROND'&&['TRADE GEOPEND'].includes(e.status)||extra.TweedeInstap&&k==='BREAKOUT BEVESTIGD'&&e.status==='WACHTEN OP BREAKOUT';
    if(!mag&&!net)fout.push(new Date(nu).toISOString()+' '+id+' EA '+e.status+' kantoor '+k);
    if(e.instap>0){trades++;if(!(u.trade&&Math.sign(e.instap-e.stop)===e.richting&&(e.lots>0&&e.lots<=1||e.reden)))fout.push('trade '+JSON.stringify(e))}}}
  mis+=fout.length;console.log((fout.length?'FOUT ':'goed ')+naam+':',n,'standen,',range,'ranges gelijk,',trades,'keer een trade in beeld ·',JSON.stringify(telt));for(const f of fout.slice(0,6))console.log('   ',f);if(fout.length>6)console.log('    en nog',fout.length-6)}));
 process.exit(mis?1:0)})();
