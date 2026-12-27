# Ronde 149 C: bouwstenen samen op een rekening. samen.py <blokken.npz> <munten.npz> [ook]
# Evenveel schommeling per onderdeel (gemeten op 2016-2021), inzet zo dat de diepste val op 2016-2021 25% is, daarna de controle op 2022-2026 met dezelfde inzet.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from maten import *
D0,D1=16801,20789 # 1 januari 2016 tot en met 1 december 2026 (laatste dag van het archief is 30 november)
def laad(b,m):
    b,m=np.load(b),np.load(m);X={}
    for k in b.files:
        if k.endswith('_r'):
            r=b[k];d=int(b[k[:-2]+'_d0']);z=np.zeros(D1-D0);a,e=max(d,D0),min(d+len(r),D1);z[a-D0:e-D0]=r[a-d:e-d];X[k[:-2]]=z*(.01 if('uur'in k or'sweep'in k)else 1)
    d=int(m['dag'][0])
    for k in m.files:
        if k!='dag':r=m[k][0];z=np.zeros(D1-D0);e=min(d+len(r),D1);z[:e-D0]=r[D0-d:e-d];X[k]=z
    return X
DAG=np.arange(D0,D1);J=jaren(DAG);OUD=J<=2021
def schaal(r,val25):
    a,b=0.,50.
    for _ in range(50):
        c=(a+b)/2
        if (c*r).min()<=-1 or -val(c*r)>val25:b=c
        else:a=c
    return a
def meng(X,L):return np.mean([X[n]/X[n][OUD].std()for n in L],axis=0)
def maand(r):return 100*(np.prod(1+r)**(365.25/12/len(r))-1)
def laat(naam,r,s):
    q=s*r;p={y:100*(np.prod(1+q[J==y])-1)for y in range(2016,2027)}
    print(f'{naam:30} oud {maand(q[OUD]):.1f}%/mnd val {100*val(q[OUD]):.0f}% Sharpe {sharpe(q[OUD]):.2f} | nieuw {maand(q[~OUD]):.1f}%/mnd val {100*val(q[~OUD]):.0f}% Sharpe {sharpe(q[~OUD]):.2f} |',' '.join(f'{y%100}:{v:+.0f}'for y,v in p.items()))
C1=['btc_uur','eth_uur','sweep_h4','mt5_koop_top10','mt5_koop_top20','mt5_koop_btceth','mt5_beide_top10','mt5_beide_top20','mt5_beide_btceth'];C2=['btc_uur','eth_uur','sweep_h4','mt5_beide_btceth']
if __name__=='__main__':
    X=laad(*sys.argv[1:3])
    for n,L in(('C1 alles',C1),('C2 eenvoudig',C2)):r=meng(X,L);laat(n,r,schaal(r[OUD],.25))
    if len(sys.argv)>3:
        for n in X:
            if X[n][OUD].std()>0:laat('  '+n,X[n],schaal(X[n][OUD],.25))
