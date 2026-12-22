# Ronde 99: groepen toetsen. python3 -I breed/toets.py <r1.pkl> kies            -> alleen 2007-2022 (2023+ blijft dicht)
#                            python3 -I breed/toets.py <r1.pkl> controle 1a:VS,... -> 2023-2026 voor de gekozen toetsen
import sys,os,pickle,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from markt import GR,FX
D=pickle.load(open(sys.argv[1],'rb'));NAAM={'1a':'Ruiszone 14×1','1b':'Ruiszone 90×1,5','2a':'Laatste halfuur (eerste halfuur)','2b':'Laatste halfuur (hele dag)','3':'Eerste 5 minuten','4a':'Nacht altijd','4b':'Nacht na dalende dag','5':'Index-dip','6':'Dagtrend','8a':'$ tot Tokio-fix','8b':'$ na Tokio-fix','8c':'$ tot ECB-fix','8d':'$ na Londen-fix','9a':'Index + obligatie','9b':'Valuta volgt rente'}
IXG=['VS','Europa','Azie'];TOETS=[(a,g) for a in ('1a','1b') for g in IXG+['Olie','Valuta10']]+[(a,g) for a in ('2a','2b','3') for g in IXG+['Olie']]+[(a,g) for a in ('4a','4b') for g in ('VS','Europa')]+[('5',g) for g in IXG]+[('6',g) for g in IXG+['Energie','Valuta28']]+[(a,'Dollar7') for a in ('8a','8b','8c','8d')]+[('9a',g) for g in IXG]+[('9b','Valuta3')]
GR={**GR,'Dollar7':list(FX)[:7],'Valuta3':['EURUSD','GBPUSD','USDJPY']}
def groep(a,g,k,markten=None):
    s=[]
    for n in markten or GR[g]:
        u,r,_=D[n][1][a];s.append(pd.Series(r[k],pd.to_datetime(np.asarray(u)*86400,unit='s')))
    return pd.concat(s,axis=1,sort=True).mean(axis=1).sort_index()
def handel(a,g):
    s=[pd.Series(D[n][1][a][2],pd.to_datetime(np.asarray(D[n][1][a][0])*86400,unit='s')) for n in GR[g]];x=pd.concat(s,axis=1,sort=True);return x['2007':'2022'].sum().sum()/16/len(s)
sr=lambda x:x.mean()/x.std()*252**.5 if len(x)>20 and x.std()>0 else float('nan');t=lambda x:x.mean()/x.std()*len(x)**.5 if x.std()>0 else 0
if __name__=='__main__' and sys.argv[2]=='kies':
    rij=[]
    for a,g in TOETS:
        e,h,x=(groep(a,g,k)['2007':'2022'] for k in range(3));j=[sr(h[str(y)]) if str(y) in h.index.year.astype(str) else float('nan') for y in range(2007,2023)];mo=pd.concat([h[y] for y in ('2018','2021','2022')])
        ok=[t(h)>=2.5,sr(h[:'2014'])>0 and sr(h['2015':])>0,x.mean()>0,mo.sum()>0]
        rij.append((t(h),f"{a:3}{NAAM[a]:34}{g:9} t echt {t(e):5.1f} hoog {t(h):5.1f} x3 {t(x):5.1f} | Sharpe hoog 07-14 {sr(h[:'2014']):5.2f} 15-22 {sr(h['2015':]):5.2f} | 18/21/22 "+'/'.join(f'{sr(h[y]):.1f}' for y in ('2018','2021','2022'))+f" | trades/jr {handel(a,g):4.0f} | {'KEUZE' if all(ok) else ''.join('+' if o else '-' for o in ok)}",j))
    for _,r,j in sorted(rij,key=lambda z:-z[0]):print(r)
    print('\nbeste acht, Sharpe per jaar 2007-2022 bij hoge kosten')
    for _,r,j in sorted(rij,key=lambda z:-z[0])[:8]:print(r[:46],' '.join(f'{v:4.1f}' for v in j))
if __name__=='__main__' and sys.argv[2]=='bruto':
    # vóór spread en slippage (nachtrente blijft): bruto = 2 x echt - hoog; kosten per trade in bp ernaast. Alleen 2007-2022.
    rij=[]
    for a,g in TOETS:
        b=(2*groep(a,g,0)-groep(a,g,1))['2007':'2022'];rij.append((t(b),f"{a:3}{NAAM[a]:34}{g:9} bruto t {t(b):5.1f} Sharpe {sr(b):5.2f} | 07-14 {sr(b[:'2014']):5.2f} 15-22 {sr(b['2015':]):5.2f} | per markt "+' '.join(f"{n} {sr(2*groep(a,g,0,[n])['2007':'2022']-groep(a,g,1,[n])['2007':'2022']):.2f}/{sr(groep(a,g,0,[n])['2007':'2022']):.2f}/{sr(groep(a,g,1,[n])['2007':'2022']):.2f}" for n in (GR[g] if len(GR[g])<11 else []))))
    for _,r in sorted(rij,key=lambda z:-abs(z[0])):print(r)
if __name__=='__main__' and sys.argv[2]=='controle':
    for w in sys.argv[3].split(','):
        a,g=w.split(':')
        for k,n in enumerate(('echt','hoog','x3')):
            x=groep(a,g,k)['2023':];print(f"{a} {NAAM[a]} {g} {n:5}",'Sharpe 23-26 %.2f t %.1f |'%(sr(x),t(x)),' '.join(f"{y}: {sr(x[str(y)]):.2f}" for y in range(2023,2027)))
