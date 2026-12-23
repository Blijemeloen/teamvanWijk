# Ronde 112 G: rond bedrijfscijfers, en sterk tegen zwak. python3 -I mini/g_cijfers.py <dag.npz van g_dag.py[,nog een]> <announcements.parquet (ZipLime)> <5_US500.npz> <map met FTMO-aandelen> kies|controle [naam]
# Alles marktneutraal met US500 ertegenover, gelijk risico per aandeel (1 / eigen dagbeweging t.o.v. US500 over 60 dagen). Dagreeksen per regel, dus overlappende trades tellen niet dubbel in de t.
import sys,os,glob,numpy as np,pandas as pd
F,A,Z,FT,doe=sys.argv[1:6];Q=[np.load(f) for f in F.split(',')];dg=np.unique(np.concatenate([q['dag'] for q in Q]));sym=[];rijen=[]
for q in Q: # meer tabellen mag (S&P 500, plus de FTMO-aandelen die daar niet in zitten); bij dubbel telt de eerste
    k=np.searchsorted(dg,q['dag'])
    for i,s in enumerate(q['sym']):
        if s in sym:continue
        x=np.full((3,len(dg)),np.nan);x[0,k],x[1,k],x[2,k]=q['o'][i],q['t'][i],q['c'][i];sym.append(str(s));rijen.append(x)
sym=np.array(sym);D=pd.to_datetime(dg.astype(str));O,T,C=np.array(rijen).transpose(1,0,2);nS,nD=C.shape;ftmo=np.isin(sym,[os.path.basename(f)[:-8] for f in glob.glob(FT+'/*.parquet')])
z=np.load(Z);t=pd.to_datetime(z['t'],unit='s',utc=True).tz_convert('America/New_York');m=np.asarray(t.hour*60+t.minute);d=pd.DatetimeIndex(t.tz_localize(None)).normalize();pr=lambda k,x:pd.Series(z[x][m==k],d[m==k]).groupby(level=0).last().reindex(D).to_numpy()
UO,UT,UC=pr(570,'o'),pr(600,'o'),pr(955,'c') # US500 om 09:30, 10:00 en het slot; halve beursdagen hebben geen 15:55-balk
UC=np.where(np.isfinite(UC),UC,pr(775,'c'));L=np.log;C1=np.full_like(C,np.nan);C1[:,1:]=C[:,:-1];U1=np.r_[np.nan,UC[:-1]]
heel=lambda x:np.where(np.abs(x)<.45,x,np.nan) # splitsing of fout: weg
nacht=heel(L(O/C1))-L(UO/U1);dag=heel(L(C/C1))-L(UC/U1);van10=heel(L(C/T))-L(UC/UT);sig=pd.DataFrame(dag.T).rolling(60,min_periods=40).std().shift(1).to_numpy().T
a=pd.read_parquet(A,columns=['cik','ticker','first_tradeable_session','announced_at']);a['ticker']=a.ticker.replace({'BRK.A':'BRK.B'});a['s']=pd.to_datetime(a.first_tradeable_session);cik=a[a.ticker.isin(sym)].sort_values('s').groupby('ticker').cik.last();a=a[a.cik.isin(cik)];naar={c:k for k,c in cik.items()};a['n']=a.cik.map(naar)
a=a[a.s>='2016-04-01'].drop_duplicates(['n','s']);ix={s:i for i,s in enumerate(sym)};dx={x:i for i,x in enumerate(D)};E=np.array([(ix[n],dx[s]) for n,s in zip(a.n,a.s) if s in dx]);print(len(E),'cijfermomenten van',len(set(E[:,0])),'aandelen, FTMO',int(ftmo[E[:,0]].sum()))
NCH=np.r_[1,np.diff(D.values).astype('timedelta64[D]').astype(int)].astype(float) # nachten sinds de vorige beursdag
def reeks(ev,sg,in_,H,ftm=False,voor=None):
    # per kostensoort een dagreeks; in_: '10' = 10:00 op de dag zelf, 'slot' = slot van die dag, 'voor' = slot van 'voor' dagen eerder tot en met H (0 = laatste slot vóór de cijfers, 1 = eerste slot erna)
    R=np.zeros((3,nD));n=0
    for (i,j),s in zip(ev,sg):
        if ftm and not ftmo[i]:continue
        w=sig[i,j if voor is None else j-voor] if j-(voor or 0)>0 else np.nan
        if not np.isfinite(w) or w<=0:continue
        w=min(1/w,200)
        if voor is None:a0,b=j+1,j+H
        else:a0,b=j-voor,j-1+H
        if b>=nD or a0<1:continue
        x=dag[i,a0:b+1];eerste=van10[i,j] if in_=='10' else 0.
        if not (np.isfinite(x).all() and np.isfinite(eerste)):continue
        R[:,j]+=s*w*eerste
        R[:,a0:b+1]+=s*w*x-w*2.2e-4*NCH[a0:b+1];n+=1;uit=b;R[:,uit]-=w*np.array([4.8,9.6,14.4])*1e-4
    return R,n
