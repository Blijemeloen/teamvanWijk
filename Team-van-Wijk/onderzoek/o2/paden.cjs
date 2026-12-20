// Paden voor het onderzoek. Standaard relatief aan deze map; overschrijfbaar met omgevingsvariabelen.
// TVW_DATA: extra data (av, etf, bin, fz_XAU_1h_data.csv). TVW_MT5: map met de MT5-exports (marktdata-mt5).
const fs=require('fs'),path=require('path');
const DATA=(process.env.TVW_DATA||path.join(__dirname,'..','data'))+path.sep;
const MT5=(process.env.TVW_MT5||path.join(__dirname,'..','..','marktdata-mt5'))+path.sep;
// MT5-bestandsnaam zoeken op voorvoegsel, bv. mt5File('XAUUSD__H1_') of mt5File('BTCUSD_M15_')
function mt5File(prefix){const f=fs.readdirSync(MT5).find(n=>n.startsWith(prefix)&&n.endsWith('.csv'));if(!f)throw new Error('MT5-bestand ontbreekt: '+MT5+prefix+'*.csv');return MT5+f}
module.exports={DATA,MT5,mt5File};
