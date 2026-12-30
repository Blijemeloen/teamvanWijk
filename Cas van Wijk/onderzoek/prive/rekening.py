# Ronde 149 E7: sweep met break-even (bitcoin, ether) en goudtrend op een rekening. rekening.py <map h4> <map h1> <sweep-programma> <map m15> [bewaar.npz]
import sys,io,contextlib,numpy as np
H4,H1,PROG,M15=sys.argv[1:5];BEWAAR=sys.argv[5]if len(sys.argv)>5 else None
sys.argv=['x',H4,H1,PROG];import omvang as O
sys.argv=['x',H1,M15,PROG,H4,'/dev/null'];import blokken as K
from maten import *
DAG,J=O.DAG,O.J;D0,N=O.D0,len(O.DAG)
def recht(x): # (eerste dag, reeks) naar de kalender 2016 tot en met november 2026
    d0,r=x;u=np.zeros(N)
    for i in range(max(0,D0-d0),min(len(r),D0+N-d0)):u[d0+i-D0]=r[i]
    return u
LOS={} # goudposities los: 'uur' = lijst eenheden, 'dag' = deel van het saldo per dag
def delen(k=1.,trend=50):
    # crypto in keer het risico per trade; goud in keer het risico per eenheid (uur) en als deel van het saldo (dag)
    c=0
    for m in O.M:
        T=[q for s in range(6)for q in O.trades(*m,s,2,(f'trend={trend}',),k)];c=c+O.robot(T,*O.koers(m[0]),2,[x*k for x in m[1:3]])
    L,W=[],[]
    with contextlib.redirect_stdout(io.StringIO()):u=recht(K.uurtrend('GOUD',48,4,2/.875,1.2e-4*k,3e-5*k,1.7e-4*k,lijst=L));d=recht(K.dagmand(['GOUD'],False,1e-4*k,1.7e-4*k,0,W));b=recht(K.uurtrend('BTC',96,3,2/.9,5e-4*k,2e-4*k,5.5e-4*k))
    if k==1:LOS.update(uur=L,dag=recht(W[0]))
    return dict(crypto=c,goud_uur=u,goud_dag=d,btc_uur=b)
maand=lambda q:100*(np.exp(np.log1p(q).sum()*30.4375/len(q))-1)
jr=lambda q:[100*(np.prod(1+q[J==y])-1)for y in range(2016,2027)]
def inzet(r,pm):
    for a in np.geomspace(1e-4,60,2600):
        if(a*r).min()<=-1:return None
        if maand(a*r)>=pm:return a
def mengen(X,R,wc=2,wg=1):
    # evenveel schommeling als maat (R = de gewone kosten); crypto 2, goud 1 (half uur, half dag)
    return wc*X['crypto']/R['crypto'].std()+wg*.5*(X['goud_uur']/R['goud_uur'].std()+X['goud_dag']/R['goud_dag'].std())
def loten(q,n=2000,blok=60,jaren=11,zaad=1):
    # 11 jaar opnieuw geloot in blokken van 60 dagen: winst per maand, diepste val, verliesjaren
    g=np.random.default_rng(zaad);L=365*jaren;k=L//blok+1;s=g.integers(0,len(q)-blok,(n,k));i=(s[:,:,None]+np.arange(blok)).reshape(n,-1)[:,:L];w=np.log1p(q[i]);c=np.cumsum(w,1);v=(np.exp(c-np.maximum.accumulate(np.maximum(c,0),1))-1).min(1);j=w.reshape(n,jaren,365).sum(2);m=100*(np.exp(c[:,-1]*30.4375/L)-1)
    return m,v,(j<0).mean(),((j<0).sum(1)==0).mean()
def stemmen(k=1.,lijnen=(25,50,100,200),nacht=1.):
    # per munt alle trades van de sweep; het gewicht is het deel van de trendlijnen dat mee wijst
    uit={}
    for n,sp,gl,nt in O.M:
        U={}
        for t in lijnen:
            for v in range(6):
                for q in O.trades(n,sp,gl,nt*nacht,v,2,(f'trend={t}',),k):z=(q[0],q[2],v);U[z]=(q,U[z][1]+1/len(lijnen))if z in U else(q,1/len(lijnen))
        uit[n]=sorted((*q,w)for q,w in U.values())
    return uit
