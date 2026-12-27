# Ronde 151: openstaande posities en lang/kort-verhouding van Binance-futures, per uur. posities.py <map> -> pos_BTC.npy, pos_ETH.npy met [UTC-tijd, open positie in munten, verhouding rekeningen lang/kort, verhouding posities grote handelaren, verhouding rekeningen grote handelaren]
import sys,re,io,zipfile,urllib.request,datetime as dt,concurrent.futures as cf,numpy as np
def web(u):
    for i in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=25).read()
        except Exception as e:
            if '404'in str(e):return None
    return None
def dag(x):
    c,d=x;b=web(f'https://data.binance.vision/data/futures/um/daily/metrics/{c}USDT/{c}USDT-metrics-{d}.zip')
    if not b:return c,d,[]
    try:z=zipfile.ZipFile(io.BytesIO(b));L=z.read(z.namelist()[0]).decode().strip().split('\n')
    except Exception:return c,d,[]
    k={n:i for i,n in enumerate(L[0].strip().split(','))};u=[]
    for r in L[1:]:
        r=r.strip().split(',')
        if r[0][14:16]!='00':continue # elk heel uur
        f=lambda n:float(r[k[n]])if n in k and r[k[n]]not in('','""')else np.nan
        u.append((dt.datetime.fromisoformat(r[0]).replace(tzinfo=dt.timezone.utc).timestamp(),f('sum_open_interest'),f('count_long_short_ratio'),f('sum_toptrader_long_short_ratio'),f('count_toptrader_long_short_ratio')))
    return c,d,u
def dagen(a,b):a,b=dt.date.fromisoformat(a),dt.date.fromisoformat(b);return[str(a+dt.timedelta(i))for i in range((b-a).days+1)]
L=[('BTC',d)for d in dagen('2020-09-01','2026-11-30')]+[('ETH',d)for d in dagen('2021-12-01','2026-11-30')]
with cf.ThreadPoolExecutor(48)as p:R=list(p.map(dag,L))
for c in('BTC','ETH'):
    a=np.array(sorted(r for n,_,u in R if n==c for r in u));a=a[np.r_[True,np.diff(a[:,0])>0]];np.save(f'{sys.argv[1]}/pos_{c}.npy',a);mist=[d for n,d,u in R if n==c and not u];print(c,a.shape,np.datetime64(int(a[0,0]),'s'),np.datetime64(int(a[-1,0]),'s'),'dagen zonder bestand',len(mist),mist[:5],'lege waarden per kolom',np.isnan(a).sum(0))
