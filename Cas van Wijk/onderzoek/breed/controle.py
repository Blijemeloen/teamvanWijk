# Ronde 99: controles op de rekenregels. python3 -I breed/controle.py <npz-map>
# 1 nabouw tegen het artikel (SPY, kosten 0,36 bp heen en terug, t/m 2022); 2 willekeurige koers zonder kosten = 0; 3 vooruitkijk-proef: toekomst veranderen mag het verleden niet raken.
import sys,os,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R
R.U=U=sys.argv[1];jr=lambda u:pd.to_datetime(u*86400,unit='s').year
def sr(x):return x.mean()/x.std()*252**.5
d=R.laad(U,'US500');D=R.dagen(d,'US500');u=D[0];y=jr(u);k=(y<=2022)&(u>=13634)# 1 mei 2007
for a,N,v in (('1a',14,1),('1b',90,1.5)):
    (r,),T=R.ruis(D,N,v,[.000036]);w=np.minimum(4,2*R.maat(D[1]['c'][:,-1]));q=np.nan_to_num(r*w)
    print(a,'zonder maat: Sharpe %.2f, %.1f%% per jaar, trades per dag %.2f, dagen raak %.0f%%'%(sr(r[k]),r[k].mean()*25200,T[k].mean(),100*np.mean(r[k][T[k]>0]>0)),'| met maat: Sharpe %.2f, %.1f%% per jaar'%(sr(q[k]),q[k].mean()*25200))
    if a=='1a':
        s=pd.Series(r,pd.to_datetime(u*86400,unit='s'));print('  dagen uit het artikel:',{x:round(100*s.get(x,np.nan),2) for x in ('2008-10-15','2008-11-13','2013-07-31','2018-10-10','2020-03-18','2022-01-20')})
g=np.random.default_rng(7)
def nep(n,nb,f):
    # willekeurige koers met f stapjes binnen elke balk: bij f=1 springt de koers over de stop heen en lijkt een stop te goed gevuld
    x=np.exp(np.cumsum(g.normal(0,.001/f**.5,n*nb*f+1)));p=x[1:].reshape(n,nb,f);o=x[:-1].reshape(n,nb,f)[:,:,0];return np.arange(n)+15000,{'o':o,'h':np.maximum(p.max(2),o),'l':np.minimum(p.min(2),o),'c':p[:,:,-1],'v':np.ones((n,nb))},np.ones(n,bool)
for f in (1,20,400):
    A=[]
    for z in range(8 if f==400 else 20):
        F=nep(500 if f==400 else 2000,78,f);A.append([q(F)[0][0].mean()*1e4 for q in (lambda F:R.ruis(F,14,1,[0]),lambda F:R.laatste(F,'a',[0]),lambda F:R.laatste(F,'b',[0]),lambda F:R.orb(F,[0]))])
    A=np.array(A);print('stapjes',f,end=' | ');print('willekeurige koers, bp per dag (gemiddeld ± fout): ruis %.2f±%.2f  halfuur a %.2f±%.2f  b %.2f±%.2f  5-min %.2f±%.2f'%tuple(np.ravel(np.c_[A.mean(0),A.std(0)/len(A)**.5])))
e=1000;M2={q:x.copy() for q,x in D[1].items()}
for q in 'ohlc':M2[q][e:]*=1.5
M2['c'][e-1,40:]*=1.1;M2['h'][e-1,40:]*=1.2;F=(u,M2,D[2])
for nm,f in (('ruis',lambda F:R.ruis(F,14,1,[0])),('halfuur',lambda F:R.laatste(F,'b',[0])),('5-min',lambda F:R.orb(F,[0])),('maat',lambda F:([R.maat(F[1]['c'][:,-1])],0))):
    a,b=np.nan_to_num(f(D)[0][0][:e-1]),np.nan_to_num(f(F)[0][0][:e-1]);print('vooruitkijk',nm,'goed' if np.array_equal(a,b) else 'FOUT')
c=R.daag('US500');i=c.index.to_numpy();print('dagkoers: weekdagen',np.bincount((i+4)%7,minlength=7))
v=pd.Series(d['v'],R.tijd(d,'America/New_York'));v=v[(v.index.year==2016)];m=v.groupby(v.index.hour*60+v.index.minute).mean();print('drukste balken New York 2016:',[f'{x//60}:{x%60:02d}' for x in m.nlargest(4).index])
d=R.laad(U,'GER40');v=pd.Series(d['v'],R.tijd(d,'Europe/Berlin'));v=v[(v.index.year==2016)];m=v.groupby(v.index.hour*60+v.index.minute).mean();print('drukste balken Frankfurt 2016:',[f'{x//60}:{x%60:02d}' for x in m.nlargest(4).index])
