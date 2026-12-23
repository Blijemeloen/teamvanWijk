import os
import pandas as pd,numpy as np,sys
f=pd.read_parquet(os.environ['WERKMAP'].rstrip('/')+'/'+'hf/fut_NQ.parquet');t=f.ts.dt.tz_convert('UTC').dt.tz_localize(None).astype('datetime64[s]').astype('int64').to_numpy();c=[x for x in f.columns if x.lower() in('open','high','low','close','volume')]
a=np.c_[t.astype(float),f[['open','high','low','close','volume']].to_numpy(float)];a=a[np.argsort(t,kind='stable')]
g=pd.Timestamp('2023-01-01').value//10**9;a[a[:,0]<g].tofile(sys.argv[1]);b=a[a[:,0]>=g-6*86400];b.tofile(sys.argv[2]);print(len(a),(a[:,0]<g).sum(),len(b))
