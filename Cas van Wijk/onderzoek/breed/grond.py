# Ronde 99, stap 9: trend op granen, metalen en energie (dagkoersen). python3 -I -B breed/grond.py <ruw> <npz> kies | controle <toets...>
import sys,os,glob,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R,gat as G,markt as MA
RW,U=sys.argv[1:3];R.U=G.U=U;sr,t=G.sr,G.t
# naam: (OANDA-map, kosten heen en terug als deel van de prijs, geschat)
N={'MAIS':('CORNUSD',.002),'TARWE':('WHEATUSD',.002),'SOJA':('SOYBNUSD',.002),'SUIKER':('SUGARUSD',.002),'ZILVER':('XAGUSD',.0005),'KOPER':('XCUUSD',.002),'PLATINA':('XPTUSD',.002),'PALLADIUM':('XPDUSD',.006),'WTI':('WTICOUSD',.0006),'BRENT':('BCOUSD',.0006),'GAS':('NATGASUSD',.002)}
GR={'alles':list(N),'granen':['MAIS','TARWE','SOJA','SUIKER'],'metalen':['ZILVER','KOPER','PLATINA','PALLADIUM'],'energie':['WTI','BRENT','GAS']}
def lees(n):
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'{RW}/D/{N[n][0]}/*.parquet'))]).drop_duplicates('time').sort_values('time');a=d[['open','high','low','close']].to_numpy();g=(a>0).all(1)&(a[:,1]>=a.max(1)-1e-12)&(a[:,2]<=a.min(1)+1e-12);d=d[g];np.savez(f'{U}/D_{n}.npz',t=d.time.to_numpy(),o=d.open.to_numpy(),h=d.high.to_numpy(),l=d.low.to_numpy(),c=d.close.to_numpy());return R.daag(n)
def don(x,a,b):
    # positie op slot: koop bij een slot boven het hoogste van a dagen, uit onder het laagste van b dagen; verkoop gespiegeld
    H,L=x.h.rolling(a).max().shift(1).to_numpy(),x.l.rolling(a).min().shift(1).to_numpy();h,l=x.h.rolling(b).max().shift(1).to_numpy(),x.l.rolling(b).min().shift(1).to_numpy();c=x.c.to_numpy();p=np.zeros(len(c));q=0
    for i in range(a+1,len(c)):
        if q>0 and c[i]<l[i] or q<0 and c[i]>h[i]:q=0
        if c[i]>H[i]:q=1
        elif c[i]<L[i]:q=-1
        p[i]=q
    return pd.Series(p,x.index)
def alles(sw):
    kal=pd.bdate_range('2007','2026-12-10');K={}
    X={n:lees(n) for n in N}
    for nm,f in (('21/63/252 dagen',lambda x:sum(np.sign(x.c/x.c.shift(k)-1) for k in (21,63,252))/3),('Donchian 55/20',lambda x:don(x,55,20)),('Donchian 20/10',lambda x:don(x,20,10))):
        E={}
        for n,x in X.items():
            MA.SW[n]=(sw/365,)*2;v=x.c.pct_change().ewm(com=60,min_periods=60).std();s=f(x);w=(s*.01/v).where(s.diff()!=0).ffill().fillna(0);k=N[n][1];r,to=R.positie(x.c,w,n,[k*q if q else 1e-9 for q in range(4)]);i=pd.to_datetime(x.index.to_numpy()*86400,unit='s');E[n]=[pd.Series(y,i).reindex(kal).fillna(0) for y in r]
        for g,L in GR.items():K[f'{nm} {g}']=[sum(E[n][m] for n in L)/len(L) for m in range(4)]
    return K,X
if __name__=='__main__':
    if sys.argv[3]=='kies':
        for sw in (.07,.03):
            K,X=alles(sw)
            if sw==.07:print('dagen per markt vanaf 2007 t/m 2022:',{n:int(((x.index>=13514)&(x.index<19358)).sum()) for n,x in X.items()})
            print(f'nachtrente {100*sw:.0f}% per jaar')
            for s,r in K.items():
                b,e,h,x=(q[:'2022'] for q in r);mo=sum(h[y].sum() for y in ('2018','2021','2022'));ok=[t(h)>=3,sr(h[:'2014'])>0 and sr(h['2015':])>0,x.mean()>0,mo>0]
                print(f"  {s:26} t bruto {t(b):4.1f} echt {t(e):4.1f} hoog {t(h):4.1f} x3 {t(x):4.1f} | Sharpe hoog {sr(h[:'2014']):5.2f} {sr(h['2015':]):5.2f} | 18/21/22 "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022'))+' | '+('KEUZE' if all(ok) else ''.join('+' if o else '-' for o in ok)))
    else:
        K,_=alles(.07)
        for s in sys.argv[4:]:r=K[s];print(s,'2023-2026',' '.join(f'{c} {sr(q["2023":]):.2f}' for c,q in zip(('bruto','echt','hoog','x3'),r)),'| hoog per jaar',' '.join(f"{y}: {sr(r[2][str(y)]):.2f}" for y in range(2023,2027)))
