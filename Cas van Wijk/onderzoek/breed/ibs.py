# Ronde 99, stap 6: IBS-koop op VS-indexen in uitvoerbare vorm. python3 -I -B breed/ibs.py <npz> raster | controle
import sys,os,numpy as np,pandas as pd,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import regels as R,gat as G
from markt import laad,kosten,SW,GR
U=R.U=G.U=sys.argv[1];sr,t=G.sr,G.t;NY='America/New_York';VS=GR['VS']
def ibs(n,gr=.2,stop=None,heel=False,uit=None):
    # per trade: instapdag, uitstapdag, resultaat en kosten in dagbewegingen. heel = range vanaf 18:00 de avond ervoor in plaats van 09:30
    d=laad(U,n);T=pd.to_datetime(d['t'],unit='s',utc=True).tz_convert(NY);m=np.asarray(T.hour*60+T.minute);dg=np.asarray(T.tz_localize(None).normalize().as_unit('s').asi8)//86400;k=kosten(U,n);o,h,l=d['o'],d['h'],d['l']
    i=np.where((m==955))[0];i=i[((dg[i]+3)%7<5)];S={dg[x]:x for x in np.where(m==570)[0]};D=[];s=None
    c=pd.Series(o[i],dg[i]);v=np.log(c).diff().rolling(14).std();v=np.maximum(v,v.rolling(250,min_periods=60).median()/2).shift(1)
    pos=None
    for j,x in enumerate(i):
        g=dg[x];a=S.get(g)
        if heel and j:a=i[j-1]+13
        if pos:
            e,ds,st,g0=pos;y=l[i[j-1]:x]<=st if st else np.zeros(1,bool)
            if y.any():q=i[j-1]+int(np.argmax(y));p=min(st,o[q]) if q>i[j-1] else st;D.append((g0,dg[q],(p/e-1-SW[n][0]*max(1,dg[q]-g0))/ds,k/ds));pos=None
        if a is None or x-a<40 or not v.iloc[j]>0:
            continue
        H,L=h[a:x].max(),l[a:x].min();z=(o[x]-L)/(H-L) if H>L else .5
        if pos and z>=(uit or gr):e,ds,st,g0=pos;D.append((g0,g,(o[x]/e-1-SW[n][0]*(g-g0))/ds,k/ds));pos=None
        if not pos and z<gr:pos=(o[x],v.iloc[j],o[x]*(1-stop*v.iloc[j]) if stop else None,g)
    return pd.DataFrame(D,columns='van dag b k'.split())
def reeks(T,m,van='2007',tot='2022-12-31'):
    x=(T.b-m*T.k).groupby(pd.to_datetime(T.dag*86400,unit='s')).sum();return x.reindex(pd.bdate_range(van,tot)).fillna(0)
V=[(f'grens {g}',dict(gr=g)) for g in (.1,.15,.2,.25,.3)]+[(f'stop {s}',dict(stop=s)) for s in (1,1.5,2,3)]+[('hele dag',dict(heel=True)),('uit boven .5',dict(uit=.5)),('uit boven .8',dict(uit=.8))]
def werk(a):n,nm,p,van,tot=a;T=ibs(n,**p);j=pd.to_datetime(T.dag*86400,unit='s');z=(j>=van)&(j<=tot);return n,nm,[reeks(T,m,van,tot) for m in range(4)],int(z.sum()),float((T.b-2*T.k)[z].mean())
def toon(nm,r,jr):
    b,e,h,x=r;return f"{nm:14} t bruto {t(b):4.1f} echt {t(e):4.1f} hoog {t(h):4.1f} x3 {t(x):4.1f} | "+jr(h)
if __name__=='__main__':
    van,tot=('2007','2022-12-31') if sys.argv[2]=='raster' else ('2023','2026-12-10');W=V if sys.argv[2]=='raster' else [('gekozen',eval(sys.argv[3],{}))]
    with mp.Pool(4) as P:L=P.map(werk,[(n,nm,p,van,tot) for nm,p in W for n in VS],chunksize=1)
    jr=(lambda h:f"Sharpe hoog {sr(h[:'2014']):.2f} {sr(h['2015':]):.2f} | 18/21/22 "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022'))) if van=='2007' else (lambda h:'Sharpe hoog '+f'{sr(h):.2f} | '+' '.join(f'{y}: {sr(h[str(y)]):.2f}' for y in range(2023,2027)))
    for nm,_ in W:
        q=[x for x in L if x[1]==nm];print(toon(nm,[sum(x[2][m] for x in q)/4 for m in range(4)],jr),f"| trades per markt per jaar {np.mean([x[3] for x in q])/(16 if van=='2007' else 3.94):.0f}, {np.mean([x[4] for x in q]):+.3f} dagbeweging")
    for n in VS:
        x=[x for x in L if x[0]==n and x[1]==('grens 0.2' if van=='2007' else 'gekozen')][0];print('  '+toon(n,x[2],jr))
