# Ronde 150 C1: ether tegen bitcoin als derde winstbron. derde.py <map h4> <map h1> <sweep-programma> <map m15> <map volume> <werkmap> [controle]
# Twee trades: kosten en rente van allebei. Volume (ETHBTC.npy): volume.py. Werkmap: met lege mappen h1/ en h4/. C2 staat in zwakslot.py
import sys,os,io,contextlib,numpy as np
H4,H1,PROG,M15,VOL,WERK=sys.argv[1:7];CON='controle'in sys.argv;sys.argv=['x',H4,H1,PROG];import omvang as O
sys.argv=['x',H1,M15,PROG,H4,'/dev/null'];import blokken as K
import munten as MU
from maten import *
J,D0,N=O.J,O.D0,len(O.DAG);SP,GL,NT=13e-4,4e-4,11e-4 # spread van beide munten samen, glijden per kant, rente per nacht op beide kanten
def grover(a,sec):k=a[:,0]//sec;i=np.flatnonzero(np.r_[True,np.diff(k)>0]);e=np.r_[i[1:],len(a)]-1;return np.c_[k[i]*sec,a[i,1],np.maximum.reduceat(a[:,2],i),np.minimum.reduceat(a[:,3],i),a[e,4]]
def recht(x):
    d0,r=x;u=np.zeros(N)
    for i in range(max(0,D0-d0),min(len(r),D0+N-d0)):u[d0+i-D0]=r[i]
    return u
def paar(nacht=NT):
    h=np.load(f'{VOL}/ETHBTC.npy')[:,:5];h.astype('<f8').tofile(f'{WERK}/h1/ETHBTC.bin');grover(h,14400).astype('<f8').tofile(f'{WERK}/h4/ETHBTC.bin');U={}
    b=[O.koers(n)[0]for n in('ETH','BTC')];O.H1=K.H1=f'{WERK}/h1'
    T=[q for v in range(6)for q in O.trades('ETHBTC',SP,GL,nacht,v,2,(),1.,20,f'{WERK}/h4')];U['sweep 4 uur, break-even +1']=O.robot(T,*O.koers('ETHBTC'),2,(SP,GL))
    with contextlib.redirect_stdout(io.StringIO()):U['uurtrend, beide kanten']=sum(recht(K.uurtrend('ETHBTC',96,3,2/.9,SP,GL,nacht,d))for d in(1,-1))
    C=(b[0]/b[1])[:,None];kst=np.where(O.DAG<17532,2,1)*(SP/2+GL);U['dagmand, beide kanten']=100*MU.mand(['ETHBTC'],C,np.ones(C.shape),MU.standen(C,True),1,kst,nacht,['ETHBTC'],drempel=.002)[0]
    O.H1=K.H1=H1;return U
if __name__=='__main__':
    for lab,nt in(('20% rente per jaar op beide kanten',NT),('zonder rente',0.)):
        print('ether tegen bitcoin,',lab)
        U=paar(nt);o=(J>=2018)&(J<=2021);U['alle drie even zwaar']=sum(r/r[o].std()for r in U.values())
        for n,r in U.items():
            z=(J>=2018)&(J<=2021);y=(J>=2017)&(J<=2021)&(O.DAG>=17361)
            print(f'  {n:28} Sharpe 2018-2021 {sharpe(r[z]):.2f} | vanaf half 2017 {sharpe(r[y]):.2f} |',' '.join(f'{q%100}:{r[J==q].sum():+.0f}'for q in range(2017,2022)),('| CONTROLE 2022-2026 '+f'{sharpe(r[J>2021]):.2f} '+' '.join(f'{q%100}:{r[J==q].sum():+.0f}'for q in range(2022,2027)))if CON else'')
