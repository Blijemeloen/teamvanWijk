# Ronde 97 C: rentecurve (T10Y2Y, 20 dagen, hoog/laag tegenover mediaan 60 dagen, 2 dagen vertraging) tegen goud 1 dag vooruit, 2007-2026. python3 oud/curve.py <XAU_M5.csv> <t10y2y.csv>
import sys,numpy as np,pandas as pd
g=pd.read_csv(sys.argv[1],header=None,usecols=[0,1]);g.index=pd.to_datetime(g[0],unit='ms');d=g[1].groupby(g.index.normalize()).first();r=np.log(d.shift(-1)/d)*1e4
f=pd.read_csv(sys.argv[2],na_values='.');f=pd.Series(f.iloc[:,1].to_numpy(float),pd.to_datetime(f.iloc[:,0])).dropna().diff(20)
D=pd.date_range('2006-06-01','2026-12-12');x=pd.Series(f.reindex(D-pd.Timedelta(days=2),method='ffill').to_numpy(),D);s=(x>x.rolling(60).median()).astype(float).reindex(r.index)
def m(a):h,l=r[a&(s==1)].dropna(),r[a&(s==0)].dropna();return h.mean()-l.mean(),(h.mean()-l.mean())/np.sqrt(h.var()/len(h)+l.var()/len(l))
y=r.index.year;J={j:round(m(y==j)[0]) for j in range(2007,2027)};print('curve steiler min vlakker, bp per dag:',J,'| 2007-2022 %.1f bp t %.2f, jaren+ %d/16 | 2023-2026 %.1f bp t %.2f'%(*m((y>=2007)&(y<=2022)),sum(J[j]>0 for j in range(2007,2023)),*m(y>=2023)))
