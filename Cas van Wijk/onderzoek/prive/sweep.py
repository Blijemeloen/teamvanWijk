# Ronde 149 A: uitkomsten van sweep.cpp per groep. sweep.py <map> <van> <tot> [versienummers] ; zonder nummers: de beste versies volgens de eis
import sys,os,numpy as np
m,van,tot=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);kies=[int(x) for x in sys.argv[4:]]
G={'valuta':'AUDUSD EURGBP EURJPY EURUSD GBPJPY GBPUSD NZDUSD USDCAD USDCHF USDJPY'.split(),'metaal':'GOUD ZILVER PLATINA PALLADIUM KOPER'.split(),'index':'US500 US100 US30 US2000 GER40 UK100 FRA40 EU50 JP225 AUS200 HK50'.split(),'energie en granen':'WTI BRENT NATGAS MAIS SOJA SUIKER TARWE'.split(),'crypto':['BTC','ETH'],'goud':['GOUD'],'euro':['EURUSD']}
G['alles']=sum((G[g] for g in('valuta','metaal','index','energie en granen','crypto')),[])
NIV=['gisteren','Azie','vorige week','draaipunt H1','draaipunt H4','gelijke toppen'];DOEL=['1R','2R','3R','5R','24 uur'];BE=['geen BE','BE +0,5R','BE +1R'];FIL=['alles','trend mee','tegen trend'];TIJD=['hele dag','Londen en NY']
naam=lambda n:f"{NIV[n//270]}, C{n//90%3+1}, doel {DOEL[n//6%15//3]}, {BE[n//6%15%3]}, {FIL[n//2%3]}, {TIJD[n%2]}"
X={}
for f in os.listdir(m):
    a=np.zeros((1620,24,4))
    for r in open(f'{m}/{f}'):x=r.split(';');a[int(x[0]),int(x[1])-2004]=[float(q) for q in x[2:]]
    X[f[:-4]]=a
J=slice(van-2004,tot-2003)
for g,L in G.items():
    if not any(q in X for q in L):continue
    A=sum(X[q] for q in L if q in X)[:,J];n=A[...,0].sum(1);s=A[...,1].sum(1);q=A[...,2].sum(1);w=A[...,3].sum(1);gem=s/np.maximum(n,1);sd=np.sqrt(np.maximum(q/np.maximum(n,1)-gem**2,1e-9));t=gem/sd*np.sqrt(n);goed=(A[...,1]>0).sum(1);ok=n>=100
    slaagt=ok&(gem>=.05)&(t>=3)&(goed>=tot-van);print(f'\n== {g}: {int(ok.sum())} versies met 100 trades of meer, {100*(gem[ok]>0).mean():.0f}% boven nul, middelste {np.median(gem[ok]):+.3f}R, geslaagd {int(slaagt.sum())}')
    if g in('valuta','metaal','index','crypto','alles'):
        i=np.arange(1620)
        for lab,k in(('break-even',[(BE[b],i//6%15%3==b) for b in range(3)]),('doel',[(DOEL[b],i//6%15//3==b) for b in range(5)]),('bevestiging',[(f'C{b+1}',i//90%3==b) for b in range(3)]),('niveau',[(NIV[b],i//270==b) for b in range(6)]),('filter',[(FIL[b],i//2%3==b) for b in range(3)])):
            print('  ',lab+':',' | '.join(f'{x} {np.average(gem[z&ok],weights=n[z&ok]):+.3f}R {100*w[z&ok].sum()/n[z&ok].sum():.0f}% raak' for x,z in k if (z&ok).any()))
    for k in (kies or np.argsort(-np.where(ok,t,-99))[:4]):print(f'   {k:4} {naam(k)}: {int(n[k])} trades, {gem[k]:+.3f}R, t {t[k]:.1f}, raak {100*w[k]/max(n[k],1):.0f}%, jaren winst {goed[k]}/{tot-van+1}',' '.join(f'{van+y}:{A[k,y,1]/max(A[k,y,0],1):+.2f}' for y in range(tot-van+1)))
