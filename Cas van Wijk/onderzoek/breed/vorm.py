# Ronde 112 B: elke maand de regels kiezen die de laatste maanden zelf verdienden. python3 -I breed/vorm.py <r1.pkl van breed/regels.py> kies|controle [L K]
# Bibliotheek: alle regels van ronde 99 per markt, plus het spiegelbeeld van de regels zonder nachtrente (1a 1b 2a 2b 3 4a 4b 8a-8d). Spiegelbeeld betaalt dezelfde kosten.
import sys,pickle,numpy as np,pandas as pd
D=pickle.load(open(sys.argv[1],'rb'));doe=sys.argv[2];KAL=pd.bdate_range('2007-01-01','2026-12-09');NACHT={'5','6','9a','9b'};N=[];R=[[],[],[]]
def zet(naam,u,r):
    i=pd.to_datetime(np.asarray(u)*86400,unit='s');N.append(naam)
    for k in range(3):
        s=pd.Series(np.nan_to_num(r[k]),i);j=KAL.searchsorted(i);g=(j<len(KAL))&(i>=KAL[0]);s=s[g].groupby(KAL[j[g]]).sum();v=s.reindex(KAL).fillna(0).to_numpy(copy=True);v[KAL<s.index[0]]=np.nan;v[KAL>s.index[-1]]=np.nan;R[k].append(v)
for m,(k0,U) in D.items():
    for a,(u,r,_) in U.items():
        zet(f'{m} {a}',u,r)
        if a not in NACHT:e,h=np.asarray(r[0]),np.asarray(r[1]);b,k=2*e-h,e-h;zet(f'{m} {a} om',u,[-b-k,-b-2*k,-b-3*k])
R=[np.column_stack(x) for x in R];P=KAL.to_period('M');EM=np.flatnonzero(np.r_[False,P[1:]!=P[:-1]])
def kies(L,K):
    S=pd.DataFrame(R[1]).rolling(L).sum().to_numpy();W=np.zeros(R[1].shape);keus={}
    for a,i in enumerate(EM):
        s=S[i-1];g=np.flatnonzero(np.isfinite(s)&(s>0)&np.isfinite(R[1][i]));g=g[np.argsort(-s[g],kind='stable')][:K];W[i:(EM[a+1] if a+1<len(EM) else len(KAL)),g]=1/K;keus[str(P[i])]=[N[q] for q in g]
    return [pd.Series(np.sum(W*np.nan_to_num(x),1),KAL) for x in R],keus
def sr(s,a,b):s=s[str(a):str(b)];return s.mean()/s.std()*252**.5 if s.std()>0 else 0
def rij(naam,r,A,B,m):
    q=[sr(x,A,B)*(B-A+1)**.5 for x in r];print(f'{naam:24s} t echt {q[0]:5.1f} hoog {q[1]:5.1f} x3 {q[2]:5.1f} | Sharpe hoog {A}-{m} {sr(r[1],A,m):5.2f}  {m+1}-{B} {sr(r[1],m+1,B):5.2f}');return q[1]
print(len(N),'lijnen')
if doe=='kies':
    rij('alles, geen keuze',[pd.Series(np.nanmean(x,1),KAL) for x in R],2009,2022,2015);T=[rij(f'{L//21} mnd, beste {K}',kies(L,K)[0],2009,2022,2015) for L in (126,252,504) for K in (5,10,20)];print('hoogste t %.1f'%max(T))
else:
    L,K=map(int,sys.argv[3:5]);r,k=kies(L,K);rij('controle',r,2023,2026,2024);print(k['2023-01'],k['2026-01'])
