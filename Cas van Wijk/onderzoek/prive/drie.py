# Ronde 150 E: sweep + goudtrend + zwak slot op een rekening. drie.py samen|toets|lots|hard|oud|watals  (TVW_DATA zoals in basis.py; slot.npz eerst maken met: zwakslot.py npz slot.npz)
import sys
from basis import *
from rente import funding
from concurrent.futures import ProcessPoolExecutor as PP
z=np.load(S+'slot.npz');D1=int(z['D0'])
def recht4(R4):k=D0-D1;r=R4[:,k:k+len(J)];return np.concatenate([r,np.zeros((4,len(J)-r.shape[1],2))],1)
R=recht4(z['R']);SL=lambda g=1.,m=(0,1,2,3),r=R:(r[list(m)][:,:,0],r[list(m)][:,:,1],g);T=rente(T0);IDX=[7080.8,26332.8,49082.1,2649.27] # slot van de vier indexen op 10 december 2026
def slotmet(**k):import zwakslot as Z;return recht4(Z.reeks(S+'npz',D1,z['R'].shape[1],True,**k))
def lots(stap=.1):return dict(prijs=dict(Q.NU['prijs'],INDEX=IDX),stap=dict(Q.NU['stap'],INDEX=[stap]*4))
def toon30(lab,e,a,f):Q.toon(lab,e);print(f'     bij 30% val: risico {100*a:.2f}% geeft {Q.maand(f):.1f}% per maand (2016-21 {Q.maand(f[OUD]):.1f}, 2022-26 {Q.maand(f[~OUD]):.1f}), slechtste jaar {min(Q.jr(f)):+.0f}%')
def toets(a):
    lab,TT,w=a;f=lambda r:E(TT,r,**w);x,y=bijval(TT,f=f);return lab,f(.0058),x,y
def dubbel(_):
    X2=bewaard('delen2',lambda:Q.delen(2.));T2=bewaard('kaal2',lambda:sweeps(1.,2.));f=lambda r:Q.echt(T2,X2,X,r,krediet=1.9,k=2.,slot=SL(r=slotmet(kf=2,rente=.116)))[0];x,y=bijval(T2,f=f);return 'alles dubbele kosten en rente',f(.0058),x,y
def jaren11(a):
    ris,sal,stap,TT,sl,mx,lab=a;u=[]
    for y in range(2016,2027):
        k=np.flatnonzero(J==y);e,i=Q.echt(TT,X,X,ris,krediet=1.9,vanaf=k[0],dagen=len(k),saldo=sal,slot=SL()if sl else None,slotmax=mx,**lots(stap));c=np.cumprod(1+e);u.append((100*(c[-1]-1),100*min(0,c.min()-1),100*val(e),i,e))
    j=[x[0]for x in u];m=100*(np.prod([1+x/100 for x in j])**(1/131)-1);h=[np.concatenate([x[3].get(q,np.zeros(1))for x in u])for q in('hefboom','goud','index')];d=np.concatenate([x[4]for x in u])
    return f'{lab}{sal:6} dollar, risico {100*ris:.2f}%, index per {stap} lot{"" if mx is None else f", index hoogstens {mx}x"}: '+' '.join(f'{x:+.0f}'for x in j)+f' | {m:.1f}%/mnd | laagst onder de inleg {min(x[1]for x in u):.0f}%, diepste val binnen een jaar {min(x[2]for x in u):.0f}%, slechtste dag {100*d.min():.0f}% | grootste keer het saldo: munten {h[0].max():.1f} goud {np.abs(h[1]).max():.1f} index {h[2].max():.1f}'
def weken(a):
    lab,ris,sl,TT=a;e=Q.echt(TT,X,X,ris,krediet=1.9,slot=SL()if sl else None)[0];c=np.r_[1,np.cumprod(1+e)];s=range(0,len(J)-364,7);j=np.array([c[i+365]/c[i]-1 for i in s])*100;l=np.array([c[i:i+366].min()/c[i]-1 for i in s])*100
    ym=DAG.astype('datetime64[D]').astype('datetime64[M]');mm=np.array([100*(np.prod(1+e[ym==q])-1)for q in np.unique(ym)]);top=np.maximum.accumulate(c);t=np.flatnonzero(c>=top);u=[]
    for w,x in(('alle jaren',e),('2022-2026',e[~OUD])):m,d,vj,nul=Q.loten(x);u.append(f'   geloot uit {w}: middelste {np.median(m):.1f}%/mnd, val in elf jaar middelste {100*np.median(d):.0f}% (1 op 10: {100*np.percentile(d,10):.0f}%), kans op een verliesjaar {100*vj:.0f}%')
    return f'{lab}\n   start elke week, na een jaar: middelste {np.median(j):+.0f}%, slechtste {j.min():+.0f}%, in de min {100*(j<0).mean():.0f}% | laagst onder de inleg: middelste {np.median(l):.0f}%, 1 op 10 {np.percentile(l,10):.0f}%, slechtste {l.min():.0f}%\n   maanden met winst {100*(mm>0).mean():.0f}%, middelste {np.median(mm):+.1f}%, minstens 5% {100*(mm>=5).mean():.0f}%, slechtste {mm.min():.0f}% | langst zonder nieuwe top {np.diff(np.r_[t,len(c)-1]).max()} dagen\n'+'\n'.join(u)
