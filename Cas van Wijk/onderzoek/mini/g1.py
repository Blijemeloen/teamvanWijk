# G: dagregels bij lage/hoge GEX van gisteren. Kiesjaren 2012-2022.
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
sys.path.insert(0,sys.argv[1]);sys.argv=['x',B+'r99/npz'];import markt;from regels import dagen,ruis,laatste,maat
g=pd.read_csv(B+'r107/ruw/dix.txt');gd=(pd.to_datetime(g.date).values.astype('datetime64[D]').astype(int));gx=g.gex/g.price**2;rk=gx.rolling(252,min_periods=200).rank(pct=True).to_numpy();nt=0
print('bp per trade, bruto; laag/midden/hoog = stand van de optiehandelaren gisteren. Kosten hoog: US500 2.6, US100 2.2, US30 1.8, US2000 10')
for n in ('US500','US100','US30','US2000'):
    d=markt.laad(B+'r99/npz',n);D=dagen(d,n);u,M,vol=D;o,h,l,c=(M[q] for q in 'ohlc');i=np.searchsorted(gd,u)-1;ok=(i>=0)&(u-gd[np.maximum(i,0)]<=5);r=np.where(ok,rk[np.maximum(i,0)],np.nan);k=(u>=15340)&(u<19358)&np.isfinite(r)
    pc=np.r_[np.nan,c[:-1,-1]];tr=np.maximum(h.max(1),pc)-np.minimum(l.min(1),pc);atr=pd.Series(tr).rolling(14).mean().shift(1).to_numpy();R={}
    for N,m in ((14,1),(90,1.5)): (x,),T=ruis(D,N,m,[0.]);R[f'ruiszone {N}/{m}']=(x,T)
    for s in 'ab': (x,),T=laatste(D,s,[0.]);R['laatste halfuur '+s]=(x,T)
    for th in (.25,.5,1): s=np.sign(o[:,0]-pc)*(np.abs(o[:,0]-pc)>th*atr);R[f'gat>{th} tot slot']=(np.nan_to_num(s*(c[:,-1]/o[:,1]-1)),np.abs(np.nan_to_num(s)))
    for m in (6,18,30,42): s=np.nan_to_num(np.sign(c[:,m-1]/pc-1));R['mee vanaf %02d:%02d'%((570+5*m)//60,(570+5*m)%60)]=(np.nan_to_num(s*(c[:,-1]/o[:,m]-1)),np.abs(s))
    for nm,(x,T) in R.items():
        uit=[]
        for lab,q in (('laag',r<1/3),('midden',(r>=1/3)&(r<=2/3)),('hoog',r>2/3)):
            q=q&k&(T>0);v=x[q]*1e4;nt+=1;hh=u[q]<17349;uit.append('%s %+5.1f (t %+4.1f; %+.0f/%+.0f)'%(lab,v.sum()/T[q].sum(),tw(v),v[hh].sum()/T[q][hh].sum(),v[~hh].sum()/T[q][~hh].sum()))
        print(n.ljust(6),nm.ljust(18),' | '.join(uit))
print(nt,'metingen')