def stat(R,a,b):k=(D.year>=a)&(D.year<=b)&(D>='2016-06-01');x=R[k];return x.mean()/x.std()*252**.5 if x.std()>0 else 0
def rij(naam,f,jr=(2016,2019,2022)):
    R,n=f(False);Q,nf=f(True);a,m_,b=jr;Y=b-a+.6;t=[stat(r,a,b)*Y**.5 for r in R];tf=stat(Q[1],a,b)*Y**.5;print(f'{naam:44s} n {n:5d} | t echt/hoog/x3 {t[0]:5.1f} {t[1]:5.1f} {t[2]:5.1f} | Sharpe hoog {stat(R[1],a,m_):5.2f} / {stat(R[1],m_+1,b):5.2f} | FTMO n {nf:4d} t hoog {tf:5.1f}',flush=True);return t[1]
gr=nacht[E[:,0],E[:,1]]/sig[E[:,0],E[:,1]];kj=(D[E[:,1]].year<=2022)&(E[:,1]<np.searchsorted(D,pd.Timestamp('2022-12-01')))
def g1(k,dr,in_,H):g=k&(np.abs(gr)>=dr);return lambda f:reeks(E[g],np.sign(gr[g]),in_,H,f)
def g2(k,v,H):return lambda f:reeks(E[k],np.ones(int(k.sum())),'voor',H,f,v)
def g3(L_,stap):
    P=np.where(ftmo[:,None],C,np.nan);S=np.full_like(C,np.nan);S[:,L_:]=L(P[:,L_:]/P[:,:-L_]);W=np.zeros((nS,nD));h=np.zeros(nS)
    for j in range(nD):
        if (stap=='week' and D[j].weekday()==0) or (stap=='maand' and j and D[j].month!=D[j-1].month):
            x=np.where(np.isfinite(S[:,j-1])&np.isfinite(sig[:,j-1]),S[:,j-1],np.nan) if j else np.full(nS,np.nan);g=np.flatnonzero(np.isfinite(x));h=np.zeros(nS)
            if len(g)>=20:o=g[np.argsort(x[g])];h[o[-5:]]=1/sig[o[-5:],j-1];h[o[:5]]=-1/sig[o[:5],j-1]
        W[:,j]=h
    om=np.abs(np.diff(W,axis=1,prepend=0)).sum(0);return np.array([(W*np.nan_to_num(dag)).sum(0)-om*k/2*1e-4-np.abs(W).sum(0)*1.1e-4*NCH for k in (3.8,7.6,11.4)])
if doe=='kies':
    TT=[]
    for in_ in ('10','slot'):
        for dr in (1,2,4):
            for H in (1,3,10,20):TT.append(rij(f'G1 na de cijfers, reactie {dr}x, vanaf {in_}, {H} dg',g1(kj,dr,in_,H)))
    for v in (1,3,5,10):
        for H in (0,1):TT.append(rij(f'G2 {v} dagen ervoor kopen, uit '+('ervoor' if H==0 else 'erna'),g2(kj,v,H)))
    for L_ in (21,63,126,252):
        for s in ('week','maand'):
            R=g3(L_,s);t_=[stat(r,2016,2022)*6.6**.5 for r in R];TT.append(t_[1]);print(f'G3 sterk tegen zwak {L_//21:2d} mnd, elke {s:5s}'.ljust(44),'t echt/hoog/x3 %5.1f %5.1f %5.1f'%tuple(t_),'| Sharpe hoog %5.2f / %5.2f'%(stat(R[1],2016,2019),stat(R[1],2020,2022)))
    print('versies',len(TT),'hoogste t %.1f'%max(TT),'laagste %.1f'%min(TT))
