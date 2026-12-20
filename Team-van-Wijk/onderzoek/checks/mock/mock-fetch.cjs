// Alleen voor tests: vervang de FTMO/ForexFactory-kalender door een rustige week (geen hoog-impactnieuws).
const real=globalThis.fetch;
globalThis.fetch=async(url,opt)=>{
  if(String(url).includes('faireconomy')){const now=Date.now();
    const body=JSON.stringify([{title:'Testbericht',country:'JPY',date:new Date(now-5*864e5).toISOString(),impact:'Low',forecast:'',previous:''}]);
    return new Response(body,{status:200,headers:{'content-type':'application/json'}});}
  return real(url,opt);
};
