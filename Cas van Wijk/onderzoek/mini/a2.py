# A: leermodel voor scalps: beslisbomen op 28 kenmerken, vooruit in de tijd. a2.py <basis> <markt> <jaren of halfjaren als grens in ms...>
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
from sklearn.ensemble import HistGradientBoostingRegressor as H
b,mk=sys.argv[1:3];gr=[pd.Timestamp(x).value//10**6 for x in sys.argv[3:]];t=np.fromfile(b+'.tijd','<i8');Z=np.fromfile(b+'.ken','<f4').reshape(len(t),35);o=np.argsort(t);t,Z=t[o],Z[o];X,Y=Z[:,:28],Z[:,28:];K=KOST[mk];m=Z[:,0];dag=(t-22*3600000)//86400000
D={'5 min':(4,5),'15 min':(5,15),'60 min':(6,60)};print(mk,len(t),'momenten')
for n,(c,mn) in D.items():
    P=np.full(len(t),np.nan)
    for a,z in zip(gr[:-1],gr[1:]):
        tr=t<a-3600000;te=(t>=a)&(t<z);y=np.clip(Y[:,c]/m,-6,6);M=H(max_iter=150,learning_rate=.04,max_leaf_nodes=15,min_samples_leaf=800,l2_regularization=50,random_state=1);M.fit(X[tr],y[tr]);P[te]=M.predict(X[te])*m[te]
    k=np.isfinite(P);p=P[k];y=Y[k,c];d=dag[k];tt=t[k];print(f'  {n}: samenhang {np.corrcoef(p/m[k],y/m[k])[0,1]:+.4f}, mee met de voorspelling {np.mean(np.sign(p)*y):+.2f} bp',end='')
    for dr in (.5,1,1.5):
        g=np.abs(p)>dr*K[0];vrij=0;pak=[]
        for i in np.flatnonzero(g):
            if tt[i]>=vrij: pak.append(i);vrij=tt[i]+mn*60000
        pak=np.array(pak,int)
        if len(pak)<50: print(f' | drempel {dr}x kosten: {len(pak)} trades',end='');continue
        w=np.sign(p[pak])*y[pak];u,i=np.unique(d[pak],return_inverse=True);f=lambda k:tw(np.bincount(i,w-k));print(f' | drempel {dr}x kosten: {len(pak)} trades bruto {w.mean():+.2f} bp (t {f(0):+.1f}) echt {w.mean()-K[0]:+.2f} (t {f(K[0]):+.1f}) hoog {w.mean()-K[1]:+.2f}',end='')
    print()
