# Goud tegen een mand van 6 munten (USD, EUR, GBP, JPY, CHF, AUD), per uur in servertijd (New York + 7). Uit: tijd(ms), hoog, laag, slot van exp(log-mand)*100 en het dollardeel.
# python -I mini/mand.py <XAU_M5.csv: tijd,o,h,l,c,v> <map met 5_EURUSD.npz enz. (ronde 99)> <uit.csv>   Zet het resultaat niet in de repo: het zijn koersen van anderen.
import sys,numpy as np,pandas as pd
if len(sys.argv)!=4:sys.exit('Gebruik: mand.py <XAU_M5.csv> <map met npz> <uit.csv>')
GOUD,NPZ,UIT=sys.argv[1:]
g=pd.read_csv(GOUD,header=None,names=['t','o','h','l','c','v']);g=g[g.t>=1104537600000].drop_duplicates('t').set_index('t')
som=0
for n,tek in [('EURUSD',1),('GBPUSD',1),('AUDUSD',1),('USDJPY',-1),('USDCHF',-1)]:
    d=np.load(f'{NPZ}/5_{n}.npz');t=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7)
    s=pd.Series(tek*np.log(d['c']),index=((t-pd.Timestamp(0))//pd.Timedelta(milliseconds=1)).astype('int64'));s=s[~s.index.duplicated(keep='last')].sort_index()
    a=s.reindex(g.index,method='ffill',tolerance=3600*1000);print(n,'ontbreekt na aanvullen (tot 1 uur):',round(100*a.isna().mean(),2),'%');som=som+a.ffill(limit=600)
u=som/6 # gemiddelde sterkte van de andere munten tegen de dollar (dollar zelf = 0)
m=np.log(g.c)-u;mh=np.log(g.h)-u;ml=np.log(g.l)-u;uur=(g.index//3600000)*3600000
f=pd.DataFrame({'h':mh.groupby(uur).max(),'l':ml.groupby(uur).min(),'c':m.groupby(uur).last(),'usd':-u.groupby(uur).last()}).dropna()
f[['h','l','c']]=np.exp(f[['h','l','c']]);f['usd']=np.exp(f.usd);f.to_csv(UIT,header=False,float_format='%.7g')
print(len(f),pd.to_datetime(f.index[0],unit='ms'),pd.to_datetime(f.index[-1],unit='ms'));dl=np.log(f.c).diff();dg=np.log(g.c.groupby(uur).last()).diff();print('uur-correlatie mand met goud in dollar',round(dl.corr(dg),3));print(f.iloc[::25000])
