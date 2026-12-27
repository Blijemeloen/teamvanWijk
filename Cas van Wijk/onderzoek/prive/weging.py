# Ronde 151: nieuws en cijfers als weging (1,5 / 1 / 0,5 keer de inzet) van sweep, zwak slot en goudtrend. weging.py kies | weging.py controle <naam> [<naam> ...]   (TVW_DATA zoals in basis.py, met ook nieuws/ (nieuws.py haal), pos/ (posities.py), fund/ en vol/)
# 'kies' laat alleen de jaren zien waarop gekozen wordt; 'controle' opent de latere jaren van de genoemde signalen
import sys
from basis import *
_a=sys.argv;sys.argv=['x',S+'h4',S+'h1',S+'sweep',S+'vol'];import verbeter as V;sys.argv=_a
import nieuws as NW,zwakslot as ZS,pandas as pd
from concurrent.futures import ProcessPoolExecutor as PP
M=S+'nieuws';MX=22000;ALLE=np.arange(MX);dn=lambda s:int(np.datetime64(s,'D').astype(int));EIND=dn('2026-11-30')
# ---------- de drie bronnen van winst per dag, 2007 tot en met november 2026
D1=dn('2007-01-01');N1=EIND-D1+1;NU=D0-D1 # NU = plaats van 1-1-2016
def _goud():
    import io,contextlib;h,m=K.H1,K.M15;u=np.zeros((2,N1));u[0,NU:],u[1,NU:]=X['goud_uur'][:N1-NU],X['goud_dag'][:N1-NU]
    K.H1,K.M15=S+'h1oud',S+'m15oud'
    with contextlib.redirect_stdout(io.StringIO()):L=(K.uurtrend('GOUD',48,4,2/.875,1.2e-4,3e-5,1.7e-4),K.dagmand(['GOUD'],False,1e-4,1.7e-4,0))
    K.H1,K.M15=h,m
    for i,(d,r)in enumerate(L):k=np.arange(d,d+len(r));z=(k>=D1)&(k<D0);u[i,k[z]-D1]=r[z]
    return u
def _slot():
    R=np.load(S+'slot.npz')['R'][:,:N1,0];inst=np.zeros(R.shape,int)
    for i,n in enumerate(ZS.VS):
        for t in ZS.dagen(S+'npz',n)[1]:
            a=int(t[0])-D1;b=(int(t[2])if len(t)>3 else EIND)-D1
            if b>=0:inst[i,max(a,0):b+1]=int(t[0])
    return R,inst
GOUD=bewaard('goud07',_goud);SLOT,INST=bewaard('slot07',_slot);TR=bewaard('meer',V.sweeps);sg=[X['goud_uur'].std(),X['goud_dag'].std()];g0=.5*(GOUD[0]/sg[0]+GOUD[1]/sg[1]);sc=X['crypto'].std();ss=SLOT[:,NU:].mean(0).std();sG=g0[NU:].std()
sweep_=lambda w=None:np.r_[np.zeros(NU),V.robot(TR,w=w)][:N1];goud_=lambda w=1.:g0*w;slot_=lambda s=None:(SLOT if s is None else SLOT*(1+.5*s[INST])).mean(0)
BASIS={'sweep':sweep_(),'goud':goud_(),'slot':slot_()};heel=lambda **w:(lambda q:2*q['sweep']/sc+q['goud']+q['slot']/ss*sG)({**BASIS,**w})
def maand30(r,v=.30):
    a,b=0.,.2
    for _ in range(40):
        c=(a+b)/2
        if(c*r).min()<=-1 or -val(c*r)>v:b=c
        else:a=c
    return 100*(np.prod(1+a*r)**(30.4375/len(r))-1)
