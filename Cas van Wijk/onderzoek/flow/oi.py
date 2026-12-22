# Ronde 105: Binance 'metrics' (dagzips, open posities per 5 minuten) -> één csv: t (UTC, ms), open posities, long/short-verhouding, taker-verhouding.
# python3 -I flow/oi.py <map met zips> <SYMBOOL> <uit.csv>
import sys,glob,io,zipfile,numpy as np,pandas as pd
L=[]
for f in sorted(glob.glob(f'{sys.argv[1]}/{sys.argv[2]}-*.zip')):
    with zipfile.ZipFile(f) as z: L.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),usecols=['create_time','sum_open_interest','count_long_short_ratio','sum_taker_long_short_vol_ratio']))
a=pd.concat(L);t=pd.to_datetime(a.create_time).astype('datetime64[ms]').astype('int64');a['t']=(t//300000)*300000
a=a[a.sum_open_interest>0].drop_duplicates('t').sort_values('t');a[['t','sum_open_interest','count_long_short_ratio','sum_taker_long_short_vol_ratio']].to_csv(sys.argv[3],header=False,index=False)
print(sys.argv[2],'dagen',len(L),'rijen',len(a),pd.to_datetime(a.t.iloc[0],unit='ms'),pd.to_datetime(a.t.iloc[-1],unit='ms'))