def echt(T,X,R,risico,goud=1.,rem=None,plaf=2.,saldo=None,prijs=None,stap=None,k=1.,dagen=None,vanaf=0,krediet=None,slot=None,slotmax=None,maat=None):
    """Rekening zoals een robot hem draait. T = trades per munt (stemmen), risico = deel van het vermogen per volle sweep-trade.
    Het bedrag op het spel staat vast bij de instap; elke dag plafond per munt (plaf x risico) en rem=(v,c) op nieuwe trades, goud en plafond.
    saldo + prijs + stap: hele lots alsof de munt nu 'prijs' kost (naar beneden afgerond, onder een halve kleinste lot niet). krediet: hoogstens zoveel keer het vermogen aan munten open (hefboom 1:2 = 2).
    slot (ronde 150): zwak slot op indexen = (rendement per index en dag, omvang per index en dag, gewicht tegenover goud); omvang vast bij de instap, bij hele lots met prijs['INDEX'] en stap['INDEX'] (een rij per index); slotmax: alle indexen samen hoogstens zoveel keer het vermogen
    maat (ronde 158): drie reeksen per dag (munten, goud, index) waarmee de inzet van die dag wordt vermenigvuldigd"""
    GL=bool(prijs)and'GOUD'in prijs;T={**T,'GOUD':LOS['uur']}if GL else T;KO={n:O.koers(n)for n in T};KS={m[0]:(m[1]*k,m[2]*k)for m in O.M};E=saldo or 1.;top=E;uit=[];N_=len(DAG);start={n:[[]for _ in range(N_)]for n in T};op={n:[]for n in T}
    fg=goud*risico*R['crypto'].std()/2;du=.5*fg/R['goud_uur'].std();dd=.5*fg/R['goud_dag'].std();gemist=klein=0;hef=[];n_=0;gem_g=0
    if slot is not None:
        sr,so,sg=slot;ds=sg*fg*(.5*(R['goud_uur']/R['goud_uur'].std()+R['goud_dag']/R['goud_dag'].std())).std()/sr.mean(0).std()/len(sr);sb=np.zeros(len(sr));gem_i=0;hi=[]
    gd=[];mw,mg,ms=(np.ones(N_),)*3 if maat is None else maat
    for n in T:
        for q in T[n]:
            i=int(q[0])//86400-D0
            if vanaf<=i<N_:start[n][i].append(q)
    for i in range(vanaf,N_ if dagen is None else min(N_,vanaf+dagen)):
        s=1. if rem is None else float(np.clip((E/top-rem[0])/rem[1],0,1));B=E;w=0.;h=0.
        w+=B*s*mg[i]*(du*X['goud_uur'][i]*(not GL)+dd*X['goud_dag'][i])
        if GL and LOS['dag'][i]>0:x=B*s*mg[i]*dd*LOS['dag'][i]/prijs['GOUD'];w+=B*s*mg[i]*dd*X['goud_dag'][i]*(np.floor(x/stap['GOUD']+.5)*stap['GOUD']/x-1) # dagtrend op hele lots
        if slot is not None:
            for m in range(len(sr)):
                if so[m,i]>0 and(i==vanaf or so[m,i-1]==0): # nieuwe trade vandaag: bedrag vast, eventueel op hele lots
                    sb[m]=B*s*ms[i]*ds if slotmax is None else min(B*s*ms[i]*ds,slotmax*B/len(sr)/so[m,i])
                    if prijs:st=prijs['INDEX'][m]*stap['INDEX'][m];x=sb[m]*so[m,i];y=np.floor(x/st+.5)*st;gem_i+=y==0;sb[m]*=y/x
                w+=sb[m]*sr[m,i]
            hi.append(sum(sb[m]*so[m,i]for m in range(len(sr)))/B)
        vol=sum(g/q[4]*KO[n][0][i-1]for n in T for g,q,_,_ in op[n]if n!='GOUD')if krediet else 0.
        for n in T:
            C,sd=KO[n];nieuw=[]
            for q in start[n][i]:
                g=(du*mg[i]if n=='GOUD'else risico*mw[i])*s*B*q[7]
                if krediet and n!='GOUD':
                    m=krediet*B-vol
                    if m<=0:klein+=1;continue
                    if g/q[4]*q[3]>m:g=m*q[4]/q[3];klein+=1
                if prijs:
                    # g/af eenheden bij de koers van toen; zelfde waarde bij de prijs van nu, in hele stappen
                    st=stap[n];e=g/q[4]*q[3]/prijs[n];a=np.floor(e/st+1e-9)*st
                    if a<=0 and e>=.5*st:a=st
                    if a<=0:gemist+=1;gem_g+=n=='GOUD';continue
                    g=a*prijs[n]/q[3]*q[4]
                n_+=1;vol+=g/q[4]*q[3]*(n!='GOUD');nieuw.append([g,q,q[3],0.])
            blijft=[]
            for g,q,vor,som in op[n]+nieuw:
                if int(q[1])//86400-D0<=i:w+=g*(q[5]-som)
                else:x=q[2]*(C[i]-vor)/q[4];w+=g*x;blijft.append([g,q,C[i],som+x])
            op[n]=blijft
            if not blijft or n=='GOUD':continue
            x=abs(sum(g*q[2]/q[4]for g,q,_,_ in blijft))*C[i]*sd[i];gr=plaf*risico*s*mw[i]*B
            if x>gr>0:
                c=gr/x;f=(1-c)*sum(g/q[4]for g,q,_,_ in blijft)*C[i];dag=i+D0;w-=f*(KS[n][0]*(3 if dag<17532 else .5)+KS[n][1]*(5 if dag<17532 else 1))
                for t in blijft:t[0]*=c
            h+=abs(sum(g*q[2]/q[4]for g,q,_,_ in blijft))*C[i]
        gd.append((sum(g*q[2]/q[4]for g,q,_,_ in op['GOUD'])*KO['GOUD'][0][i]if GL else 0.)/B+s*dd*(LOS['dag'][i]if len(LOS)else 0.));E+=w;uit.append(E/B-1);top=max(top,E);hef.append(h/max(E,1e-9))
        if E<=0:break
    return np.array(uit),dict(**({}if slot is None else dict(index_gemist=gem_i,index=np.array(hi))),goud=np.array(gd),goud_gemist=gem_g,gemist=gemist,klein=klein,trades=n_,hefboom=np.array(hef))
