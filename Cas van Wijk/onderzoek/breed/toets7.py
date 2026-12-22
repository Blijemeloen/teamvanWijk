# Ronde 99: regel 7 en 9c beoordelen op 2007-2022 (2023+ blijft dicht tenzij 'controle' erachter staat). python3 -I breed/toets7.py <t7-map> [controle]
import sys,os,json,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from markt import GR
U=sys.argv[1];C=len(sys.argv)>2;A={}
def reeks(n,k,c):
    if n not in A:A[n]=json.load(open(f'{U}/t7-{n}.json'))
    r=A[n][k][c];s=pd.Series([x[1] for x in r],pd.to_datetime([x[0] for x in r],unit='D'));s=s[s.index.weekday<5] if n!='BTC5' else s
    return s/s.rolling(250,min_periods=60).std().shift(1).clip(lower=.0005)*.01# elke markt evenveel risico
sr=lambda x:x.mean()/x.std()*252**.5 if len(x)>20 and x.std()>0 else float('nan');t=lambda x:x.mean()/x.std()*len(x)**.5
def rij(naam,f):
    h=f('high').dropna();e,x=f('real').dropna(),f('x3').dropna()
    if C:h2=h['2023':];print(naam.ljust(34),'hoog Sharpe 23-26 %.2f'%sr(h2),'x3 %.2f'%sr(x['2023':]),' '.join(f'{y}:{sr(h2[str(y)]):.2f}' for y in range(2023,2027)));return
    e,h,x=e[:'2022'],h[:'2022'],x[:'2022'];ok=[t(h)>=2.5,sr(h[:'2014'])>0 and sr(h['2015':])>0,x.mean()>0,sum(h[y].sum() for y in ('2018','2021','2022'))>0]
    print(naam.ljust(34),f"t echt {t(e):5.1f} hoog {t(h):5.1f} x3 {t(x):5.1f} | Sharpe hoog 07-14 {sr(h[:'2014']):5.2f} 15-22 {sr(h['2015':]):5.2f} | 18/21/22 "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022')),'| KEUZE' if all(ok) else '| '+''.join('+' if o else '-' for o in ok))
for k in ('7','7koop'):
    for g in ('VS','Europa','Azie','Energie','Valuta10'):rij(f'{k} {g}',lambda c:pd.concat([reeks(n,k,c) for n in GR[g]],axis=1,sort=True).mean(axis=1).sort_index())
for n in ('XAU','BTC5'):
    for k in ('zonder','US10'):rij(f'9c {n} {"zonder filter" if k=="zonder" else "alleen bij stijgende obligaties"}',lambda c:reeks(n,k,c))
