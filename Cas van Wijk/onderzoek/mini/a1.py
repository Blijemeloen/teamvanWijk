# A: uitslag mini-scalps. a1.py <bestand.trades> <markt> [alles]
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
T=np.dtype([('r','u1'),('p','u1'),('d','u1'),('dir','i1'),('reden','u1'),('x','u1',3),('ti','<i8'),('tu','<i8'),('br','<f4'),('maat','<f4'),('sl','<f4')])
NM=['stoot mee','stoot tegen','terugval in trend','uitbraak','mislukte uitbraak','terug naar VWAP','tikdruk mee','tikdruk tegen'];DN=['0.5/0.5','0.5/1','0.5/2','1/0.5','1/1','2/1'];SS={'hele dag':(0,1440),'Azie':(1320,420),'Londen':(420,780),'New York':(780,1260)}
a=np.fromfile(sys.argv[1],T);mk=sys.argv[2];K=KOST[mk];dag=(a['ti']-22*3600000)//86400000;mi=(a['ti']//60000)%1440;hf=np.median(dag);uit=[]
for r in range(8):
    for p in (0,1):
        for d in range(6):
            b=(a['r']==r)&(a['p']==p)&(a['d']==d)
            for sn,(v,t) in SS.items():
                q=b&((mi>=v)&(mi<t) if v<t else (mi>=v)|(mi<t));x=a[q]
                if len(x)<200: continue
                R=x['br']/x['sl'];g=dag[q];u,i=np.unique(g,return_inverse=True);f=lambda k:np.bincount(i,(x['br']-k)/x['sl'])
                h=f(K[1]);H=u<hf;uit.append((r,p,d,sn,len(x),(x['br']>0).mean(),x['br'].mean(),tw(f(0)),((x['br']-K[0])/x['sl']).mean(),tw(f(K[0])),((x['br']-K[1])/x['sl']).mean(),tw(h),h[H].sum(),h[~H].sum(),((x['br']-K[2])/x['sl']).mean(),len(x)/len(u),x['maat'].mean()))
n=len(uit);U_=np.array([[z[7],z[9],z[11],z[6]] for z in uit]);print(f'{mk}: {n} varianten, {len(np.unique(dag))} dagen, kwartierbeweging gemiddeld {a["maat"].mean():.1f} bp. Boven nul: bruto {np.mean(U_[:,3]>0):.0%}, echte kosten {np.mean(U_[:,1]>0):.0%}, hoge kosten {np.mean(U_[:,2]>0):.0%}. Hoogste t: bruto {np.nanmax(U_[:,0]):.1f}, echt {np.nanmax(U_[:,1]):.1f}, hoog {np.nanmax(U_[:,2]):.1f}')
uit.sort(key=lambda z:-z[11])
for z in uit[:10]: print(f"  {NM[z[0]]:18s} {z[1]} {DN[z[2]]:8s} {z[3]:9s} n {z[4]:6d} ({z[15]:4.1f}/dag) raak {z[5]:.0%} bruto {z[6]:+.2f} bp (t {z[7]:+.1f}) | echt {z[8]:+.3f}R (t {z[9]:+.1f}) hoog {z[10]:+.3f}R (t {z[11]:+.1f}) helften {z[12]:+.0f}/{z[13]:+.0f}R x3 {z[14]:+.3f}")
uit.sort(key=lambda z:-z[7]);print('  hoogste bruto t:');
for z in uit[:6]: print(f"  {NM[z[0]]:18s} {z[1]} {DN[z[2]]:8s} {z[3]:9s} n {z[4]:6d} raak {z[5]:.0%} bruto {z[6]:+.2f} bp (t {z[7]:+.1f}) echt {z[8]:+.3f}R hoog {z[10]:+.3f}R")
