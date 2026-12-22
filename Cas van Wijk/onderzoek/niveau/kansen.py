# Ronde 100: eerlijke kansen voor het programma forex-geheugen, alle tien paren. python3 -I -B niveau/kansen.py <uit> <npz> <doel/kansen.js>
# Kans dat de prijs na aankomst eerst een halve ATR terugdraait (twijfel telt voor de helft), en resultaat van een 1:1-trade op terugdraaien na gewone kosten.
import sys,os,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import analyse as Q
D=Q.laad(sys.argv[1],sys.argv[2],Q.A+Q.Z);y=(D['y50']+D['z50'])/2;ok=~np.isnan(y);z=(D['n']-D['omg'])/np.sqrt(np.maximum(D['omg'],.5))
sterk=(z>=2.5)&(D['n']>=5);blok=(D['ob4']>=1)|(D['obd']>=1);G={'gewoon':~sterk&~blok&(D['k20']%10!=0),'sterk':sterk,'rond':D['k20']%10==0,'blok':blok,'sterk en blok':sterk&blok}
P={'2005-2022':D['jaar']<=2022,'2023-2026':D['jaar']>2022};uit={}
for g,m in G.items():
    uit[g]={}
    for p,j in P.items():
        k=m&j&ok;a,se,n=Q.kans(y,D['week'],k);r=2*y[k]-1-D['kost'][k]/.5;v,t=(0,0) if g=='gewoon' else Q.verschil(y,D['week'],k,G['gewoon']&j&ok)
        uit[g][p]=[round(100*a,1),round(100*se,1),int(n),round(100*r.mean(),1)];print(f'{g:14} {p} draait {100*a:.1f}% ±{100*se:.1f} n {n} | verschil met gewoon {100*v:+.1f} t {t:.1f} | trade op terugdraaien na gewone kosten {100*r.mean():+.1f}% van de inzet')
open(sys.argv[3],'w').write('window.KANSEN='+json.dumps(uit)+';\n')
