# Ronde 150, gedeeld: laadt rekening.py (ronde 149) een keer en bewaart de onderdelen. Omgeving: TVW_DATA = map met h4/ h1/ m15/ (koersen), sweep (programma), fund/ vol/ npz/ (zie rente.py, volume.py, zwakslot.py) en cache/
import sys,os,pickle,numpy as np
S=os.environ['TVW_DATA'].rstrip('/')+'/';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_a=sys.argv;sys.argv=['x',S+'h4',S+'h1',S+'sweep',S+'m15'];import rekening as Q;sys.argv=_a
from maten import *
O,K,J,DAG,D0=Q.O,Q.K,Q.J,Q.DAG,Q.D0;OUD=J<=2021
def bewaard(naam,f):
    p=f'{S}cache/{naam}.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))
    x=f();pickle.dump(x,open(f'{p}.{os.getpid()}','wb'));os.replace(f'{p}.{os.getpid()}',p);return x
X,_L=bewaard('delen',lambda:(Q.delen(),dict(Q.LOS)));Q.LOS.update(_L)
def sweeps(rente=0.,k=1.,be=2,opt=()):return{n:sorted((*x,1.)for v in range(6)for x in O.trades(n,sp,gl,nt*rente,v,be,opt,k))for n,sp,gl,nt in O.M}
T0=bewaard('kaal',sweeps) # alle sweeps met break-even, zonder rente
def rente(T,lang=.2007,kort=.2007):
    """rente per jaar op de waarde van de trade, koop en verkoop apart (min = krijgen)"""
    u={}
    for n in T:
        L=[]
        for q in T[n]:nachten=int(q[1]-14400)//86400-int(q[0]-14400)//86400;L.append((*q[:5],q[5]-nachten*(lang if q[2]>0 else kort)/365*q[3]/q[4],*q[6:]))
        u[n]=L
    return u
def goud(nacht):
    """goud met een andere rente per nacht (gewoon 1,7 bp)"""
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()):return dict(goud_uur=Q.recht(K.uurtrend('GOUD',48,4,2/.875,1.2e-4,3e-5,nacht)),goud_dag=Q.recht(K.dagmand(['GOUD'],False,1e-4,nacht,0)))
E=lambda T,ris=.0049,X_=None,**w:Q.echt(T,X_ or X,X,ris,**{'krediet':1.9,**w})[0]
def bijval(T,v=.30,X_=None,f=None,**w):
    """inzet waarbij de diepste val precies v is (zoeken van onderaf) en de dagen van die rekening"""
    f=f or(lambda r:E(T,r,X_,**w));a,b=.001,.02
    for _ in range(14):
        c=(a+b)/2
        if -val(f(c))>v:b=c
        else:a=c
    return a,f(a)
