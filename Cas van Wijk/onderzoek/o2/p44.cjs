// Controleer hoofdstuk 7 zonder een dagserie of een andere broker te substitueren.
const fs=require('node:fs'),path=require('node:path');
const {MT5}=require('./paden.cjs');
const symbols={US500:['US500','SPX500','SP500'],US100:['US100','NAS100','USTEC'],GER40:['GER40','DE40','DAX40'],EURUSD:['EURUSD'],USDJPY:['USDJPY']};
const names=fs.readdirSync(MT5);
for(const [name,aliases] of Object.entries(symbols)){
  for(const tf of ['H1','M15']){
    const pattern=new RegExp('^('+aliases.join('|')+')[^_]*_+'+tf+'_.*[.]csv$','i');
    const files=names.filter(f=>pattern.test(f));
    if(files.length!==1){console.log(name,tf,files.length?'meerdere bestanden':'ontbreekt');continue}
    const rows=fs.readFileSync(path.join(MT5,files[0]),'utf8').trim().split(/\r?\n/);
    const hdr=rows.shift().replace(/^\uFEFF/,'').split('\t');
    if(hdr[8]!=='<SPREAD>')throw Error('spread ontbreekt bij '+files[0]);
    let prev=-Infinity,bad=0;
    const years={};
    for(const row of rows){
      const [date,time,...q]=row.split('\t');
      const t=Date.parse(date.replaceAll('.','-')+'T'+time+'Z');
      const [o,h,l,c,,,s]=q.map(Number);
      if(!Number.isFinite(t)||t<=prev||t%(tf==='H1'?3600000:900000)||!(h>=Math.max(o,c)&&l<=Math.min(o,c)&&l>0)||!Number.isFinite(s)||s<0||!q[6]?.trim())bad++;
      prev=t;
      const y=Number(date.slice(0,4));if(y>=2023)years[y]=(years[y]||0)+1;
    }
    console.log(name,tf,years,'fouten',bad,'controleer kostenspecificatie voor gebruik');
  }
}
