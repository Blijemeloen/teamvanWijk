# Ronde 105 H: voorspelt orderflow de komende 1, 4 of 24 uur? Per jaar geleerd op alleen eerdere jaren; met en zonder orderflow-kenmerken.
# <venv>/python -I flow/model.py <balken.csv> <BTC|ETH|NQ|XAUQ> <eerste toetsjaar> <laatste toetsjaar> <oi.csv of -> [1u|4u|24u]
import sys,numpy as np,pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
KOSTEN={'BTC':6.8,'ETH':10.0,'NQ':2.8,'XAUQ':2.3}  # bp heen en terug bij hoge kosten
def kenmerken(f,n,oi=None):  # -> balken A, kenmerken X (alles bekend op het slot van de balk), lijst met alleen-koers-kenmerken
    K={'NQ':'t o h l c v bv','XAUQ':'t o h l c v sp d tk qi ox on'}.get(n,'t o h l c v bv n nb b1 s1 b2 s2 dx dn mb ms pb ps poc sl bh vl vh').split()
    A=pd.read_csv(f,names=K).drop_duplicates('t').set_index('t');A=A.reindex(np.arange(A.index[0],A.index[-1]+1,300000)) if n in('BTC','ETH') else A
    if 'bv' in A: A['d']=2*A.bv-A.v
    L=np.log(A.c);r=L.diff().fillna(0);sd=r.rolling(288,min_periods=100).std();X=pd.DataFrame(index=A.index)
    for w in (1,3,12,48,288): X[f'r{w}']=(L-L.shift(w))/(sd*np.sqrt(w))                       # koers
    X['pos']=(A.c-A.l.rolling(288).min())/(A.h.rolling(288).max()-A.l.rolling(288).min());X['vol']=np.log(sd/sd.rolling(2016,min_periods=500).mean());X['uur']=(pd.to_datetime(A.index,unit='ms').hour);X['v12']=np.log(A.v.rolling(12).sum()/(A.v.rolling(288).sum()/24))
    prijs=list(X.columns);dd=A.d.fillna(0);ds=dd.rolling(288,min_periods=100).std()
    for w in (1,3,12,48,288): X[f'd{w}']=dd.rolling(w).sum()/(ds*np.sqrt(w)*(1 if w<288 else 3))      # orderflow
    X['div12']=X.d12-X.r12*X.d12.rolling(2016,min_periods=500).std();X['div48']=X.d48-X.r48*X.d48.rolling(2016,min_periods=500).std()
    if 'b1' in A:
        for k,(p,q) in {'g1':('b1','s1'),'g2':('b2','s2')}.items():
            g=(A[p]-A[q]).fillna(0);gs=g.rolling(2016,min_periods=500).std()
            for w in (3,12,48): X[f'{k}_{w}']=g.rolling(w).sum()/(gs*np.sqrt(w))
        kl=(A.d-(A.b1-A.s1)).fillna(0);X['klein12']=kl.rolling(12).sum()/(kl.rolling(288,min_periods=100).std()*np.sqrt(12));X['stap']=A.mb-A.ms;X['stap12']=(A.mb-A.ms).rolling(12).sum();X['poc']=A.poc;X['sl']=A.sl;X['bh']=A.bh;X['grootte']=np.log((A.v/A.n)/(A.v/A.n).rolling(288,min_periods=100).mean())
    if oi and oi!='-':
        o=pd.read_csv(oi,names=['t','oi','ls','tk']).set_index('t').reindex(X.index).ffill(limit=6);l=np.log(o.oi)
        for w in (3,12,48,288): X[f'oi{w}']=(l-l.shift(w)).clip(-.2,.2)
        X['ls']=o.ls-o.ls.rolling(288).mean()
    return A,X,prijs
if __name__=='__main__':
    f,n,a,z=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);KOST=KOSTEN[n];A,X,prijs=kenmerken(f,n,sys.argv[5] if len(sys.argv)>5 else None)
    jr=pd.to_datetime(X.index,unit='ms').year;q15=(X.index//300000)%3==2                        # elke 15 minuten één voorspelling
    O=np.log(A.o);nu=O.shift(-1)
    for nm,h in (('1u',12),('4u',48),('24u',288)):
        if len(sys.argv)>6 and nm!=sys.argv[6]: continue
        y=(O.shift(-1-h)-nu)*1e4;ok=np.isfinite(y)&X.notna().all(axis=1)&q15;uit={}
        for soort,cols in (('koers',prijs),('koers+flow',list(X.columns))):
            V=[]
            for J in range(a,z+1):
                tr=ok&(jr<J)&(X.index<pd.Timestamp(J,1,1).value//10**6-(h+1)*300000);te=ok&(jr==J)
                if tr.sum()<5000 or te.sum()<1000: continue
                s=y[tr].std();yt=y[tr].clip(-4*s,4*s);sc=StandardScaler().fit(X.loc[tr,cols]);R_=Ridge(alpha=3000).fit(sc.transform(X.loc[tr,cols]).clip(-6,6),yt);p1=R_.predict(sc.transform(X.loc[te,cols]).clip(-6,6))
                G=HGB(max_iter=120,learning_rate=.04,max_leaf_nodes=12,min_samples_leaf=800,l2_regularization=50,random_state=1).fit(X.loc[tr,cols],yt);p2=G.predict(X.loc[te,cols]);V.append(pd.DataFrame({'j':J,'y':y[te],'p1':p1-R_.intercept_,'p2':p2-yt.mean()}))
            if not V: continue
            V=pd.concat(V);regels=[]
            for m in ('p1','p2'):
                ic=V.groupby('j').apply(lambda g:g[m].corr(g.y),include_groups=False);b=V[V[m].abs()>=V.groupby('j')[m].transform(lambda s:s.abs().quantile(.95))]
                # zonder overlap: per dag het gemiddelde van de 5% sterkste voorspellingen, t-waarde over dagen
                w=(np.sign(b[m])*b.y);dg=w.groupby(b.index//86400000).sum();regels.append(f"{'lineair' if m=='p1' else 'bomen  '} IC per jaar {' '.join(f'{v:+.3f}' for v in ic)} | sterkste 5%: {w.mean():+.1f} bp bruto (t {dg.mean()/(dg.std()/np.sqrt(len(dg))):+.1f} over {len(dg)} dagen), na kosten {w.mean()-KOST:+.1f}")
            print(n,nm,soort.ljust(10),' || '.join(regels),flush=True)
