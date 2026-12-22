# Ronde 96: goudregel uit arXiv 2511.08571 (EMA-helling + 50-daags momentum, alleen koop) op onze dagkoersen vanaf 2023. Oudere dagen alleen voor ijking van gemiddelde en spreiding.
import glob,numpy as np,pandas as pd
d=pd.read_csv(glob.glob('../marktdata-mt5/XAUUSD__H1*')[0],sep='\t');t=pd.to_datetime(d['<DATE>'],format='%Y.%m.%d')
g=d.groupby(t.values).agg(h=('<HIGH>','max'),l=('<LOW>','min'),c=('<CLOSE>','last'))
o=pd.read_csv('data/av/xau_daily.csv',header=None).iloc[:,:2];o.columns=['d','c'];o['c']=pd.to_numeric(o.c,errors='coerce');o['d']=pd.to_datetime(o.d,errors='coerce');o=o.dropna().set_index('d').sort_index();o=o[(o.index<g.index[0])&(o.index.weekday<5)]
C=pd.concat([o.c,g.c]);y=np.log(C);r=y.diff();v=np.sqrt((r**2).ewm(span=20).mean()*252)
tr=pd.concat([g.h-g.l,(g.h-g.c.shift()).abs(),(g.l-g.c.shift()).abs()],axis=1).max(axis=1);atr=tr.rolling(14).mean()
def sh(x):return x.mean()/x.std()*np.sqrt(252)
def loop(lam,lag,kost):
    e=y.ewm(alpha=1-lam,adjust=False).mean().diff();m,s=e.rolling(2520,min_periods=1500).mean().shift(),e.rolling(2520,min_periods=1500).std().shift()
    p=.6*(((e-m)/s).clip(-3,3)+3)/6+.4*(C>C.shift(50));w=((p-.5)/.5).clip(0,1)*np.minimum(2,.15/v)
    ix=g.index;pos=0;top=age=ent=0;W=[]
    for k in ix:
        c=g.c[k];a=atr[k]
        if pos and a>0 and (c<ent-2*a or c<top-1.5*a or age>=30 or p[k]<.5):pos=0
        elif not pos and p[k]>=.52 and a>0:pos,ent,top,age=1,c,c,0
        if pos:top=max(top,c);age+=1
        W.append(w[k] if pos else 0)
    W=pd.Series(W,ix).shift(lag).fillna(0);x=W*g.c.pct_change()-W.diff().abs().fillna(0)*kost;return x.dropna()
b=g.c.pct_change().dropna();J=range(2023,2027);f=lambda x:' '.join(f'{sh(x[x.index.year==j]):5.1f}' for j in J)+f' | alles {sh(x):.2f}'
print('goud gewoon vasthouden        ',f(b))
for lam in(.8,.9,.94,.97):
    for lag,n in((1,'slot zelfde dag'),(2,'slot dag erna   ')):print(f'arXiv lambda {lam:<4} {n}',f(loop(lam,lag,.00007)),'| onze hoge kosten',f(loop(lam,lag,.00015)))
