# A: wat doet een dagdoel van +0,5% met dagstop? a3.py : tabel per regel, met en zonder kosten
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
T=np.dtype([('r','u1'),('p','u1'),('d','u1'),('dir','i1'),('reden','u1'),('x','u1',3),('ti','<i8'),('tu','<i8'),('br','<f4'),('maat','<f4'),('sl','<f4')])
def dagen(x,k,ris,doel,stop,alle):
    g=(x['ti']-22*3600000)//86400000;R=(x['br']-k)/x['sl']*ris;uit=[]
    for d in alle:
        s=0
        for r in R[g==d]:
            s+=r
            if s>=doel-1e-9 or s<=-stop+1e-9: break
        uit.append(s)
    return np.array(uit)
rng=np.random.default_rng(1)
def slaag(u,n=4000): # beide fases binnen 63 handelsdagen (90 kalenderdagen), losse dagen geloot
    q=rng.choice(u,(n,63));ok=0;weg=0
    for r in q:
        s=0;f=10
        for i,v in enumerate(r):
            s+=v
            if s<=-10: weg+=1;break
            if s>=f:
                if f==5: ok+=1;break
                f=5;s=0
    return ok/n,weg/n
for b,mk,L in ((U+'uit/A/goud_kies.trades','XAU',((1,0,1,'stoot tegen 0.5/1',1320,420),(5,1,2,'terug naar VWAP 0.5/2',420,780),(0,0,4,'stoot mee 1/1',780,1260))),(U+'uit/A/nq_kies.trades','US100',((2,0,1,'terugval in trend 0.5/1',780,1260),(5,1,2,'terug naar VWAP 0.5/2',420,780)))):
    a=np.fromfile(b,T);mi=(a['ti']//60000)%1440;alle=np.unique((a['ti']-22*3600000)//86400000);alle=alle[-420:]
    for r,p,d,n,v,t in L:
        x=a[(a['r']==r)&(a['p']==p)&(a['d']==d)&((mi>=v)&(mi<t) if v<t else (mi>=v)|(mi<t))];x=x[np.argsort(x['ti'])]
        for kn,k in (('zonder kosten',0),('echte kosten',KOST[mk][0])):
            for doel,stop in ((.5,.5),(.5,1.),(.5,2.)):
                u=dagen(x,k,.25,doel,stop,alle);s,w=slaag(u);act=u!=0;print(f"{mk:5s} {n:24s} {kn:13s} doel +{doel}% stop -{stop}% | dag gehaald {np.mean(u>=.49):.0%} dagstop {np.mean(u<=-stop+.02):.0%} gemiddeld per dag {u.mean():+.3f}% per maand {u.mean()*21:+.1f}% | 90 dagen slaagt {s:.0%} weg {w:.0%}")
