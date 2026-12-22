// Alleen voor tests: vervang de FTMO/ForexFactory-kalender door een rustige week (geen hoog-impactnieuws).
// Bestaat het bestand agenda-uit in APPDATA, dan geeft de site een storing.
const real=globalThis.fetch,uit=require('path').join(process.env.APPDATA||'.','agenda-uit');
globalThis.fetch=async(url,opt)=>{
  if(String(url).includes('faireconomy')){const now=Date.now();if(require('fs').existsSync(uit))return new Response('stuk',{status:503});
    const body=JSON.stringify([{title:'Testbericht',country:'JPY',date:new Date(now-2*864e5).toISOString(),impact:'Low',forecast:'',previous:''}]);
    return new Response(body,{status:200,headers:{'content-type':'application/json'}});}
  return real(url,opt);
};
