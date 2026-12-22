# Ronde 99: deel van de 5-minutenbalken tijdens beursuren dat aanwezig is, per jaar. python3 -I breed/dekking.py <npz-map>
import sys,os,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from markt import SES,laad
U=sys.argv[1]
for n,(z,a,b) in SES.items():
    d=laad(U,n);t=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert(z);m=t.hour*60+t.minute;k=(m>=a)&(m<b)&(t.weekday<5);j=t.year[k];dag=pd.Series(1,index=t.normalize()[k]).groupby(level=0).size();nb=(b-a)//5
    v=dag/nb;print(n.ljust(7),'nul-range %.1f%%'%(100*np.mean((d['h']==d['l'])[k])),' '.join(f"{y%100:02d}:{int((v[v.index.year==y]>=.8).sum())}" for y in range(2004,2027)))
