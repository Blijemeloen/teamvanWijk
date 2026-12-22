# Ronde 99, stap 3: regels 10-15. python3 -I breed/stap3.py <npz-map> kies            -> alleen 2007-2022
#                                 python3 -I breed/stap3.py <npz-map> controle <sleutel> -> 2023-2026 voor één gekozen toets
import sys,os,numpy as np,pandas as pd,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R,gat as G,markt as MA
from markt import laad,kosten,GR,SW,SES,FX
U=R.U=G.U=sys.argv[1];DAG=86400;KS=(0,1,2,3);sr,t=G.sr,G.t
dt=lambda u:pd.to_datetime(np.asarray(u)*DAG,unit='s')
def S(x,u):return pd.Series(np.asarray(x,float),dt(u))
def gotobi(_):
    # vensters als regel 8a/8b, alleen op betaaldagen; 'andere dagen' ter vergelijking
    d=laad(U,'USDJPY');k=kosten(U,'USDJPY');f=R.fix('USDJPY',[0]);u=np.asarray(f['8a'][0]);D=dt(u);wd=D.weekday;ym=D.year*12+D.month;P=set()
    for y in range(2002,2027):
        for m in range(1,13):
            for q in (5,10,15,20,25,30):
                try:x=pd.Timestamp(y,m,q)
                except ValueError:
                    x=pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0)# februari: laatste dag
                while x.weekday()>4:x-=pd.Timedelta(days=1)
                P.add(x)
    g=np.array([x in P for x in D]);uit={}
    for a in ('8a','8b'):
        r=f[a][1][0];n=f[a][2]
        for nm,q in (('gotobi',g),('andere dagen',~g)):uit[f'10 {a} {nm}']=[S((r-n*k*m)*q,u) for m in KS]
    uit['10 gotobi heen en terug']=[uit['10 8a gotobi'][i]+uit['10 8b gotobi'][i] for i in range(4)];return uit
def dagregels(n):
    x=R.daag(n);c=x.c;k=kosten(U,n);v=c.pct_change().ewm(com=60,min_periods=60).std();uit={};ib=(x.c-x.l)/(x.h-x.l).replace(0,np.nan)
    ym=dt(c.index);m=np.asarray(ym.year*12+ym.month);i=pd.Series(m).groupby(m).cumcount().to_numpy();rest=pd.Series(m).groupby(m).cumcount(ascending=False).to_numpy()
    for nm,p in (('11 IBS beide',np.where(ib<.2,1,np.where(ib>.8,-1,0))),('11 IBS koop',np.where(ib<.2,1,0)),('12 maandwissel',np.where((rest==1)|(rest==0)|(i<=1),1,0))):
        # maandwissel: positie aan het slot van dag -2 (rest==1) t/m het slot van dag +3 (positie op slot van dag -1, +1, +2)
        s=pd.Series(p,c.index);w=(s*.01/v).where(s.diff()!=0).ffill().fillna(0);uit[nm]=[S(z,c.index) for z in (R.positie(c,w,n,[k*q if q else 1e-9 for q in KS])[0])]
    return uit
def infogoud(n):
    c=R.daag('XAU').c;y=R.daag(n).c.reindex(c.index).ffill();k=kosten(U,'XAU');MA.SW['XAU']=(.0002,.00005);v=c.pct_change().ewm(com=60,min_periods=60).std();uit={}
    for q in (1,5,20):
        for nm,z in (('mee',1),('tegen',-1)):s=np.sign(y/y.shift(q)-1)*z;w=(s*.01/v).where(s.diff()!=0).ffill().fillna(0);uit[f'13 goud {nm} {n} {q}d']=[S(z_,c.index) for z_ in R.positie(c,w,'XAU',[k*m if m else 1e-9 for m in KS])[0]]
    return uit
