# Ronde 99: regels 1-6, 8 en 9a/9b. Elke regel geeft per markt een reeks dagresultaten (deel van het account, op vaste risicomaat) bij kosten k.
# Beslissen op gegevens t/m het slot van de vorige balk, uitvoeren op de opening van de volgende. python3 -I breed/regels.py <npz-map> <uit.pkl>
import sys,os,pickle,numpy as np,pandas as pd,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from markt import SES,GR,SW,K,FX,IX,laad,kosten
U=sys.argv[1] if len(sys.argv)>1 else '';DAG=86400
def tijd(d,z):return pd.to_datetime(d['t'],unit='s',utc=True).tz_convert(z)
def dagen(d,n):
    # beursdag x 5-minutenbalk; ontbrekende balken = vorige slot; dagen onder 80% dekking vervallen
    z,a,b=SES[n];t=tijd(d,z);m=np.asarray(t.hour*60+t.minute);k=(m>=a)&(m<b)&(np.asarray(t.weekday)<5);nb=(b-a)//5
    dg=np.asarray(t.tz_localize(None).normalize().as_unit('s').asi8)//DAG;u,i=np.unique(dg[k],return_inverse=True);j=(m[k]-a)//5;M={}
    for q in 'ohlcv':
        x=np.full((len(u),nb),np.nan);x[i,j]=d[q][k];M[q]=x
    ok=np.isfinite(M['c']).mean(1)>=.8;vol=np.isfinite(M['c'][:,-6:]).sum(1)>=4
    c=pd.DataFrame(M['c']).ffill(axis=1).to_numpy();gat=~np.isfinite(M['c'])
    for q in 'ohl':M[q]=np.where(gat,c,M[q])
    M['c']=c;M['v']=np.nan_to_num(M['v']);ok&=np.isfinite(M['o'][:,0]);return u[ok],{q:x[ok] for q,x in M.items()},vol[ok]
def maat(c):
    # risicomaat: 1% / dagbeweging (14 dagen, minstens de helft van de mediaan over 250 dagen), alleen verleden
    r=np.zeros(len(c));r[1:]=np.diff(np.log(c));s=pd.Series(r).rolling(14).std().shift(1);m=s.rolling(250,min_periods=60).median();return (.01/np.maximum(s,m/2)).to_numpy()
def ruis(D,N,vm,ks):
    # regel 1. ks: lijst kosten heen en terug. Geeft per kostenniveau dagresultaat (deel van de positie) en aantal trades
    u,M,_=D;o,h,l,c,v=(M[q] for q in 'ohlcv');n,nb=c.shape;mk=np.arange(6,nb,6);tp=(h+l+c)/3;w=np.maximum(v,1);vw=np.cumsum(tp*w,1)/np.cumsum(w,1)
    mv=np.abs(c[:,mk-1]/o[:,:1]-1);sg=pd.DataFrame(mv).rolling(N).mean().shift(1).to_numpy();pc=np.r_[np.nan,c[:-1,-1]];R=np.zeros(n);T=np.zeros(n)
    for d in range(N+1,n):
        hi=max(o[d,0],pc[d])*(1+vm*sg[d]);lo=min(o[d,0],pc[d])*(1-vm*sg[d]);p=0;e=0.
        for a,i in enumerate(mk):
            x=c[d,i-1]
            if p==1 and x<max(hi[a],vw[d,i-1]) or p==-1 and x>min(lo[a],vw[d,i-1]):R[d]+=p*(o[d,i]/e-1);p=0
            if p==0:
                q=1 if x>hi[a] else -1 if x<lo[a] else 0
                if q:p=q;e=o[d,i];T[d]+=1
        if p:R[d]+=p*(c[d,-1]/e-1)
    return [R-T*k for k in ks],T
def laatste(D,soort,ks):
    u,M,vol=D;o,c=M['o'],M['c'];nb=c.shape[1];pc=np.r_[np.nan,c[:-1,-1]];s=np.sign((c[:,5] if soort=='a' else c[:,nb-7])/pc-1);s=np.where(np.isfinite(s)&vol,s,0);r=s*(c[:,-1]/o[:,nb-6]-1);return [r-(s!=0)*k for k in ks],np.abs(s)
