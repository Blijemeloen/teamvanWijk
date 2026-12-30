# Ronde 158 C: inzet van de hele rekening naar de drukte van de laatste L dagen. drukte.py keuze|controle <versies>  (TVW_DATA zoals in basis.py)
import sys
from drie import *
H1,H2=J<=2018,(J>=2019)&OUD
def schaduw():
    """drie schaduwreeksen met vaste inzet: munten, goud, zwak slot, en alles samen"""
    nul=dict(krediet=1.9);alles=E(T,.0058,slot=SL());goudlos=E({n:[]for n in T},.0058);samen=E({n:[]for n in T},.0058,slot=SL())
    return dict(munt=E(T,.0058)-goudlos,goud=goudlos,slot=samen-goudlos,alles=alles)
def factor(r,L,lo,hi,jaar=365):
    """gewone drukte van het afgelopen jaar gedeeld door de drukte van de laatste L dagen, alleen met dagen tot en met gisteren"""
    u=np.ones(len(r));c=np.r_[0,np.cumsum(r*r)]
    for i in range(L,len(r)):
        nu=(c[i]-c[i-L])/L;a=max(0,i-jaar);ver=(c[i]-c[a])/(i-a);u[i]=np.clip((ver/nu)**.5 if nu>0 else hi,lo,hi)
    return u
def maat(v,W):
    if v=='nu':return None
    L,lo,hi,los=dict(V1=(20,.5,1.5,0),V2=(60,.5,1.5,0),V3=(20,.25,1.,0),V4=(60,.25,1.,0),V5=(20,.5,1.5,1),V6=(60,.5,1.5,1))[v]
    return tuple(factor(W[k],L,lo,hi)for k in('munt','goud','slot'))if los else(factor(W['alles'],L,lo,hi),)*3
def meet(a):
    v,W,m=a;M=maat(v,W);x,_=bijval(T,f=lambda r:E(T,r,slot=SL(),maat=M)[m]);e=E(T,x,slot=SL(),maat=M);j={y:100*(np.prod(1+e[J==y])-1)for y in np.unique(J[m])}
    s=f'{v:3} risico {100*x:.2f}% bij 30% val: {Q.maand(e[m]):.2f}%/mnd Sharpe {sharpe(e[m]):.2f}'
    if m[0]:s+=f' | 2016-18 {Q.maand(e[H1]):.2f} ({sharpe(e[H1]):.2f}) 2019-21 {Q.maand(e[H2]):.2f} ({sharpe(e[H2]):.2f})'
    return s+' | '+' '.join(f'{k%100}:{x:+.0f}'for k,x in j.items())+('' if M is None else f' | factor gemiddeld {np.mean([q[m].mean()for q in M]):.2f}')
if __name__=='__main__':
    W=schaduw();m=OUD if sys.argv[1]=='keuze'else ~OUD;V=sys.argv[2:]or['nu','V1','V2','V3','V4','V5','V6']
    with PP(4)as p:
        for x in p.map(meet,[(v,W,m)for v in V]):print(x,flush=True)