def londen(n):
    # bereik 03-08 uur servertijd, stoporders vanaf 08, stop = bereik (hoogstens cap), break-even bij 1,5R, sluiten 21 uur; grenzen x beweeglijkheid/1%
    d=laad(U,n);ts=(pd.to_datetime(d['t'],unit='s',utc=True).tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None);dg=np.asarray(ts.normalize().as_unit('s').asi8)//DAG;m=np.asarray(ts.hour*60+ts.minute);o,h,l,c=(d[q] for q in 'ohlc');k=kosten(U,n)
    x=R.daag(n).c;sv=(x.pct_change().rolling(60).std().shift(1)/.01);u,a=np.unique(dg,return_index=True);b=np.r_[a[1:],len(dg)];T=[]
    for q,(i0,i1) in enumerate(zip(a,b)):
        if (u[q]+4)%7 in (0,6) or u[q] not in sv.index:continue
        z=sv.loc[u[q]];mm=m[i0:i1];A=np.where((mm>=180)&(mm<480))[0];B=np.where((mm>=480)&(mm<1260))[0]
        if not z>0 or len(A)<48 or len(B)<100:continue
        A=A+i0;B=B+i0;H,L=h[A].max(),l[A].min();p=c[A[-1]];w=(H-L)/p
        if w<.003*z or w>.016*z:continue
        hi,lo=h[B]>=H,l[B]<=L;j=np.argmax(hi|lo)
        if not(hi|lo).any() or (hi[j] and lo[j]):continue
        r=1 if hi[j] else -1;e=max(H,o[B[j]]) if r==1 else min(L,o[B[j]]);D=min(H-L,.006*z*p);st=e-r*D;be=False;px=c[B[-1]]
        for y in B[j:]:
            if (l[y]<=st) if r==1 else (h[y]>=st):px=st if y==B[j] else (min(st,o[y]) if r==1 else max(st,o[y]));break
            if not be and ((h[y]-e) if r==1 else (e-l[y]))>=1.5*D:st=e;be=True
        T.append((u[q],r*(px/e-1),D/e))
    T=pd.DataFrame(T,columns='dag b ds'.split());return {f'14 {n}':[S((T.b-k*q)/T.ds,T.dag) for q in KS]}
def olie(n):
    uit={}
    for nm,ses in (('beursdag',None),('lange dag',('Europe/London',480,1170))):
        if ses:SES[n]=ses
        D=R.dagen(laad(U,n),n);k=kosten(U,n)
        for r,p in (('G',G.VAST),('G zonder stop, 1x14',dict(N=14,vm=1,uit='band',stop=1.5)),('G vm2',dict(N=90,vm=2,uit='band',stop=.5))):
            T=G.gat(D,**p);w=dt(T.dag).weekday==2
            for f,q in (('alle dagen',w|~w),('woensdag',w)):X=T[q];uit[f'15 {nm} {r} {f}']=[S((X.r*(X.p/X.e-1)-k*m)/X.ds,X.dag) for m in KS]
    return uit
TK=[(gotobi,0)]+[(dagregels,n) for n in GR['VS']+GR['Europa']+GR['Azie']]+[(infogoud,n) for n in ('US10','EURUSD','USDJPY','US500','WTI','KOPER')]+[(londen,n) for n in list(FX)[:10]+G.GOED+GR['Olie']]+[(olie,n) for n in GR['Olie']]
def doe(a):return a[1],a[0](a[1])
def alles():
    with mp.Pool(4) as P:L=P.map(doe,TK,chunksize=1)
    E={};K={}
    for n,u in L:
        for s,r in u.items():E.setdefault(s,{})[n]=r
    kal=pd.bdate_range('2007','2026-12-10');groep=lambda rs:[pd.concat([r[m].groupby(level=0).sum().reindex(kal).fillna(0) for r in rs],axis=1).mean(axis=1) for m in range(4)]
    for s,q in E.items():
        if s[:2] in('11','12'):
            for g in ('VS','Europa','Azie'):K[f'{s} {g}']=groep([q[n] for n in GR[g]])
        elif s[:2]!='14':K[s]=groep(list(q.values()))
    for g,L_ in (('valuta',list(FX)[:10]),('indexen',G.GOED),('olie',GR['Olie'])):K[f'14 Londen-uitbraak {g}']=groep([E[f'14 {n}'][n] for n in L_])
    return K
if __name__=='__main__':
    MA.BRON['KOPER']=('XCUUSD',.01);K=alles()
    if sys.argv[2]=='kies':
        rij=[]
        for s,r in K.items():
            b,e,h,x=(q[:'2022'] for q in r);mo=sum(h[y].sum() for y in ('2018','2021','2022'));ok=[t(h)>=3,sr(h[:'2014'])>0 and sr(h['2015':])>0,x.mean()>0,mo>0]
            rij.append((t(h),f"{s:42} t bruto {t(b):5.1f} echt {t(e):5.1f} hoog {t(h):5.1f} x3 {t(x):5.1f} | Sharpe hoog {sr(h[:'2014']):5.2f} {sr(h['2015':]):5.2f} | 18/21/22 "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022'))+' | '+('KEUZE' if all(ok) else ''.join('+' if o else '-' for o in ok))))
        print(len(rij),'toetsen');[print(r) for _,r in sorted(rij,key=lambda z:-z[0])]
    else:
        for s in sys.argv[3:]:r=K[s];print(s,'2023-2026 Sharpe',' '.join(f'{c} {sr(q["2023":]):.2f}' for c,q in zip(('bruto','echt','hoog','x3'),r)),'| hoog per jaar',' '.join(f"{y}: {sr(r[2][str(y)]):.2f}" for y in range(2023,2027)))