def orb(D,ks,doel=10):
    # regel 3: inzet = 1% risico, hoogstens 4x hefboom; bij twijfel eerst de stop
    u,M,_=D;o,h,l,c=(M[q] for q in 'ohlc');n,nb=c.shape;R=np.zeros(n);W=np.zeros(n)
    for d in range(n):
        s=np.sign(c[d,0]-o[d,0]);e=o[d,1];st=l[d,0] if s>0 else h[d,0];ds=(e-st)*s
        if s==0 or ds<=0:continue
        A=(l[d,1:]<=st) if s>0 else (h[d,1:]>=st);tp=e+s*doel*ds;B=(h[d,2:]>=tp) if s>0 else (l[d,2:]<=tp);i=np.argmax(A)+1 if A.any() else 9999;j=np.argmax(B)+2 if B.any() else 9999
        x=(st if i==1 else (min(st,o[d,i]) if s>0 else max(st,o[d,i]))) if i<=j and i<9999 else tp if j<9999 else c[d,-1]
        w=min(4,.01/(ds/e));W[d]=w;R[d]=w*s*(x/e-1)
    return [R-W*k for k in ks],(W>0)*1.
def nacht(d,n,D,ks):
    # regel 4: instap 18:05 New York, uit op de laatste balk voor de beursopening; b = alleen na een dalende beursdag
    z,a,_=SES[n];tn=tijd(d,'America/New_York');m=np.asarray(tn.hour*60+tn.minute);i=np.where((m>=1085)&(m<1200))[0];dg=np.asarray(tn.tz_localize(None).normalize().as_unit('s').asi8)//DAG;_,f=np.unique(dg[i],return_index=True);i=i[f]
    u,M,_=D;c=M['c'][:,-1];rt=np.r_[0,c[1:]/c[:-1]-1];tl=tijd(d,z);ml=np.asarray(tl.hour*60+tl.minute);dl=np.asarray(tl.tz_localize(None).normalize().as_unit('s').asi8)//DAG;op=np.where((ml>=a)&(ml<a+30))[0];_,g=np.unique(dl[op],return_index=True);op=op[g];dop=dl[op];ix={x:y for y,x in enumerate(u)}
    ra=np.zeros(len(u));rb=np.zeros(len(u));ta=np.zeros(len(u));tb=np.zeros(len(u));tt=d['t']
    for q in i:
        e=np.searchsorted(op,q)
        if e>=len(op) or tt[op[e]]-tt[q]>20*3600:continue
        y=ix.get(dop[e])
        if y is None or y==0:continue
        r=d['c'][op[e]-1]/d['o'][q]-1;ra[y]=r;ta[y]=1
        if rt[y-1]<0:rb[y]=r;tb[y]=1
    return ([ra-ta*k for k in ks],ta),([rb-tb*k for k in ks],tb)
def daag(n):
    d=laad(U,n,'D');t=np.asarray((pd.to_datetime(d['t'],unit='s',utc=True).tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).normalize().as_unit('s').asi8)//DAG;k=((t+4)%7<6)&((t+4)%7>0);return pd.DataFrame({q:d[q][k] for q in 'ohlc'},index=t[k]).loc[lambda x:~x.index.duplicated(keep='last')]
def positie(c,p,n,ks):
    # dagpositie p (bekend op slot van dag i) verdient de koersverandering van dag i+1; kosten bij wijziging, nachtrente per nacht (weekend 3 nachten)
    r=c.pct_change().fillna(0);q=p.shift(1).fillna(0);s=q.diff().abs().fillna(q.abs());ng=pd.Series(np.r_[1,np.diff(c.index)],c.index).clip(1,4);sw=np.where(q>0,SW[n][0],SW[n][1])*q.abs()*ng;return [(q*r-s*k/2-sw).to_numpy() for k in ks],s.to_numpy()
def dip(n,ks):
    x=daag(n);c=x.c;g=c.diff();up=g.clip(lower=0).ewm(alpha=.5,adjust=False).mean();dn=(-g.clip(upper=0)).ewm(alpha=.5,adjust=False).mean();rs=100*up/(up+dn);m2=c.rolling(200).mean();m5=c.rolling(5).mean();p=np.zeros(len(c));h=0
    for i in range(len(c)):
        if h and c.iloc[i]>m5.iloc[i]:h=0
        elif not h and rs.iloc[i]<10 and c.iloc[i]>m2.iloc[i]:h=1
        p[i]=h
    s=.01/c.pct_change().ewm(com=60,min_periods=60).std();w=pd.Series(p,c.index);w=w*s.where((w.diff()>0)).ffill().fillna(0);return c.index.to_numpy(),*positie(c,w,n,ks)
