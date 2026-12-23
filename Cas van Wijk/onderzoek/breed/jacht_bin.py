# Ronde 112 A: zilver, platina, palladium, koper en granen als M15 in servertijd voor de node-motor. python3 -I breed/jacht_bin.py <ruw (r99)> <uit (r99/bin)>
import sys,glob,json,numpy as np,pandas as pd,multiprocessing as mp
RW,V=sys.argv[1:3]
# naam: (OANDA-map, spread heen en terug als deel van de prijs (geschat, ronde 99 stap 9), rente per nacht koop/verkoop)
N={'ZILVER':('XAGUSD',.0005),'PLATINA':('XPTUSD',.002),'PALLADIUM':('XPDUSD',.006),'KOPER':('XCUUSD',.002),'MAIS':('CORNUSD',.002),'SOJA':('SOYBNUSD',.002),'SUIKER':('SUGARUSD',.002),'TARWE':('WHEATUSD',.002)}
def doe(n):
    F=sorted(glob.glob(f'{RW}/5/{N[n][0]}/*.parquet'));d=pd.concat([pd.read_parquet(f) for f in F]).drop_duplicates('time').sort_values('time');a=d[['open','high','low','close']].to_numpy()
    g=(a>0).all(1)&(a[:,1]>=a.max(1)-1e-12)&(a[:,2]<=a.min(1)+1e-12);d=d[g];t=pd.to_datetime(d.time.to_numpy(),unit='s',utc=True).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7);s=np.asarray(t.as_unit('s').asi8);k=np.asarray(t.weekday)<5
    q=pd.DataFrame({x[0]:d[x].to_numpy()[k] for x in ('open','high','low','close')});r=q.groupby(s[k]//900,sort=True).agg({'o':'first','h':'max','l':'min','c':'last'});np.c_[r.index.to_numpy()*9e5,r.to_numpy()].astype('<f8').tofile(f'{V}/{n}.f64')
    print(n,len(F),'bestanden',len(r),'balken',str(t[0])[:10],str(t[-1])[:10],'fout',int((~g).sum()),flush=True);return n,dict(sf=N[n][1],swL=.0002,swS=.0002,n=len(r))
if __name__=='__main__':
    with mp.Pool(4) as P:M=dict(P.map(doe,N,chunksize=1))
    O=json.load(open(f'{V}/markten.json'));O.update(M);json.dump(O,open(f'{V}/markten2.json','w'))