def oud():
    """2007-2015 zonder munten: goud en zwak slot met dezelfde inzet als bij 0,58%; 2015 ook met de sweep op bitcoin (blind15.py)"""
    import io,contextlib;K.H1,K.M15=S+'h1oud',S+'m15oud'
    with contextlib.redirect_stdout(io.StringIO()):u=K.uurtrend('GOUD',48,4,2/.875,1.2e-4,3e-5,1.7e-4);d=K.dagmand(['GOUD'],False,1e-4,1.7e-4,0)
    n=16801-D1;j=jaren(np.arange(D1,16801));f=.0058*X['crypto'].std()/2;g=.5*(X['goud_uur']/X['goud_uur'].std()+X['goud_dag']/X['goud_dag'].std())
    def op(x):r=np.zeros(n);k=np.arange(x[0],x[0]+len(x[1]));m=(k>=D1)&(k<16801);r[k[m]-D1]=x[1][m];return r
    gr=f*.5*(op(u)/X['goud_uur'].std()+op(d)/X['goud_dag'].std());ir=f*g.std()/R[:,:,0].mean(0).std()*z['R'][:,:n,0].mean(0);L=[('goud',gr),('zwak slot',ir),('goud en zwak slot samen',gr+ir)];p=S+'blind15.npy'
    if os.path.exists(p):b=np.load(p);L+=[('... en de sweep op bitcoin (2015)',gr+ir+.0058*b[:n])]
    for lab,r in L:print(f'{lab:34} Sharpe {sharpe(r[j>=2007]):.2f} diepste val {100*val(r[j>=2007]):.0f}% |',' '.join(f'{y%100:02}:{100*(np.prod(1+r[j==y])-1):+.0f}'for y in range(2007,2016)))
def zwakker(fs,fg,fi):
    """dezelfde trades en schommelingen, maar het gemiddelde voordeel van sweep / goud / zwak slot keer fs / fg / fi"""
    TT={}
    for n in T:m=np.mean([q[5]for q in T[n]]);TT[n]=[(*q[:5],q[5]-(1-fs)*m,*q[6:])for q in T[n]]
    X_={**X,**{g:np.where(X[g]!=0,X[g]-(1-fg)*X[g].sum()/(X[g]!=0).sum(),0)for g in('goud_uur','goud_dag')}};r=R.copy()
    for m in range(4):k=r[m,:,0]!=0;r[m,k,0]-=(1-fi)*r[m,k,0].mean()
    return TT,X_,r
def watals(a):
    lab,fs,fg,fi,slot=a;TT,X_,r=zwakker(fs,fg,fi);w=dict(X_=X_,slot=(r[:,:,0],r[:,:,1],1.))if slot else dict(X_=X_);e=E(TT,.0058,**w);x,y=bijval(TT,**w);m,d,vj,nul=Q.loten(e);return f'{lab:58} {Q.maand(e):5.1f}%/mnd, val {100*val(e):.0f}% | '+' '.join(f'{v:+.0f}'for v in Q.jr(e))+f' | geloot: middelste {np.median(m):.1f}%/mnd, kans op een verliesjaar {100*vj:.0f}%, val in elf jaar {100*np.median(d):.0f}% | bij 30% val {Q.maand(y):.1f}%/mnd'
