// Alleen voor tests: vervang de FTMO/ForexFactory-kalender door een rustige week (geen hoog-impactnieuws).
// Bestaat het bestand agenda-uit in APPDATA, dan geeft de site een storing.
const real=globalThis.fetch,uit=require('path').join(process.env.APPDATA||'.','agenda-uit');
globalThis.fetch=async(url,opt)=>{
  if(String(url).includes('faireconomy')){const now=Date.now();if(require('fs').existsSync(uit))return new Response('stuk',{status:503});
    const body=JSON.stringify([{title:'Testbericht',country:'JPY',date:new Date(now-2*864e5).toISOString(),impact:'Low',forecast:'',previous:''}]);
    return new Response(body,{status:200,headers:{'content-type':'application/json'}});}
  // Meldingendienst van een telefoon: bewaar wat er verstuurd wordt, zodat de test het met de sleutel van de telefoon kan openen.
  if(String(url).startsWith('https://fcm.googleapis.com/')){require('fs').appendFileSync(require('path').join(process.env.APPDATA,'push.txt'),JSON.stringify({url:String(url),kop:opt.headers,data:Buffer.from(opt.body).toString('base64url')})+'\n');return new Response(null,{status:String(url).endsWith('weg')?410:201});}
  return real(url,opt);
};
