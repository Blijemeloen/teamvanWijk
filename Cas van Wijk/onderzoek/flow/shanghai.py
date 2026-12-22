# Ronde 105: goudfutures Shanghai (Hugging Face dwjoeikr/cn-futures-ticks, map sessions) -> M5 per handelsdag met koop/verkoop en open posities.
# Haalt per dag alleen de rijgroepen met AU-contracten op (byte-bereiken), rustig aan. python3 flow/shanghai.py <uitmap> <JJJJMMDD> ...
# Koop/verkoop: gemiddelde handelsprijs in de tussentijd (omzet/volume) tegenover bied en laat van de vorige stand. Tijden naar UTC (Shanghai = UTC+8).
import sys,io,os,time,struct,urllib.request,urllib.error,numpy as np,pyarrow as pa,pyarrow.compute,pyarrow.parquet as pq,datetime as D
B='https://huggingface.co/datasets/dwjoeikr/cn-futures-ticks/resolve/main/sessions/';K=['contract','calendar_day','ms','last','volume','oi','turnover','bid1','ask1','bid_size1','ask_size1']
def haal(u,a,b):
    for p in range(7):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={a}-{b}','User-Agent':'research-client'}),timeout=60) as f: return f.read(),int(f.headers['Content-Range'].split('/')[1])
        except urllib.error.HTTPError as e:
            if e.code==404: raise
            time.sleep(float(e.headers.get('Retry-After') or 0) or 5*2**p)
        except Exception: time.sleep(3*2**p)
    raise RuntimeError('ophalen mislukt '+u)
class Bron(io.RawIOBase):  # bestand op afstand: alleen de gevraagde stukken
    def __init__(s,u): s.u=u;s.p=0;d,s.n=haal(u,0,3);x,_=haal(u,max(0,s.n-300000),s.n-1);s.d=[(max(0,s.n-300000),x)]
    def pak(s,a,b): s.d.append((a,haal(s.u,a,b-1)[0]))
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def tell(s): return s.p
    def seekable(s): return True
    def readable(s): return True
    def size(s): return s.n
    def read(s,n=-1):
        n=s.n-s.p if n<0 else min(n,s.n-s.p)
        for a,x in s.d:
            if a<=s.p and s.p+n<=a+len(x): r=x[s.p-a:s.p-a+n];s.p+=n;return r
        s.pak(s.p,s.p+max(n,1));return s.read(n)
def dag(d):
    f=Bron(f'{B}{d//10000}/{d}.parquet');P=pq.ParquetFile(f);md=P.metadata;nm=P.schema_arrow.names;ci=nm.index('contract');G=[]
    for g in range(md.num_row_groups):
        r=md.row_group(g);c=r.column(ci).statistics
        if c is None or not(c.min<='AU9999' and c.max>='AU0000'): continue
        cs=[r.column(nm.index(k)) for k in K];a=min(x.dictionary_page_offset or x.data_page_offset for x in cs);b=max((x.dictionary_page_offset or x.data_page_offset)+x.total_compressed_size for x in cs);f.pak(a,b);G.append(g)
    if not G: return None
    T=P.read_row_groups(G,columns=K);m=pa.compute.match_substring_regex(T['contract'],'^AU[0-9]{4}$');T=T.filter(m)
    return T.to_pandas() if T.num_rows else None
def balken(x,d):
    uit=[]
    for con,g in x.groupby('contract',sort=False):
        v=g.volume.to_numpy(float);oi=g.oi.to_numpy(float);to=g.turnover.to_numpy(float);b=g.bid1.to_numpy(float);a=g.ask1.to_numpy(float);l=g['last'].to_numpy(float);qb=g.bid_size1.to_numpy(float);qa=g.ask_size1.to_numpy(float)
        if not len(v) or np.nanmax(v)<200: continue
        cd=g.calendar_day.to_numpy(float);ms=g.ms.to_numpy(float);ok=np.isfinite(cd)&np.isfinite(ms)
        u,inv=np.unique(np.where(ok,cd,0),return_inverse=True);bt=np.array([D.datetime(int(c)//10000,int(c)//100%100,int(c)%100,tzinfo=D.timezone.utc).timestamp()*1000 if c>0 else np.nan for c in u])
        t=bt[inv]+ms-8*36e5;dv=np.r_[max(v[0],0) if np.isfinite(v[0]) else 0,np.diff(v)];dt=np.r_[np.nan,np.diff(to)];dv=np.where(np.isfinite(dv)&(dv>0),dv,0)
        pb,pa_=np.r_[np.nan,b[:-1]],np.r_[np.nan,a[:-1]];gp=np.where(dv>0,dt/np.where(dv>0,dv,1)/1000,np.nan)
        # deel koop = plaats van de gemiddelde handelsprijs tussen vorige bied en laat. In oude jaren is de omzet volume x dagprijs: dan de laatste prijs.
        w=pa_-pb;h=(dv>0)&(w>0)&(pb>0);echt=h.any() and np.nanmean((gp[h]>=pb[h]-1e-6)&(gp[h]<=pa_[h]+1e-6))>.8
        gp=np.where(np.isfinite(gp)&(np.abs(gp/np.where(l>0,l,np.nan)-1)<.02),gp,l) if echt else l;k=np.where((w>0)&(pb>0),np.clip((gp-pb)/np.where(w>0,w,1),0,1),.5);k=np.where(np.isfinite(k),k,.5)
        sgn=dv*(2*k-1);sgn[0]=0;doi=np.r_[0,np.diff(oi)];doi=np.where(np.isfinite(doi),doi,0);qi=np.where((qb+qa)>0,(qb-qa)/np.where(qb+qa>0,qb+qa,1),0)
        z=np.isfinite(t)&(l>0);t5=np.where(z,t//3e5,-1)
        for q in np.unique(t5[z]):
            j=np.flatnonzero(t5==q);uit.append((int(q*3e5),con,l[j[0]],l[j].max(),l[j].min(),l[j[-1]],dv[j].sum(),sgn[j].sum(),doi[j].sum(),oi[j[-1]],qi[j].mean()))
    return uit
if __name__=='__main__':
    for d in map(int,sys.argv[2:]):
        o=f'{sys.argv[1]}/{d}.csv'
        if os.path.exists(o): continue
        t0=time.time()
        try: x=dag(d)
        except Exception as e: print(d,'fout',repr(e)[:160],flush=True);continue
        r=balken(x,d) if x is not None else []
        with open(o+'.deel','w') as F:
            for q in sorted(r): F.write('%d,%s,%.2f,%.2f,%.2f,%.2f,%d,%.1f,%d,%d,%.4f\n'%q)
        os.replace(o+'.deel',o);print(d,'rijen',0 if x is None else len(x),'balken',len(r),round(time.time()-t0,1),'s',flush=True)
