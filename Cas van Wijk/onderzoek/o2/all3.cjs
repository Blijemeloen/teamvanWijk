const {ser}=require('./all2.cjs'),{evalS,fund}=require('./engS.cjs');
const evalAll=(St,o,tf='H1')=>evalS(ser(tf),St,o);const fmt=x=>Object.entries(x).map(([y,v])=>`${y} ${String(v.ok).padStart(2)}`).join(' ');const minOk=x=>Math.min(...Object.values(x).map(v=>v.ok));
const fundAll=(St,o,m=12,tf='H1')=>fund(ser(tf),St,o,m);
module.exports={evalAll,fmt,minOk,fundAll,ser};
