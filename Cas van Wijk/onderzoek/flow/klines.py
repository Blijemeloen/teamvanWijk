# Ronde 105: Binance 5-minutenbalken (maandzips) -> csv t (UTC, ms),open,hoog,laag,slot,volume,koopvolume. python3 -I flow/klines.py <map met zips> <SYMBOOL> <uit.csv>
import sys,glob,io,zipfile,pandas as pd
L=[]
for f in sorted(glob.glob(f'{sys.argv[1]}/{sys.argv[2]}-20*.zip')):
    with zipfile.ZipFile(f) as z: d=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None,dtype=str)
    if not d.iloc[0,0].isdigit(): d=d.iloc[1:]
    L.append(d[[0,1,2,3,4,5,9]])
a=pd.concat(L);a[0]=a[0].astype('int64');a.loc[a[0]>10**14,0]//=1000  # spot staat vanaf 2025 in microseconden
a=a.drop_duplicates(0).sort_values(0);a.to_csv(sys.argv[3],header=False,index=False);t=a[0].to_numpy()
print(sys.argv[2],'balken',len(a),pd.to_datetime(t[0],unit='ms'),pd.to_datetime(t[-1],unit='ms'),'gaten groter dan 5 min',int((t[1:]-t[:-1]>300000).sum()))