def trend(n,ks):
    c=daag(n).c;s=sum(np.sign(c/c.shift(k)-1) for k in (21,63,252))/3;v=c.pct_change().ewm(com=60,min_periods=60).std();w=(s*.01/v);w=w.where(s.diff()!=0).ffill().fillna(0);return c.index.to_numpy(),*positie(c,w,n,ks)
def obl(n,b,ks):
    c=daag(n).c;y=daag(b).c.reindex(c.index).ffill();a=np.sign(c/c.shift(252)-1);e=np.sign(y/y.shift(252)-1);s=pd.Series(np.where((a>0)&(e>0),1,np.where((a<0)&(e<0),-1,0)),c.index);v=c.pct_change().ewm(com=60,min_periods=60).std();w=(s*.01/v).where(s.diff()!=0).ffill().fillna(0);return c.index.to_numpy(),*positie(c,w,n,ks)
def rente(n,ks):
    c=daag(n).c;u=daag('US10').c.reindex(c.index).ffill();f={'EURUSD':'BUND','GBPUSD':'GILT'}.get(n);x=u/u.shift(63)-1
    if f:y=daag(f).c.reindex(c.index).ffill();x=x-(y/y.shift(63)-1)
    s=np.sign(x)*(-1 if n=='USDJPY' else 1);v=c.pct_change().ewm(com=60,min_periods=60).std();w=(s*.01/v).where(s.diff()!=0).ffill().fillna(0);return c.index.to_numpy(),*positie(c,w,n,ks)
def fix(n,ks):
    # regel 8: dollar kopen/verkopen in vier tijdvakken; plaatselijke tijd per fixing
    d=laad(U,n);t=d['t'];NYt=tijd(d,'America/New_York');dg=np.unique(np.asarray(NYt.tz_localize(None).normalize().as_unit('s').asi8)//DAG);S=-1 if n.endswith('USD') else 1
    def op(z,m,schuif=0):
        x=pd.DatetimeIndex(pd.to_datetime((dg+schuif)*DAG,unit='s')).tz_localize(z)+pd.Timedelta(minutes=0);x=pd.to_datetime(pd.DatetimeIndex(pd.to_datetime((dg+schuif)*DAG+m*60,unit='s'))).tz_localize(z,ambiguous='NaT',nonexistent='NaT').tz_convert('UTC');s=np.where(x.isna(),-1,x.as_unit('s').asi8);i=np.searchsorted(t,s);i=np.minimum(i,len(t)-1);return np.where((s>0)&(np.abs(t[i]-s)<=900),i,-1)
    W={'8a':(op('America/New_York',1080,-1),op('Asia/Tokyo',595),1),'8b':(op('Asia/Tokyo',595),op('America/New_York',120),-1),'8c':(op('America/New_York',120),op('Europe/Berlin',855),1),'8d':(op('Europe/London',960),op('America/New_York',1010),-1)};out={}
    for k,(i,j,s) in W.items():
        g=(i>=0)&(j>i);r=np.where(g,s*S*(d['o'][j]/d['o'][i]-1),0);out[k]=(dg,[r-g*x for x in ks],g*1.)
    return out
def werk(n):
    k0=kosten(U,n);ks=[k0*K[x] for x in K];uit={}
    if n in SES:
        d=laad(U,n);D=dagen(d,n);w=maat(D[1]['c'][:,-1]);z=lambda x:([np.nan_to_num(r*w) for r in x[0]],x[1]);u=D[0]
        for a,N,v in (('1a',14,1),('1b',90,1.5)):uit[a]=(u,*z(ruis(D,N,v,ks)))
        if n in IX or n in GR['Olie']:
            uit['2a']=(u,*z(laatste(D,'a',ks)));uit['2b']=(u,*z(laatste(D,'b',ks)));uit['3']=(u,*orb(D,ks))
        if n in GR['VS']+GR['Europa']:a,b=nacht(d,n,D,ks);uit['4a']=(u,*z(a));uit['4b']=(u,*z(b))
    if n in IX:uit['5']=dip(n,ks);uit['9a']=obl(n,'BUND' if n in GR['Europa'] else 'US10',ks)
    uit['6']=trend(n,ks)
    if n in ('EURUSD','GBPUSD','USDJPY'):uit['9b']=rente(n,ks)
    if n in list(FX)[:7]:uit.update(fix(n,ks))
    return n,k0,uit
if __name__=='__main__':
    L=list(IX)+GR['Energie']+list(FX)
    with mp.Pool(4) as P:R=P.map(werk,L,chunksize=1)
    pickle.dump({n:(k,u) for n,k,u in R},open(sys.argv[2],'wb'));print('klaar',len(R))
