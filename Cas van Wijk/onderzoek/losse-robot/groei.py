# Ronde 155 C: wat levert het groeiplan van FTMO op bij Funded houden? groei.py <map> <naam> [winsteis in %, 10]
# Leest <map>/<naam>-<klok>-<jaar>.txt: uitkomsten van sim met funded=, dagstand=1 en wissel=4 startsaldo=10000.
# Regels van ftmo.com (gelezen 29 december 2026): minstens 4 maanden sinds de start of de vorige stap, in die 4 maanden 10% nettowinst en 2 afgeronde uitbetalingen, saldo boven de start. Aanvragen kan alleen bij een uitbetaling. Dan 25% van de eerste grootte erbij en 90% in plaats van 80% van de winst.
# De 3% die blijft staan gaat na de verdeling mee naar de nieuwe rekening: de eerste keer krijg je daarom 0,6% van de start minder, dat krijg je bij het stoppen terug.
import sys,re,glob,numpy as np
S=sys.argv[1].rstrip('/')+'/';n=sys.argv[2];eis=float(sys.argv[3]) if len(sys.argv)>3 else 10
R={}
for f in glob.glob(S+n+'-*.txt'):
    m=re.match(r'.*-(\d+)-(\d+)\.txt',f);k,j=int(m[1]),int(m[2]);G={};U={}
    for l in open(f):
        p=l.strip().split(';')
        if p[0]=='G':G[p[2]]=np.array([float(x) for x in p[3:]])
        if p[0]=='U':U[p[2]]=[(int(x.split(':')[0]),float(x.split(':')[1])) for x in p[3:] if x]
    for q in G:R[(j,k,q)]=(G[q],U[q])
def reken(g,u,vier=122):
    n=len(g);uit=np.zeros(n+1)
    for d,x in u:uit[min(d,n)]+=x
    cu=np.cumsum(uit)[:n];aant=np.zeros(n+1)
    for d,x in u:aant[min(d,n)]+=1
    ca=np.cumsum(aant)[:n];groot=1.;deel=.8;vanaf=0;geld=gewoon=0;stap=[]
    for d in range(n):
        if uit[d]>0:geld+=uit[d]*deel*groot;gewoon+=uit[d]*.8
        if d-vanaf>=vier:
            a=d-vier;winst=g[d]-g[a]+cu[d]-cu[a]
            if uit[d]>0 and winst>=eis and ca[d-1]-ca[a]>=2 and g[d]>=100:groot+=.25;deel=.9;vanaf=d;stap.append(d)
    return gewoon,geld,stap,groot
J=sorted({k[0] for k in R});print('jaar  starts | uitbetaald zonder groeiplan, met groeiplan (dollar op 10.000) | minstens 1 stap, 2 stappen | dag van de eerste stap')
T=[]
for j in J:
    x=[reken(*R[k]) for k in sorted(R) if k[0]==j];T.append(x)
    d=[y[2][0] for y in x if y[2]]
    print(j,f'{len(x):5} | {100*np.mean([y[0] for y in x]):6.0f} {100*np.mean([y[1] for y in x]):6.0f} | {100*np.mean([len(y[2])>0 for y in x]):4.0f}% {100*np.mean([len(y[2])>1 for y in x]):4.0f}% | {np.median(d) if d else 0:.0f} | eind {np.mean([y[3] for y in x]):.2f}x')
for lab,s in (('oud',[x for j,x in zip(J,T) if j<2023]),('nieuw',[x for j,x in zip(J,T) if j>2022])):
    if s:print(lab,f'gemiddeld per jaar {100*np.mean([np.mean([y[0] for y in x]) for x in s]):.0f} -> {100*np.mean([np.mean([y[1] for y in x]) for x in s]):.0f} dollar, stap {100*np.mean([np.mean([len(y[2])>0 for y in x]) for x in s]):.0f}%')
