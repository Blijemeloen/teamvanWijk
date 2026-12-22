# Ronde 97: OANDA-goud (1m parquet) en Binance-BTC (15m zip) naar servertijd (New York + 7 uur). python3 -I oud/omzetten.py <map met goud/ en btc/> <uitmap>
import sys,glob,io,zipfile,pandas as pd,numpy as np
D,U=sys.argv[1:3]
def srv(t):return t.dt.tz_convert('America/New_York').dt.tz_localize(None)+pd.Timedelta(hours=7)
def uit(g,n):
    g=g.copy();g['t']=(g.index-pd.Timestamp(0))//pd.Timedelta(milliseconds=1);g[['t','open','high','low','close','volume']].to_csv(f'{U}/{n}.csv',index=False,header=False,float_format='%.6g' if n[0]=='B' else '%.8g')
    print(n,len(g),g.index[0],g.index[-1]);print('  per jaar',g.groupby(g.index.year).size().to_dict());r=np.log(g.close/g.close.shift()).abs();print('  grootste sprong %',(r.groupby(g.index.year).max()*100).round(1).to_dict())
d=pd.concat(pd.read_parquet(f) for f in sorted(glob.glob(D+'/goud/*_1_*.parquet'))).drop_duplicates('time').sort_values('time');print(d.dtypes.to_dict())
d.index=srv(pd.to_datetime(d.time,unit='s',utc=True));A={'open':'first','high':'max','low':'min','close':'last','volume':'sum'}
d=d[d.index.weekday<5];g=d.resample('5min').agg(A).dropna();uit(g,'XAU_M5')
L=[]
for z in sorted(glob.glob(D+'/btc/*.zip')):
    with zipfile.ZipFile(z) as f:b=pd.read_csv(io.BytesIO(f.read(f.namelist()[0])),header=None)
    if isinstance(b.iloc[0,0],str):b=b.iloc[1:]
    L.append(b.iloc[:,:6])
b=pd.concat(L).astype(float);b.columns=['t','open','high','low','close','volume'];t=b.t.to_numpy();b.index=srv(pd.Series(pd.to_datetime(np.where(t>1e14,t/1000,t),unit='ms',utc=True)));b=b[~b.index.duplicated()].sort_index();uit(b.drop(columns='t'),'BTC_M15')