# ---------- signalen per dag: +1 gunstig, -1 ongunstig, 0 niet bekend
def _signalen():
    U={};n,s=NW.koppen(M);laatst=int(np.flatnonzero(n)[-1]);t=lambda k:NW.som(s,k)/np.maximum(NW.som(n,k),1);weg=(ALLE>laatst+1)|(ALLE<dn('2014-01-01'))
    for k in(7,3,14):U[f'N1:{k}']=np.where(weg,0,np.sign(t(k)-t(90)))
    for k in(3,1,7):U[f'N2:{k}']=np.where(weg,0,np.where(NW.som(n,k)/k>NW.som(n,90)/90,1,-1))
    f=NW.vul(NW.fng(M),3)
    for k in(30,14,60):
        u=np.zeros(MX)
        for d in range(dn('2018-02-01')+k+1,EIND+1):u[d]=np.sign(f[d-1]-f[d-1-k:d-1].mean())
        U[f'N3:{k}']=np.nan_to_num(u)
    x=NW.vul(NW.sf(M));e=NW.vul(NW.epu(M));z=[NW.zondag(int(d))for d in ALLE]
    for k in(365,180,730):
        u=np.zeros(MX);w=np.zeros(MX);E7=np.full(MX,np.nan)
        for d in range(D1-800,EIND+1):E7[d]=e[d-8:d-1].mean()
        for d in range(D1-60,EIND+1):q=z[d];u[d]=1 if x[q]<np.median(x[q-k:q])else-1;w[d]=1 if E7[d]>np.nanmedian(E7[d-k:d])else-1
        U[f'N4:{k}'],U[f'N5:{k}']=u,w
    for k in(60,30,120):
        u=np.zeros(MX);v=np.zeros(MX)
        for d in range(D1-60,EIND+1):q=z[d-1];u[d]=1 if x[q-6:q+1].mean()<x[q-k+1:q+1].mean()else-1;q=z[d];v[d]=1 if x[q]>x[q-k+1:q+1].mean()else-1 # goud: servertijd, dus een dag eerder
        U[f'N6:{k}'],U[f'N8:{k}']=u,v
    F=NW.fed(M);u=np.zeros(MX)
    for i in range(1,len(F)):u[F[i][0]+1:(F[i+1][0]+1 if i+1<len(F)else MX)]=-np.sign(F[i][1]-F[i-1][1])
    U['N7:0']=u;vx,v3=NW.cboe(M,'vix'),NW.cboe(M,'vix3m')
    for naam,y in(('K4',vx),('K5',vx/v3)):
        a=np.flatnonzero(y==y);b=y[a]
        for k in(252,126,504):
            u=np.zeros(MX);j=np.searchsorted(a,ALLE)-1
            for d in range(D1,EIND+1):
                if j[d]>=k:u[d]=1 if b[j[d]]>np.median(b[j[d]-k:j[d]])else-1
            U[f'{naam}:{k}']=u
    return U
SIG=bewaard('signalen',_signalen)
def _uitleg():
    U={}
    for w in('koers','gebeurtenis'):
        n,s=NW.koppen(M,w);laatst=int(np.flatnonzero(n)[-1]);t=lambda k:NW.som(s,k)/np.maximum(NW.som(n,k),1);U[f'N1{w}:7']=np.where((ALLE>laatst+1)|(ALLE<dn('2014-01-01')),0,np.sign(t(7)-t(90)))
    n,s=NW.koppen(M);laatst=int(np.flatnonzero(n)[-1]);t=lambda k:NW.som(s,k)/np.maximum(NW.som(n,k),1)
    for k in(60,180):U[f'N1norm{k}:7']=np.where((ALLE>laatst+1)|(ALLE<dn('2014-01-01')),0,np.sign(t(7)-t(k)))
    return U
