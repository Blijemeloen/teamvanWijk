# Ronde 112 A1: elke maand de beste trendlijnen kiezen. python3 -I breed/jacht.py <map met j-*.json> kies|controle [regel score L K]
# Een lijn = markt x richting. Score: 'eigen' = som van het eigen resultaat na hoge kosten over L dagen, 'kracht' = koersverandering / schommeling over L dagen. Alles t/m de laatste dag van de vorige maand.
import sys,os,glob,json,numpy as np,pandas as pd
M,doe=sys.argv[1:3];KAL=pd.bdate_range('2006-01-02','2026-12-09');LET={'real':'echt','high':'hoog','x3':'x3'}
def reeks(p):
    i=pd.to_datetime([x[0] for x in p],unit='D');s=pd.Series([x[1] for x in p],i);j=KAL.searchsorted(s.index);g=j<len(KAL);s=s[g].groupby(KAL[j[g]]).sum();return s.reindex(KAL).where(lambda x:(KAL>=s.index[0])&(KAL<=s.index[-1])).fillna(0).where((KAL>=s.index[0])&(KAL<=s.index[-1]))
D={};C={}
for f in sorted(glob.glob(M+'/j-*.json')):
    n=os.path.basename(f)[2:-5];q=json.load(open(f));c=pd.Series({int(k):v for k,v in q['slot'].items()}).sort_index();c.index=pd.to_datetime(c.index,unit='D');c=c[c.index.weekday<5];C[n]=c.reindex(KAL).ffill().where((KAL>=c.index[0])&(KAL<=c.index[-1]+pd.Timedelta(days=5)))
    for k in ('snel+','snel-','ruim+','ruim-'):D[n,k]={x:reeks(q[k][x]) for x in LET}
MK=sorted(C);MND=KAL.to_period('M');EM=np.flatnonzero(np.r_[False,MND[1:]!=MND[:-1]]) # eerste dag van elke maand
def lijnen(regel,mk):
    L=[(n,regel+r) for n in mk for r in '+-'];return L,{x:np.column_stack([D[l][x].to_numpy() for l in L]) for x in LET}
def score(regel,soort,L,mk):
    N,R=lijnen(regel,mk)
    if soort=='eigen':return pd.DataFrame(R['high']).rolling(L).sum().to_numpy()
    uit=[]
    for n,k in N:
        r=np.log(C[n]).diff();uit.append((1 if k[-1]=='+' else -1)*(r.rolling(L,min_periods=int(L*.9)).sum()/(r.rolling(L,min_periods=int(L*.9)).std()*L**.5)).to_numpy())
    return np.column_stack(uit)
def kies(regel,soort,L,K,mk=MK):
    N,R=lijnen(regel,mk);S=score(regel,soort,L,mk);W=np.zeros((len(KAL),len(N)));keus={}
    for a,i in enumerate(EM):
        s=S[i-1];g=np.flatnonzero(np.isfinite(s)&(s>0)&np.isfinite(R['high'][i]));g=g[np.argsort(-s[g],kind='stable')][:K];e=EM[a+1] if a+1<len(EM) else len(KAL);W[i:e,g]=1/K;keus[str(KAL[i])[:7]]=[N[q][0]+N[q][1][-1] for q in g]
    return {x:pd.Series(np.nansum(W*np.nan_to_num(R[x]),1),KAL) for x in LET},keus
def sr(s,a,b):
    s=s[str(a):str(b)];return s.mean()/s.std()*252**.5 if s.std()>0 else 0
def rij(naam,r,A,B,m):
    t=lambda x:sr(r[x],A,B)*(B-A+1)**.5;print(f"{naam:38s} t echt {t('real'):5.1f} hoog {t('high'):5.1f} x3 {t('x3'):5.1f} | Sharpe hoog {A}-{m} {sr(r['high'],A,m):5.2f}  {m+1}-{B} {sr(r['high'],m+1,B):5.2f}");return t('high')
def vast(L):return {x:pd.concat([D[l][x] for l in L],axis=1).mean(axis=1).fillna(0) for x in LET}
if __name__=='__main__':
    if doe=='kies':
        A,B,m=2008,2022,2014;print(len(MK),'markten:',' '.join(MK));T=[]
        for g in ('snel','ruim'):
            rij(g+' alle lijnen, geen keuze',vast([(n,g+r) for n in MK for r in '+-']),A,B,m);rij(g+' goud koop',vast([('XAU',g+'+')]),A,B,m)
            for so in ('eigen','kracht'):
                for L in (63,126,252):
                    for K in (2,4,8):T.append(rij(f'{g} {so} {L//21} mnd beste {K}',kies(g,so,L,K)[0],A,B,m))
        T=np.array(T);print('versies',len(T),'t>=3:',int((T>=3).sum()),'t>=2:',int((T>=2).sum()),'hoogste %.1f'%T.max(),'gemiddeld %.1f'%T.mean())
    else:
        g,so,L,K=sys.argv[3],sys.argv[4],int(sys.argv[5]),int(sys.argv[6]);r,k=kies(g,so,L,K);rij('controle',r,2023,2026,2024);print({y:round(sr(r['high'],y,y),2) for y in range(2008,2027)});print({m:v for m,v in k.items() if m>='2022-10'})
