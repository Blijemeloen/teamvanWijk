# Ronde 100: welke verschillen blijven staan? python3 -I -B niveau/controle.py <uit> <npz>. Keuze 2005-2022 (vijf paren) en daarna eenmalig beide controles.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import analyse as Q
from model2 import onrust
U,N=sys.argv[1:3];A,Z=Q.laad(U,N,Q.A),Q.laad(U,N,Q.Z)
for D in(A,Z):
    D['onrust']=onrust(D)
S={'keuze 2005-2022':(A,A['jaar']<=2022),'controle a 2023-2026':(A,A['jaar']>2022),'controle b andere paren 2005-2022':(Z,Z['jaar']<=2022),'controle b andere paren 2023-2026':(Z,Z['jaar']>2022)}
F={ 'vaak gedraaid (10+) tegen nooit':(lambda D:D['n']>=10,lambda D:D['n']==0),'piek in draaipunten tegen gewoon':(lambda D:(D['n']-D['omg'])/np.sqrt(np.maximum(D['omg'],.5))>=2.5,lambda D:(D['n']-D['omg'])/np.sqrt(np.maximum(D['omg'],.5))<.5),
 '3x of vaker gehouden tegen laatst gebroken':(lambda D:(D['bez']>0)&(D['houd']>=3),lambda D:(D['bez']>0)&(D['houd']==0)),'orderblock H4/D1 vers en sterk tegen geen':(lambda D:(D['ob4']>=1)|(D['obd']>=1),lambda D:(D['ob4']==0)&(D['obd']==0)),
 'orderblock H1/H4/D1 vers tegen geen':(lambda D:(D['ob1']>0)|(D['ob4']>0)|(D['obd']>0),lambda D:(D['ob1']==0)&(D['ob4']==0)&(D['obd']==0)),'rond getal 00/50 tegen overige':(lambda D:D['k20']%10==0,lambda D:D['k20']%10!=0),
 'veel tijd op prijs tegen weinig':(lambda D:D['tijdr']>=1.5,lambda D:D['tijdr']<.5),'top/bodem vorige week of maand tegen geen':(lambda D:(D['vw']==1)|(D['vm']==1),lambda D:(D['vw']==0)&(D['vm']==0)),
 'rustige markt tegen onrustige':(lambda D:D['onrust']<np.log(.75),lambda D:D['onrust']>np.log(1.2)),'tegen de 20-daagse trend in kopen/verkopen tegen mee':(lambda D:D['trend']<=-4,lambda D:D['trend']>=1.5)}
for b in('25','50','100'):
    print(f'== {int(b)/100} ATR: kans op draaien, groep tegen vergelijking')
    for f,(g,h) in F.items():
        r=[]
        for s,(D,m) in S.items():
            y=(D['y'+b]+D['z'+b])/2;k=m&~np.isnan(y);a,c=k&g(D),k&h(D);v,t=Q.verschil(y,D['week'],a,c);r.append(f"{100*y[a].mean():.1f}/{100*y[c].mean():.1f} {100*v:+.1f} t {t:.1f}")
        print(f'  {f:52}',' | '.join(r))
print('kolommen:',' | '.join(S))