SIG.update(bewaard('uitleg',_uitleg));KOERSV={n:V.dagslot(n)for n in TR}
def utc(t):return pd.to_datetime(np.asarray(t)-25200,unit='s').tz_localize('America/New_York',ambiguous=np.zeros(len(t),bool),nonexistent='shift_forward').as_unit('s').asi8.astype(float)
TIJD={n:(utc([q[0]for q in TR[n]]),utc([q[7]for q in TR[n]]),np.array([q[2]for q in TR[n]]))for n in TR};POS={n:np.load(f'{S}pos/pos_{n}.npy')for n in TR};FU={n:np.load(f'{S}fund/{n}.npy')for n in TR}
def _op(a,k,t):i=np.searchsorted(a[:,0],t,'right')-1;v=np.where((i>=0)&(t-a[np.maximum(i,0),0]<7200),a[np.maximum(i,0),k],np.nan);return i,v
def _gem(a,k,i,m):c=np.r_[0,np.nancumsum(a[:,k])];n=np.r_[0,np.cumsum(~np.isnan(a[:,k]))];j=np.maximum(i-m,0);return np.where(i>=m,(c[np.maximum(i,0)]-c[j])/np.maximum(n[np.maximum(i,0)]-n[j],1),np.nan)
def label(naam,n,te,ts,kant):
    """signaal per trade van munt n: te = instap, ts = begin van de sweepkaars (UTC), kant = +1 koop, -1 verkoop"""
    s,k=naam.split(':');k=int(k);u=(te//86400).astype(int)
    if s in('N1mee','N3mee'):return SIG[f'{s[:2]}:{k}'][u]*kant
    if s in('N1tegen','N3tegen'):return-SIG[f'{s[:2]}:{k}'][u]*kant
    if s=='N2':return SIG[f'N2:{k}'][u]
    if s.startswith('N1')and s.endswith('tegen'):return-SIG[f'{s[:-5]}:{k}'][u]*kant
    if s=='Ptegen': # zelfde idee zonder nieuws: koers van de laatste k dagen tegen het gemiddelde tempo van 90 dagen (slot van gisteren)
        d,c=KOERSV[n];i=np.searchsorted(d,u)-1;g=i>=90;i=np.maximum(i,90);return np.where(g,-np.sign(np.log(c[i]/c[i-k])/k-np.log(c[i]/c[i-90])/90)*kant,0.)
    if s=='K1':return np.nan_to_num(-np.sign(_op(POS[n],1,te)[1]-_op(POS[n],1,ts)[1]))
    if s=='K2':i,v=_op(POS[n],2,te);return np.nan_to_num(-np.sign(v-_gem(POS[n],2,i,24*k))*kant)
    if s=='K3':
        a=FU[n];i=np.searchsorted(a[:,0],te,'right');c=np.r_[0,np.cumsum(a[:,1])];ok=i>=3*k;j=np.maximum(i,3*k);j=np.minimum(j,len(a));return np.where(ok,-np.sign((c[j]-c[j-3])/3-(c[j]-c[j-3*k])/(3*k))*kant,0.)
    L=[label(x,n,te,ts,kant)for x in('N2:3','K1:0','K2:30','K3:30')];w=sum(np.abs(x)>0 for x in L);return sum(L)/np.maximum(w,1) # meter
def dagsig(naam):
    if naam=='meterslot:0':L=[SIG[x]for x in('N4:365','N5:365','K4:252','K5:252')]
    elif naam=='metergoud:0':L=[SIG[x]for x in('N6:60','N7:0')]
    else:return SIG[naam]
    w=sum(np.abs(x)>0 for x in L);return sum(L)/np.maximum(w,1)
def reeks(bron,naam,lo,hi,schuif=0):
    """dagreeks van de bron met weging; schuif = hetzelfde signaal zoveel dagen verzet binnen lo..hi (rond)"""
    if bron=='sweep':
        w={}
        for n,(te,ts,kant)in TIJD.items():
            a=te.copy();m=(te>=lo*86400)&(te<(hi+1)*86400);L=(hi+1-lo)*86400
            if schuif:a[m]=lo*86400+(te[m]-lo*86400+schuif*86400)%L
            w[n]=1+.5*np.where(m|(schuif==0),label(naam,n,a,a-(te-ts),kant),0)
        return sweep_(w)
    s=dagsig(naam)
    if schuif:s=s.copy();s[lo:hi+1]=np.roll(s[lo:hi+1],schuif)
    return goud_(1+.5*s[D1:EIND+1])if bron=='goud'else slot_(s)
J_=lambda a,b:(dn(f'{a}-01-01'),dn(f'{b}-12-31'));SW=(J_(2016,2018),J_(2019,2021));LG=(J_(2007,2015),J_(2016,2021));PO=((dn('2020-09-01'),dn('2022-02-28')),(dn('2022-03-01'),dn('2023-08-31')))
PROEF={'N1mee:7':('sweep',SW,'toon van de koppen mee'),'N1tegen:7':('sweep',SW,'toon van de koppen tegen'),'N2:3':('sweep',SW,'veel nieuws'),'N3mee:30':('sweep',(J_(2018,2019),J_(2020,2021)),'Fear & Greed mee'),'N3tegen:30':('sweep',(J_(2018,2019),J_(2020,2021)),'Fear & Greed tegen'),'K1:0':('sweep',PO,'open posities gedaald'),'K2:30':('sweep',PO,'menigte aan de andere kant'),'K3:30':('sweep',(J_(2020,2020),J_(2021,2021)),'funding aan de goede kant'),'metersweep:0':('sweep',SW,'meter sweep (N2 K1 K2 K3)'),'N4:365':('slot',LG,'sombere kranten'),'N5:365':('slot',LG,'onzekerheid in kranten'),'K4:252':('slot',LG,'VIX hoog'),'K5:252':('slot',(J_(2010,2015),J_(2016,2021)),'VIX hoog tegen VIX3M'),'meterslot:0':('slot',LG,'meter zwak slot (N4 N5 K4 K5)'),'N6:60':('goud',LG,'nieuwstoon daalt'),'N7:0':('goud',LG,'taal van de Fed soepeler'),'metergoud:0':('goud',LG,'meter goud (N6 N7)')}
stuk=lambda r,a,b:r[max(a,D1)-D1:min(b,EIND)-D1+1]
def indexlang(s):
    """N8: de vier indexen lang zolang s > 0, 1% dagbeweging risico, slot 15.55 uur New York, kosten en rente van zwakslot.py"""
    r=np.zeros(N1)
    for dg,p,v,k,sw in PRIJS['index']:
        q=np.where((s[dg]>0)&(v>0),.01/np.where(v>0,v,1),0);x=np.zeros(len(dg));x[1:]=q[:-1]*(p[1:]/p[:-1]-1)-q[:-1]*sw*np.diff(dg);x-=np.abs(np.diff(np.r_[0,q]))*k/2;m=(dg>=D1)&(dg<=EIND);r[dg[m]-D1]+=x[m]/4
    return r
def goudlang(s):
    """N9: goud lang zolang s > 0, 1% dagbeweging risico, dagslot in servertijd"""
    dg,p,v=PRIJS['goud'];q=np.where((s[dg]>0)&(v>0),.01/np.where(v>0,v,1),0);x=np.zeros(len(dg));x[1:]=q[:-1]*(p[1:]/p[:-1]-1)-q[:-1]*1.7e-4*np.diff(dg);x-=np.abs(np.diff(np.r_[0,q]))*.9e-4;r=np.zeros(N1);m=(dg>=D1)&(dg<=EIND);r[dg[m]-D1]=x[m];return r
def _prijs():
    L=[];sl=lambda dg,c:pd.Series(np.log(c)).diff().rolling(14).std().to_numpy()
    for n in ZS.VS:
        d=ZS.laad(S+'npz',n);T=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert(ZS.SES[n][0]);i=np.flatnonzero(np.asarray(T.hour*60+T.minute)==955);dg=(np.asarray(T.tz_localize(None).normalize().as_unit('s').asi8)//86400)[i];i=i[(dg+3)%7<5];dg=dg[(dg+3)%7<5];p=d['o'][i];L.append((dg,p,np.nan_to_num(sl(dg,p)),ZS.kosten(S+'npz',n),ZS.SW[n][0]))
    a=np.concatenate([np.fromfile(f'{S}{m}/GOUD.bin','<f8').reshape(-1,5)for m in('h1oud','h1')]);a=a[np.argsort(a[:,0],kind='stable')];a=a[np.r_[True,np.diff(a[:,0])>0]];d=(a[:,0]//86400).astype(int);e=np.flatnonzero(np.r_[np.diff(d)>0,True]);z=(d[e]+3)%7<5;e=e[z];return dict(index=L,goud=(d[e],a[e,4],np.nan_to_num(sl(d[e],a[e,4]))))
PRIJS=bewaard('prijs',_prijs)
def _los(a):f,s,lo,hi,zaad=a;s=s.copy();s[lo:hi+1]=np.roll(s[lo:hi+1],int(np.random.default_rng(zaad).integers(60,hi-lo-60)));return sharpe(stuk((indexlang if f=='N8'else goudlang)(s),lo,hi))
def _schuif(a):naam,lo,hi,zaad=a;b=PROEF[naam][0];d=int(np.random.default_rng(zaad).integers(60,hi-lo-60));return sharpe(stuk(reeks(b,naam,lo,hi,d),lo,hi))
def proef(naam,pool,ramen,n=500):
    b,_,uitleg=PROEF[naam];r=reeks(b,naam,0,0);lo,hi=ramen[0][0],ramen[-1][1];h=[(sharpe(stuk(BASIS[b],*w)),sharpe(stuk(r,*w)))for w in ramen];t=(sharpe(stuk(BASIS[b],lo,hi)),sharpe(stuk(r,lo,hi)));k=np.array(list(pool.map(_schuif,[(naam,lo,hi,z)for z in range(n)],chunksize=12)));beter=100*(k<t[1]).mean();a=max(lo,D0);m=(maand30(stuk(heel(),a,hi)),maand30(stuk(heel(**{b:r}),a,hi)))
    return h,t,beter,m,r
if __name__=='__main__':
    print('controle: rekening zonder weging bij 30% val',round(maand30(heel()[NU:]),2),'% per maand in het dagmodel; signalen gunstig in % van de dagen 2016-2021:',{k:int(round(100*(SIG[k][D0:dn('2022-01-01')]>0).mean()))for k in SIG if k.endswith((':7',':3',':30',':365',':60',':0',':252'))})
    with PP(4)as pool:
        if sys.argv[1]=='kies':
            print(f'{"proef":44} Sharpe van de bron zonder -> met weging: helft 1 | helft 2 | samen; beter dan x% van 500 verschoven; rekening per maand bij 30% val')
            for naam,(b,ramen,uitleg)in PROEF.items():
                h,t,beter,m,_=proef(naam,pool,ramen);eis=97.5 if naam[:2]in('N1','N3')else 95;ok=h[0][1]>h[0][0]and h[1][1]>h[1][0]and beter>=eis and m[1]>m[0]
                print(f'{b+" "+naam+" "+uitleg:44} {h[0][0]:.2f}->{h[0][1]:.2f} | {h[1][0]:.2f}->{h[1][1]:.2f} | {t[0]:.2f}->{t[1]:.2f}; {beter:.0f}%; {m[0]:.1f}->{m[1]:.1f}',' GESLAAGD'if ok else'',flush=True)
            for f,sig,uitleg in(('N8','N8:60','vier indexen lang bij goede nieuwstoon'),('N9','N7:0','goud lang na soepeler taal van de Fed')):
                g=indexlang if f=='N8'else goudlang;r=g(SIG[sig]);lo,hi=LG[0][0],LG[1][1];k=np.array(list(pool.map(_los,[(f,SIG[sig],lo,hi,z)for z in range(500)],chunksize=25)));print(f'{f} {uitleg:40} Sharpe 2007-2015 {sharpe(stuk(r,*LG[0])):.2f} | 2016-2021 {sharpe(stuk(r,*LG[1])):.2f} (eis 0,5 en 0,5); beter dan {100*(k<sharpe(stuk(r,lo,hi))).mean():.0f}%; altijd lang {sharpe(stuk(g(np.ones(MX)),*LG[0])):.2f} | {sharpe(stuk(g(np.ones(MX)),*LG[1])):.2f}')
        if sys.argv[1]=='uitleg': # waar komt N1 (tegen de koppen in) vandaan? alleen de jaren waarop gekozen is
            for naam,u in(('N1tegen:7','zoals in het plan'),('N1tegen:3','3 dagen'),('N1tegen:14','14 dagen'),('N1norm60tegen:7','tegen 60 dagen'),('N1norm180tegen:7','tegen 180 dagen'),('N1koerstegen:7','alleen koerswoorden'),('N1gebeurtenistegen:7','alleen gebeurtenissen'),('Ptegen:7','alleen de koers, geen nieuws'),('Ptegen:3','koers 3 dagen'),('Ptegen:14','koers 14 dagen')):
                PROEF[naam]=('sweep',SW,u)
            for naam in list(PROEF)[len(PROEF)-9:]+['N1tegen:7']:
                r=reeks('sweep',naam,0,0);h=[sharpe(stuk(r,*w))for w in SW];a,b=SW[0][0],SW[1][1];print(f'{naam:22} {PROEF[naam][2]:30} Sharpe {h[0]:.2f} | {h[1]:.2f} | samen {sharpe(stuk(r,a,b)):.2f}; rekening bij 30% val {maand30(stuk(heel(sweep=r),a,b)):.1f}% per maand')
            L={x:np.concatenate([label(x,n,*TIJD[n])[(TIJD[n][0]>=SW[0][0]*86400)&(TIJD[n][0]<(SW[1][1]+1)*86400)]for n in TR])for x in('N1tegen:7','Ptegen:7','N1gebeurtenistegen:7')};R_=np.concatenate([np.array([q[5]for q in TR[n]])[(TIJD[n][0]>=SW[0][0]*86400)&(TIJD[n][0]<(SW[1][1]+1)*86400)]for n in TR])
            print('nieuws en koers staan gelijk bij',f"{100*(L['N1tegen:7']==L['Ptegen:7']).mean():.0f}% van de trades");[print(f'  nieuws {a:+d}, koers {b:+d}: {((L["N1tegen:7"]==a)&(L["Ptegen:7"]==b)).sum():4} trades, gemiddeld {R_[(L["N1tegen:7"]==a)&(L["Ptegen:7"]==b)].mean():+.2f}R')for a in(1,-1)for b in(1,-1)]
        if sys.argv[1]=='controle':
            for naam in sys.argv[2:]:
                b,ramen,uitleg=PROEF[naam];lo=ramen[-1][1]+1;h,t,beter,m,r=proef(naam,pool,((lo,EIND),));jr=lambda q:' '.join(f'{y%100}:{stuk(q,*J_(y,y)).sum()/ {"sweep":sc,"goud":sG,"slot":ss}[b]/19.1:+.2f}'for y in range(2022,2027))
                print(f'CONTROLE {b} {naam} {uitleg} vanaf {np.datetime64(lo,"D")}: Sharpe {t[0]:.2f}->{t[1]:.2f}, beter dan {beter:.0f}%, rekening {m[0]:.1f}->{m[1]:.1f}% per maand | per jaar zonder {jr(BASIS[b])} | met {jr(r)}')
