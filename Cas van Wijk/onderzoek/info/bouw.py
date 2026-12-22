# Ronde 96: maakt een dagtabel met per serverdag de laatst bekende stand van elke bron. python3 -I info/bouw.py <downloadmap> <uit.csv>
import sys,glob,zipfile,io
import numpy as np,pandas as pd,openpyxl
D,U=sys.argv[1:3]
def zips(p,names=None):
    L=[]
    for z in sorted(glob.glob(p)):
        with zipfile.ZipFile(z) as f:b=f.read(f.namelist()[0])
        h=None if b[:1].isdigit() else 0
        d=pd.read_csv(io.BytesIO(b),header=h)
        if names and (h is None or len(d.columns)==len(names)):d.columns=names
        L.append(d)
    return pd.concat(L,ignore_index=True)
def tijd(x):x=x.astype('int64');return pd.to_datetime(np.where(x>10**14,x//1000,x),unit='ms')
K=['t','o','h','l','c','v','ct','qv','n','tb','tq','i']
days=pd.date_range('2022-11-01','2026-12-22');cut=days-pd.Timedelta(hours=3) # 21:00 UTC de dag ervoor
def bij(s,c=cut):return s[~s.index.duplicated()].sort_index().reindex(c,method='ffill').to_numpy(float)
sp=zips(D+'/kl/BTCUSDT-1h-*.zip',K);sp.index=tijd(sp.t)+pd.Timedelta(hours=1)
fu=zips(D+'/kf/BTCUSDT-1h-*.zip',K);fu.index=tijd(fu.t)+pd.Timedelta(hours=1)
m=zips(D+'/met/*.zip');m.index=pd.to_datetime(m.create_time)+pd.Timedelta(minutes=5)
f=zips(D+'/fund/*.zip');f.index=tijd(f.calc_time)
O=pd.DataFrame(index=days)
O['b_fund']=bij(f.last_funding_rate.astype(float).rolling(9).mean())
m=m[(m.sum_open_interest>0)&(m.count_long_short_ratio>0)&(m.sum_toptrader_long_short_ratio>0)] # nulregels zijn ontbrekende data
oi=pd.Series(bij(m.sum_open_interest.astype(float)),days);O['b_oi5']=np.log(oi/oi.shift(5))
top=pd.Series(bij(m.sum_toptrader_long_short_ratio.astype(float)),days);cr=pd.Series(bij(m.count_long_short_ratio.astype(float)),days)
O['b_top']=top;O['b_massa']=cr;O['b_topmassa']=np.log(top/cr)
for n,h in(('b_koop1',24),('b_koop5',120)):O[n]=bij(sp.tb.astype(float).rolling(h).sum()/sp.v.astype(float).rolling(h).sum())
O['b_premie']=bij((fu.c.astype(float)/sp.c.astype(float)-1).rolling(24).mean())
w=openpyxl.load_workbook(D+'/info/gld.xlsx',read_only=True)['US GLD Historical Archive'];r=list(w.iter_rows(values_only=True))[1:]
g=pd.DataFrame([(x[0],x[6],x[7],x[9]) for x in r if x[0]],columns=['d','p','v','t']);g.index=pd.to_datetime(g.d,format='mixed')
g=g[['p','v','t']].apply(lambda s:pd.to_numeric(s,errors='coerce')).dropna();g=g[g.index>='2022-06-01']
lag=days-pd.Timedelta(days=2)
O['g_gld5']=bij(np.log(g.t).diff(5),lag);O['g_gld20']=bij(np.log(g.t).diff(20),lag);O['g_vol']=bij(g.v,lag);O['g_prem']=bij(g.p.rolling(5).mean(),lag)
p=pd.read_stata(D+'/info/gpr.dta');p.index=pd.to_datetime(p.DAY.astype(str))
ma=days-pd.Timedelta(days=1);ma=ma-pd.to_timedelta(ma.weekday,unit='D')-pd.Timedelta(days=1) # laatste maandag vóór vandaag, data t/m de zondag ervoor
O['g_gpr7']=bij(p.GPRD.rolling(7).mean(),ma);O['g_dreig']=bij((np.log1p(p.GPRD_THREAT)-np.log1p(p.GPRD_ACT)).rolling(7).mean(),ma)
def fred(i):d=pd.read_csv(f'{D}/fred-{i}.csv',na_values='.');return pd.Series(d.iloc[:,1].to_numpy(float),pd.to_datetime(d.iloc[:,0])).dropna()
O['g_epu7']=bij(fred('USEPUINDXD').rolling(7).mean(),lag);O['g_r2']=bij(fred('DGS2').diff(20),lag);O['g_curve']=bij(fred('T10Y2Y').diff(20),lag)
x=zips(D+'/kl/PAXGUSDT-1h-*.zip',K);x.index=tijd(x.t)+pd.Timedelta(hours=1);O['paxg']=bij(x.c.astype(float),days+pd.Timedelta(hours=21)) # 21:00 UTC op de dag zelf
O.index.name='dag';O.to_csv(U,float_format='%.6g');print(O[O.index>='2023-01-01'].isna().sum().to_dict());print(O.tail(3).T)
