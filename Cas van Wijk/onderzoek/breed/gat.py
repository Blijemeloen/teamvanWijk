# Ronde 99, stap 2: openingsgat-trend. Eerste ruiszone-uitbraak van de dag, alleen in de richting van het openingsgat, met harde stop.
# python3 -I breed/gat.py <npz-map> raster   -> alleen 2007-2022
import sys,os,numpy as np,pandas as pd,multiprocessing as mp,itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R
from markt import laad,kosten,SES
GOED=['GER40','US100','US30','US500'];U=sys.argv[1] if len(sys.argv)>1 else ''
def gat(D,N=90,vm=1.5,uit='band',laatst=99,stop=None,mingat=0.,elk=6):
    # geeft per trade: dag, richting, instap- en uitstapbalk, prijzen, stopafstand (deel van de prijs). stop = aantal dagbewegingen (14 dagen); None = geen.
    u,M,_=D;o,h,l,c,v=(M[q] for q in 'ohlcv');z,nb=c.shape;mk=np.arange(elk,nb,elk);tp=(h+l+c)/3;w=np.maximum(v,1);vw=np.cumsum(tp*w,1)/np.cumsum(w,1)
    sg=pd.DataFrame(np.abs(c[:,mk-1]/o[:,:1]-1)).rolling(N).mean().shift(1).to_numpy();pc=np.r_[np.nan,c[:-1,-1]];s=.01/R.maat(c[:,-1]);T=[]
    for d in range(N+1,z):
        g=o[d,0]/pc[d]-1
        if not np.isfinite(s[d]) or abs(g)<=mingat*s[d]:continue
        r=1 if g>0 else -1;grens=(o[d,0] if g*r>0 else pc[d])*(1+r*vm*sg[d]);x=c[d,mk-1];a=np.argmax((x-grens)*r>0) if ((x-grens)*r>0).any() else 999
        if a>laatst or a==999:continue
        i=mk[a];e=o[d,i];st=e*(1-r*stop*s[d]) if stop else None;q=nb;p=c[d,-1]
        for b in range(a+1,len(mk)):
            y=x[b]
            if uit=='band' and (y-(max(grens[b],vw[d,mk[b]-1]) if r==1 else min(grens[b],vw[d,mk[b]-1])))*r<0:q=mk[b];p=o[d,q];break
        if st:
            A=(l[d,i:q]<=st) if r==1 else (h[d,i:q]>=st)
            if A.any():j=i+np.argmax(A);p=st if j==i else (min(st,o[d,j]) if r==1 else max(st,o[d,j]));q=j
        T.append((u[d],r,i,q,e,p,(stop or 1)*s[d]))
    return pd.DataFrame(T,columns='dag r i q e p ds'.split())
def reeks(T,k,van='2007',tot='2022-12-31'):
    x=pd.Series(((T.r*(T.p/T.e-1)-k)/T.ds).to_numpy(),pd.to_datetime(T.dag.to_numpy()*86400,unit='s'));return x.reindex(pd.bdate_range(van,tot)).fillna(0)
