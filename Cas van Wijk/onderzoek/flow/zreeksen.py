# Ronde 105 M en O: z-reeksen maken en meten hoe ze samenhangen met de komende 1, 4 en 24 uur (rangcorrelatie per halfjaar, kaal en na aftrek van wat de koers zelf al zegt).
# <venv>/python -I flow/zreeksen.py boek <BOEK.csv uit boek.py> <futures_M5.csv> <van> <tot> <uit.csv>          (van/tot = JJJJ-MM-DD, meten in [van, tot))
# <venv>/python -I flow/zreeksen.py drukte <OI.csv uit oi.py> <futures_M5.csv> <spot_M5.csv> <van> <tot> <uit.csv>
import sys,numpy as np,pandas as pd
from scipy.stats import rankdata
z=lambda x,w=8640:(x-x.rolling(w,min_periods=2000).mean())/x.rolling(w,min_periods=2000).std()
rk=lambda x:(rankdata(x)-(len(x)+1)/2)/len(x)
def balken(f):
    d=pd.read_csv(f,header=None,usecols=[0,4,5,6]);d.columns=['t','c','v','b'];d=d.set_index('t');d['d']=2*d.b-d.v;return d
def boek(fb,fp):
    p=balken(fp);b=pd.read_csv(fb,header=None,index_col=0);b.columns=['k1','v1','k2','v2','k5','v5'];b=b.reindex(p.index).ffill(limit=6);F={}
    for n in (1,2,5):
        im=(b[f'k{n}']-b[f'v{n}'])/(b[f'k{n}']+b[f'v{n}'])   # klaarstaande koop min verkoop binnen n%
        for u,w in (('5m',1),('1u',12),('4u',48)): F[f'{n}% {u}']=z(im.rolling(w,min_periods=max(1,w//2)).mean())
    return pd.DataFrame(F),p.c
def drukte(fo,fp,fs):
    p,s=balken(fp),balken(fs);i=p.index.intersection(s.index);p,s=p.loc[i],s.loc[i];o=pd.read_csv(fo,header=None,usecols=[0,2]);o.columns=['t','ls'];o=o[o.ls>0].set_index('t').ls;o.index=o.index-300000  # stempel = einde van de balk
    l=np.log(o).reindex(i).ffill(limit=6);A=pd.DataFrame({'ls':z(l-l.rolling(864,min_periods=432).mean()),'premie':z(np.log(p.c/s.c).rolling(12).mean()),'future-spot':z(z(p.d.rolling(48).sum())-z(s.d.rolling(48).sum()))})
    q=A.mean(axis=1,skipna=False);A['index']=q/q.rolling(8640,min_periods=2000).std();return A,s.c
def meet(F,c,van,tot):
    lc=np.log(c);P=pd.DataFrame({f'r{n}':z(lc-lc.shift(n)) for n in (1,3,12,48,288)});t=pd.to_datetime(F.index,unit='ms');k=(t.minute==55)&(t>=van)&(t<tot);hj=t.year.astype(str)+'H'+((t.month>6)+1).astype(str)
    for h in (1,4,24):
        y=lc.shift(-h*12)-lc;print('vooruit',h,'uur',sorted(set(hj[k])))
        for n in F:
            a,b=[],[]
            for g in sorted(set(hj[k])):
                m=k&(hj==g)&F[n].notna().to_numpy()&y.notna().to_numpy()&P.notna().all(axis=1).to_numpy()
                if m.sum()<500: continue
                X=np.column_stack([np.ones(m.sum())]+[rk(P[v][m]) for v in P]);f,v=rk(F[n][m]),rk(y[m]);r=lambda x:x-X@np.linalg.lstsq(X,x,rcond=None)[0];a.append(np.corrcoef(f,v)[0,1]);b.append(np.corrcoef(r(f),r(v))[0,1])
            T=lambda x:np.mean(x)/(np.std(x,ddof=1)/len(x)**.5) if len(x)>1 else float('nan');print(f'  {n:12s}',' '.join(f'{x:+.3f}' for x in a),f'| gem {np.mean(a):+.3f} t {T(a):+.1f} | na aftrek koers {np.mean(b):+.3f} t {T(b):+.1f}')
if __name__=='__main__':
    w=sys.argv[1]
    if w=='boek': (F,c),(van,tot,uit)=boek(*sys.argv[2:4]),sys.argv[4:7]
    elif w=='drukte': (F,c),(van,tot,uit)=drukte(*sys.argv[2:5]),sys.argv[5:8]
    else: sys.exit('boek of drukte')
    F.dropna(how='all').to_csv(uit,index_label='t',float_format='%.4f');meet(F,c,van,tot)
