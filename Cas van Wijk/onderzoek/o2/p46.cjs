// Achterafdiagnose van p43, uitsluitend voor onderzoek.
const {execFileSync}=require('node:child_process');
const script=require.resolve('./p43.cjs');
for(const direction of [0,1,-1]){
 console.log('impuls',direction);
 execFileSync(process.execPath,[script,String(direction)],{stdio:'inherit'});
}