sr=lambda x:x.mean()/x.std()*252**.5;t=lambda x:x.mean()/x.std()*len(x)**.5
def werk(n):
    D=R.dagen(laad(U,n),n);k=kosten(U,n);nb=D[1]['c'].shape[1]//6-1;uit={}
    for N,vm,ex,la in itertools.product((14,30,60,90,120),(1,1.25,1.5,1.75,2,2.5),('band','slot'),(99,nb//2)):
        for st in ((None,.5,.75,1,1.5) if (N,la)==(90,99) and vm in (1.25,1.5,1.75) else (None,)):
            T=gat(D,N,vm,ex,la,st);uit[N,vm,ex,'heel' if la==99 else 'half',st]=[reeks(T,k*m) for m in (1,2,3)]+[len(T[(T.dag>=13514)&(T.dag<19358)])/16]
    return n,uit
if __name__=='__main__' and sys.argv[2]=='raster':
    with mp.Pool(4) as P:X=dict(P.map(werk,GOED))
    f=lambda key:[sum(X[n][key][m] for n in GOED)/4 for m in range(3)]
    for ex in ('band','slot'):
        for la in ('heel','half'):
            print(f'\nuitstap {ex}, instap {la}: Sharpe hoog 07-14/15-22 (x3 hele periode)');print('dagen '+''.join(f'{v:>17}' for v in (1,1.25,1.5,1.75,2,2.5)))
            for N in (14,30,60,90,120):
                r=[]
                for v in (1,1.25,1.5,1.75,2,2.5):e,h,x=f((N,v,ex,la,None));r.append(f"{sr(h[:'2014']):.2f}/{sr(h['2015':]):.2f} ({sr(x):.2f})")
                print(f'{N:5} '+''.join(f'{q:>17}' for q in r))
    print('\nstop in dagbewegingen, 90 dagen, instap heel: Sharpe hoog 07-14/15-22 | t | 18/21/22 | trades per markt per jaar')
    for ex in ('band','slot'):
        for v in (1.25,1.5,1.75):
            for st in (None,.5,.75,1,1.5):
                k=(90,v,ex,'heel',st);e,h,x=f(k);print(ex,v,'stop',st,f"{sr(h[:'2014']):.2f}/{sr(h['2015':]):.2f} | t {t(h):.1f} x3 {t(x):.1f} | "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022')),'| %.0f'%np.mean([X[n][k][3] for n in GOED]))
VAST=dict(N=90,vm=1.5,uit='band',stop=.5)# definitieve regel G, vastgezet vóór de controle (commit a62f560)
def futures(n):
    # tweede koersbron: ES/NQ-futures in servertijd (New York + 7 uur)
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','marktdata-extern',f'{n}-fut_M5_servertijd.csv');x=pd.read_csv(p,sep='\t');x.columns=[c.strip('<>').lower() for c in x.columns]
    t=pd.to_datetime(x.date+' '+x.time,format='%Y.%m.%d %H:%M:%S' if x.time.iloc[0].count(':')==2 else '%Y.%m.%d %H:%M')-pd.Timedelta(hours=7);u=t.dt.tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').dt.tz_convert('UTC');k=u.notna().to_numpy()
    v=[c for c in x.columns if 'vol' in c][0];return dict(t=u[k].dt.as_unit('s').astype('int64').to_numpy(),o=x.open.to_numpy()[k],h=x.high.to_numpy()[k],l=x.low.to_numpy()[k],c=x.close.to_numpy()[k],v=x[v].to_numpy()[k].astype(float))
def ctrl(a):
    n,bron=a;d=laad(U,n) if bron=='oanda' else futures(n);D=R.dagen(d,n);T=gat(D,**VAST);k=kosten(U,n);j=pd.to_datetime(T.dag*86400,unit='s');z=j>='2023';return (n,bron),[reeks(T,k*m,'2023','2026-12-10') for m in (0,1,2,3)],T[z].assign(datum=j[z],k=k)
if __name__=='__main__' and sys.argv[2]=='controle':
    with mp.Pool(4) as P:X=P.map(ctrl,[(n,'oanda') for n in GOED]+[('US500','fut'),('US100','fut')],chunksize=1)
    X={k:(r,T) for k,r,T in X};J=range(2023,2027);toon=lambda nm,r:print(nm.ljust(16),' '.join(f"{c} {sr(x):5.2f}" for c,x in zip(('bruto','echt','hoog','x3'),r)),'| hoog per jaar',' '.join(f"{y}: {sr(r[2][str(y)]):5.2f}" for y in J))
    toon('GROEP',[sum(X[n,'oanda'][0][m] for n in GOED)/4 for m in range(4)])
    for k in X:toon(' '.join(k),X[k][0])
    for k,(r,T) in X.items():q=(T.r*(T.p/T.e-1)-2*T.k)/T.ds;print(' '.join(k).ljust(16),'trades',len(T),'R per trade hoog %.3f'%q.mean(),'raak %.0f%%'%(100*np.mean(q>0)),' per jaar',' '.join(f"{y}: {q[T.datum.dt.year==y].mean():+.3f} (n{int((T.datum.dt.year==y).sum())})" for y in J))