NU=dict(prijs=dict(BTC=59612.76,ETH=1665.49,GOUD=3658.01),stap=dict(BTC=.01,ETH=.1,GOUD=1.)) # munten 30 november, goud 18 december 2026; kleinste lot: 0,01 bitcoin, 0,1 ether (aangenomen), 1 ounce goud (0,01 lot)
def toon(n,q):print(f'{n:46} {maand(q):4.1f}%/mnd (2016-21 {maand(q[J<=2021]):4.1f}, 2022-26 {maand(q[J>2021]):4.1f}) val {100*val(q):.0f}% |',' '.join(f'{x:+.0f}'for x in jr(q)))
if __name__=='__main__':
    X=delen();X2=delen(2.);r=mengen(X,X);a=inzet(r,5);q=a*r;gr=[('sweep 2 : goud 1',r),('alleen sweep',X['crypto']),('sweep 1 : goud 1',mengen(X,X,1,1)),('sweep 3 : goud 1',mengen(X,X,3,1))]
    print('A. dagmodel, inzet voor 3, 4 en 5% per maand')
    for n,x in gr:
        print(f'{n}: Sharpe {sharpe(x):.2f} oud {sharpe(x[J<=2021]):.2f} nieuw {sharpe(x[J>2021]):.2f}')
        for pm in(3,4,5):toon(f'  {pm}% per maand',inzet(x,pm)*x)
    print('\nB. zelfde inzet, andere trendlengte van de sweep en minder geluk')
    L={t:delen(1.,t)['crypto']for t in(25,100,200)}
    for t,c in L.items():toon(f'trend {t} dagen in plaats van 50',a*mengen({**X,'crypto':c},X))
    v4=a*mengen({**X,'crypto':(X['crypto']+sum(L.values()))/4},X);toon('vier trendlengtes, elk een kwart',v4)
    for n in(5,10,20):w=q.copy();w[np.argsort(q)[::-1][:n]]=0;toon(f'zonder de {n} beste dagen',w)
    for n,w in(('geloot uit 2016-2026',q),('geloot uit 2022-2026',q[J>2021]),('geloot uit 2022-2026, vier trendlengtes',v4[J>2021])):m,d,vj,nul=loten(w);print(f'{n:42} middelste {np.median(m):.1f}%/mnd, val in 11 jaar middelste {100*np.median(d):.0f}% (1 op 10: {100*np.percentile(d,10):.0f}%), verliesjaar {100*vj:.0f}%, alle 11 jaren winst {100*nul:.0f}%')
    print('\nC. echte rekening: bedrag op het spel vast bij de instap, hefboom 1:2 op munten (hoogstens 1,9 keer het vermogen)')
    set1=lambda be=2,nacht=1.,k=1.:{n:sorted((*x,1.)for v in range(6)for x in O.trades(n,sp,gl,nt*nacht,v,be,(),k))for n,sp,gl,nt in O.M};T=set1();E=lambda T,ris=.0063,**w:echt(T,X,X,ris,krediet=1.9,**w)[0]
    e=E(T);toon('risico 0,63% per trade',e)
    for ris in(.0036,.0049,.0070,.0077):toon(f'risico {100*ris:.2f}% per trade',E(T,ris))
    toon('zonder break-even',E(set1(0)));toon('break-even bij +0,5',E(set1(1)));toon('vier trendlijnen stemmen',E(stemmen()));toon('dubbele kosten',echt(set1(2,1.,2.),X2,X,.0063,krediet=1.9,k=2.)[0])
    for f in(.625,.25):toon(f'rente op munten {20*f:.1f}% per jaar in plaats van 20%',E(set1(2,f)))
    toon('rem op de inzet: v=0,65 c=0,3, risico 0,79%',E(T,.0079,rem=(.65,.3)))
    print('start op 1 januari, hele lots bij de prijs van nu:')
    for ris,sal in[(.0063,x)for x in(5000,10000,25000)]+[(.0049,x)for x in(5000,10000,25000)]+[(.0036,x)for x in(10000,25000)]+[(.0077,10000)]:
        u=[echt(T,X,X,ris,krediet=1.9,vanaf=k[0],dagen=len(k),saldo=sal,**NU)for y in range(2016,2027)for k in[np.flatnonzero(J==y)]];print(f'  {sal:6} dollar, risico {100*ris:.2f}%',' '.join(f'{100*(np.prod(1+w)-1):+.0f}'for w,_ in u),f'| gemiste trades {sum(i["gemist"]for _,i in u)}, waarvan goud {sum(i["goud_gemist"]for _,i in u)}, van {sum(i["trades"]+i["gemist"]for _,i in u)} | laagste stand onder de inleg',' '.join(f'{min(0,100*(np.cumprod(1+w).min()-1)):.0f}'for w,_ in u))
    c=np.r_[1,np.cumprod(1+e)];s=range(0,N-364,7);j=np.array([c[i+365]/c[i]-1 for i in s])*100;l=np.array([c[i:i+366].min()/c[i]-1 for i in s])*100
    print(f'start elke week, na een jaar: middelste {np.median(j):+.0f}%, slechtste {j.min():+.0f}%, in de min {100*(j<0).mean():.0f}%; laagste stand onder de inleg: middelste {np.median(l):.0f}%, 1 op 10 {np.percentile(l,10):.0f}%, slechtste {l.min():.0f}%')
    ym=DAG.astype('datetime64[D]').astype('datetime64[M]');mm=np.array([100*(np.prod(1+e[ym==z])-1)for z in np.unique(ym)]);print(f'maanden: winst {100*(mm>0).mean():.0f}%, middelste {np.median(mm):+.1f}%, 5% of meer {100*(mm>=5).mean():.0f}%, slechtste {mm.min():.0f}%, beste {mm.max():+.0f}%')
    if BEWAAR:np.savez(BEWAAR,J=J,DAG=DAG,eind=e,**X,**{k+'_2':v for k,v in X2.items()})
