# Ronde 105 O: Binance orderboek (bookDepth, dagzips, elke ~30 s) -> csv per 5 minuten: t (UTC, ms, begin van de balk), koop1,verkoop1,koop2,verkoop2,koop5,verkoop5
# = gemiddeld klaarstaand bedrag binnen 1, 2 en 5% onder en boven de koers. python3 -I flow/boek.py <map met zips> <uit.csv>
import sys,glob,io,zipfile,numpy as np,pandas as pd
from multiprocessing import Pool
K=[-1,1,-2,2,-5,5]
def dag(f):
    try:
        with zipfile.ZipFile(f) as z: d=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),usecols=['timestamp','percentage','notional'])
    except Exception as e: return f,str(e)
    d=d[d.percentage.isin(K)];t=pd.to_datetime(d.timestamp).astype('datetime64[ms]').astype('int64');d=d.assign(t=(t//300000)*300000,p=d.percentage.astype(int))
    return f,d.pivot_table(index='t',columns='p',values='notional',aggfunc='mean').reindex(columns=K)
if __name__=='__main__':
    with Pool(3) as p: R=p.map(dag,sorted(glob.glob(sys.argv[1]+'/*.zip')),chunksize=20)
    for f,x in R:
        if isinstance(x,str): print('fout',f,x)
    a=pd.concat([x for _,x in R if not isinstance(x,str)]).sort_index();a=a[~a.index.duplicated()].dropna();a.to_csv(sys.argv[2],header=False,float_format='%.0f')
    t=a.index.to_numpy();print('dagen',len(R),'balken',len(a),pd.to_datetime(t[0],unit='ms'),pd.to_datetime(t[-1],unit='ms'),'gaten > 1 uur',int((t[1:]-t[:-1]>3600000).sum()))