if __name__=='__main__':
    w=sys.argv[1]
    if w=='watals':
        L=[('zoals in de test',1,1,1,True),('alle drie driekwart van het voordeel',.75,.75,.75,True),('alle drie de helft',.5,.5,.5,True),('alle drie een kwart',.25,.25,.25,True),('alleen de sweep de helft',.5,1,1,True),('alleen zwak slot de helft',1,1,.5,True),('zwak slot helemaal geen voordeel',1,1,0,True),('zonder zwak slot (ronde 149)',1,1,1,False),('zonder zwak slot, sweep en goud de helft',.5,.5,1,False)]
        with PP(4)as p:
            for x in p.map(watals,L):print(x)
    if w=='samen':
        s=R[:,:,0].mean(0);g=X['goud_uur']/X['goud_uur'].std()+X['goud_dag']/X['goud_dag'].std();k=np.arange(len(J))//7;c=lambda a,b,m:np.corrcoef(np.bincount(k[m]-k[m][0],a[m]),np.bincount(k[m]-k[m][0],b[m]))[0,1]
        for lab,m in(('2016-2021',OUD),('2022-2026',~OUD)):print(lab,f'samenhang per week van zwak slot met de sweep {c(s,X["crypto"],m):+.2f}, met goud {c(s,g,m):+.2f}')
        r=Q.mengen(X,X)
        for lab,q in(('sweep 2 : goud 1',r),('sweep 2 : goud 1 : zwak slot 1',r+s/s.std()*(.5*g).std())):print(f'{lab:34} Sharpe {sharpe(q):.2f}, 2016-2021 {sharpe(q[OUD]):.2f}, 2022-2026 {sharpe(q[~OUD]):.2f}')
        for lab,TT in(('gewone rente',T),('echte funding op munten',funding(T0)),('munten zonder rente',T0)):
            for l2,q in(('zonder zwak slot',{}),('met zwak slot',dict(slot=SL()))):a,e=bijval(TT,**q);Q.toon(f'{lab}, {l2}, risico {100*a:.2f}%',e)
    if w=='toets':
        L=[(f'gewicht zwak slot {g} (goud = 1)',T,dict(slot=SL(g)))for g in(0.,.5,1.,1.5,2.)]+[(l,T,dict(slot=SL(r=slotmet(**k))))for l,k in(('index 5 minuten later',dict(wacht=1)),('koop onder 0,10',dict(koop=.1)),('koop onder 0,30',dict(koop=.3)),('verkoop boven 0,5',dict(verkoop=.5)),('verkoop boven 0,9',dict(verkoop=.9)),('index vier keer kosten',dict(kf=4)),('index 8% rente',dict(rente=.08)),('index met noodstop 12%',dict(nood=.12)))]+[('zonder US100',T,dict(slot=SL(m=(0,2,3)))),('zonder US500',T,dict(slot=SL(m=(1,2,3))))]+[(f'index hoogstens {m} keer het vermogen',T,dict(slot=SL(),slotmax=m))for m in(3.,2.,1.5,1.)]
        with PP(4)as p:
            for x in[*p.map(toets,L),*p.map(dubbel,[0])]:toon30(*x)
    if w=='lots':
        TF=funding(T0)
        with PP(4)as p:
            a=p.map(jaren11,[(.0049,10000,.1,T,False,None,'ZONDER zwak slot '),(.0040,10000,.1,T,True,None,''),(.0049,10000,.1,T,True,None,''),(.0058,10000,.1,T,True,None,''),(.0058,10000,.1,T,True,2.,''),(.0058,10000,.1,T,True,1.,''),(.0067,10000,.1,T,True,None,''),(.0058,5000,.1,T,True,None,''),(.0058,25000,.1,T,True,None,''),(.0049,10000,.1,TF,True,None,'echte funding '),(.0058,10000,.1,TF,True,None,'echte funding ')]);b=p.map(weken,[('zonder zwak slot, 0,49%',.0049,False,T),('met zwak slot, 0,49%',.0049,True,T),('met zwak slot, 0,58%',.0058,True,T),('met zwak slot, 0,58%, echte funding',.0058,True,TF)]);print(*a,*b,sep='\n')
    if w=='hard':
        L=[(f'trend van {d} dagen',rente(sweeps(opt=(f'trend={d}',))),dict(slot=SL()))for d in(50,25,100,200)]+[('vier trendlijnen stemmen (25, 50, 100, 200)',Q.stemmen(),dict(slot=SL()))]+[(l,rente(sweeps(be=b)),dict(slot=SL()))for l,b in(('zonder break-even',0),('break-even bij +0,5',1))]
        with PP(4)as p:
            for x in p.map(toets,L):toon30(*x)
        e=E(T,.0058,slot=SL())
        for n in(5,10,20):q=e.copy();q[np.argsort(e)[::-1][:n]]=0;Q.toon(f'zonder de {n} beste dagen',q)
        print(f'zonder 2017: {Q.maand(e[J!=2017]):.1f}% per maand; 2018-2026: {Q.maand(e[J>=2018]):.1f}%; slechtste dagen:',' '.join(f'{np.datetime64(int(DAG[k]),"D")} {100*e[k]:.0f}%'for k in np.argsort(e)[:6]))
    if w=='oud':oud()
