# Ronde 153 B: reeksen uit ../databank als weging van sweep, zwak slot en goudtrend, met de proef van weging.py. databank.py kies | databank.py controle <naam> ...   (TVW_DATA zoals in basis.py; databank eerst bijwerken)
import sys,os,csv
import weging as W
from weging import *
DB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','databank','gegevens')
def lees(id,na):
    """per dag de laatst bekende waarde, plus de lijst zelf: (dag bekend, waarde)"""
    M={}
    with open(os.path.join(DB,id+'.csv'))as f:
        for r in csv.DictReader(f):M.setdefault(r['datum'],float(r['waarde']))
    d=np.array([dn(x)+na for x in M]);return d,np.array(list(M.values()))
def hoog(id,na=1,k=252):
    d,v=lees(id,na);u=np.zeros(MX);j=np.searchsorted(d,ALLE,'right')-1
    for t in range(D1,EIND+1):
        if j[t]>=k and t-d[j[t]]<15:u[t]=1 if v[j[t]]>np.median(v[j[t]-k:j[t]])else-1
    return u
def groei(id,na,k):
    d,v=lees(id,na);u=np.zeros(MX);j=np.searchsorted(d,ALLE,'right')-1;m=(j>=k)&(ALLE<=EIND);u[m]=np.sign(v[j[m]]-v[j[m]-k]);return u
def opdag(id,na):d,v=lees(id,na);j=np.searchsorted(d,ALLE,'right')-1;return np.where(j>=0,v[np.maximum(j,0)],np.nan)
def geld():
    d,v=lees('reverse_repo',1);r=np.nan_to_num(opdag('reverse_repo',1));x=opdag('fed_bezit',2)-opdag('schatkist',1)-r;u=np.zeros(MX);u[28:]=np.nan_to_num(np.sign(x[28:]-x[:-28]));return u
dv,vv=lees('veiling_10j',1);u=np.zeros(MX);jv=np.searchsorted(dv,ALLE,'right')-1
for t in range(D1,EIND+1):
    if jv[t]>=12:u[t]=1 if vv[jv[t]]<vv[jv[t]-12:jv[t]].mean()else-1
SIG.update({'D1:0':hoog('vvix'),'D2:0':hoog('cor1m'),'D3:0':-hoog('skew'),'D4:0':-groei('schatkist',1,20),'D5:0':hoog('ovx'),'D6:0':groei('fed_bezit',2,13),'D7:0':-groei('schatkist',1,20),'D8:0':u,'D9:0':geld(),'D10:0':hoog('vvix')})
# ---------- Ronde 154 D: alle reeksen tegelijk, een drempel voor alle pogingen samen. databank.py alles <map met T;-regels van de Azie-trades per jaar> [controle <bron> <signaal, of samen>]
def reeksen():
    import json,subprocess;return json.loads(subprocess.run(['node','-e',"console.log(JSON.stringify(require('./Programma/bronnen.cjs').REEKSEN.map(r=>[r.id,r.na])))"],cwd=os.path.join(DB,'..'),capture_output=True,text=True,check=True).stdout)
def signalen():
    """per dag en reeks +1/-1/0: hoog (boven de middelste waarde van het jaar voor dat getal) en stijgt (tegen 28 dagen eerder); 0 = niet bekend of ouder dan 45 dagen"""
    import pandas as pd;U=[];N=[]
    for id,na in reeksen():
        d,v=lees(id,na);i=np.argsort(d,kind='stable');d,v=d[i],v[i];r=pd.Series(v,index=pd.to_datetime(d,unit='D')).rolling('365D',closed='left');m=np.where((r.count()>=8)&(d-d[0]>=300),r.median(),np.nan);k=np.searchsorted(d,d-28,'right')-1;q=np.where(k>=0,v[np.maximum(k,0)],np.nan)
        j=np.searchsorted(d,ALLE,'right')-1;ok=(j>=0)&(ALLE-d[np.maximum(j,0)]<=45)
        for naam,w in(('hoog',m),('stijgt',q)):U.append(np.where(ok,np.nan_to_num(np.sign(v-w))[np.maximum(j,0)],0));N.append(id+' '+naam)
    return np.array(U,dtype=np.float32).T,N
def trades(map_):
    """per bron: dag van instap, dag van uitstap, uitslag in R; goudtrend en bitcointrend met de regel van de robot, Azie uit de robot zelf"""
    import io,contextlib,glob;from basis import K;u={}
    with contextlib.redirect_stdout(io.StringIO()):
        L=[];h=K.H1;K.H1=S+'h1oud';K.uurtrend('GOUD',48,4,2/.875,1.2e-4,3e-5,1.7e-4,lijst=L);K.H1=h;L=[x for x in L if x[0]<D0*86400];M_=[];K.uurtrend('GOUD',48,4,2/.875,1.2e-4,3e-5,1.7e-4,lijst=M_);u['goud']=L+[x for x in M_ if x[0]>=D0*86400];L=[];K.uurtrend('BTC',96,4,2/.875,7e-4,2e-4,8.3e-4,lijst=L);u['btc']=L
    L=[]
    for p in sorted(glob.glob(map_+'/*.txt')):
        for l in open(p):
            x=l.strip().split(';')
            if x[3]=='1'and x[11]!='o':a,st,b=float(x[6]),float(x[7]),float(x[10]);L.append((int(x[5]),int(x[9]),0,0,0,(b-a)*int(x[4])/abs(a-st)))
    u['azie']=L;return{b:(np.array([x[0]for x in L])//86400).astype(int)*1 for b,L in u.items()},{b:(np.minimum(np.array([x[1]for x in L]),1e10)//86400).astype(int)for b,L in u.items()},{b:np.array([x[5]for x in L],dtype=np.float32)for b,L in u.items()}
def tw(X,r):
    """t-waarde per signaal: gaan trades beter bij +1 dan bij -1"""
    A=np.abs(X);n=np.maximum(A.sum(0),1);g=X.sum(0)/n;m=r@A/n;v=np.maximum((r*r)@A/n-m*m,1e-9);return(r@X-n*g*m)/np.sqrt(np.maximum(n*(1-g*g)*v,1e-6))
def leer(X,in_,uit,r,jaren):
    """elk jaar opnieuw geleerd uit trades die toen al dicht waren: +1 = groter, -1 = kleiner"""
    s=np.zeros(len(r),np.float32)
    for y in jaren:
        a=dn(f'{y}-01-01');t=uit<a;z=(in_>=a)&(in_<dn(f'{y+1}-01-01'));Q_=X[t]
        if not z.any():continue
        b=np.linalg.solve(Q_.T@Q_+20*len(Q_)*np.eye(X.shape[1],dtype=np.float32),(r[t]-r[t].mean())@Q_);s[z]=np.sign(X[z]@b-np.median(Q_@b))
    return s
RAAM={'goud':((2007,2015),(2016,2021),2010),'btc':((2016,2018),(2019,2021),2018),'azie':((2018,2019),(2020,2021),2020)}
def alles(map_):
    X,N=signalen();I,U,R=trades(map_);rng=np.random.default_rng(154);print(len(N)//2,'reeksen,',len(N),'signalen');B={}
    for b,(h1,h2,y0)in RAAM.items():
        lo,hi=dn(f'{h1[0]}-01-01'),dn(f'{h2[1]}-12-31');m=(I[b]>=lo)&(I[b]<=hi)&(U[b]<=hi);i,u,r=I[b][m],U[b][m],R[b][m];k=((X[lo:hi+1]!=0).sum(0)>=1095)&((X[i]!=0).sum(0)>=100);B[b]=(lo,hi,i,u,r,np.flatnonzero(k),y0,dn(f'{h2[0]}-01-01'));print(f'{b}: {len(r)} trades {h1[0]}-{h2[1]}, gemiddeld {r.mean():+.3f}R, {k.sum()} signalen met genoeg gegevens')
    def rij(b,s):lo,hi,i,u,r,k,y0,mid=B[b];return X[lo+(i-lo+s)%(hi-lo+1)][:,k]
    top=[];boven=[]
    for _ in range(1000):
        T=[np.abs(tw(rij(b,int(rng.integers(60,B[b][1]-B[b][0]-60))),B[b][4]))for b in B];top.append(max(t.max()for t in T));boven.append([(t>2).sum()for t in T])
    gr=np.percentile(top,95);print(f'drempel voor alles samen: t {gr:.2f} (gewoonlijk is de hoogste {np.median(top):.2f})')
    for n,(b,q)in enumerate(B.items()):
        lo,hi,i,u,r,k,y0,mid=q;Z=rij(b,0);t=tw(Z,r);a,c=tw(Z[i<mid],r[i<mid]),tw(Z[i>=mid],r[i>=mid]);print(f'{b}: {(np.abs(t)>2).sum()} signalen boven t 2, bij toeval {np.mean([x[n]for x in boven]):.0f} (95% van de keren hoogstens {np.percentile([x[n]for x in boven],95):.0f})')
        for j in np.argsort(-np.abs(t))[:6]:print(f'   {N[k[j]]:32} t {t[j]:+.2f} | helften {a[j]:+.2f} {c[j]:+.2f} | kans dat toeval dit haalt {100*np.mean(np.array(top)>=abs(t[j])):.0f}%','DOOR'if abs(t[j])>gr and a[j]*c[j]>0 else'')
        J_=range(y0,int(str(np.datetime64(hi,'D'))[:4])+1);s=leer(Z,i,u,r,J_);w=1+.5*s;f=s!=0;g=lambda s_,z:float(tw(s_[z][:,None],r[z])[0]);wm=(y0+J_[-1]+1)//2;e=dn(f'{wm}-01-01');ech=g(s,f);los=[]
        for _ in range(200):s_=leer(rij(b,int(rng.integers(60,hi-lo-60))),i,u,r,J_);los.append(g(s_,s_!=0))
        print(f'   alles samen {y0}-{J_[-1]}: gemiddeld {r[f].mean():+.3f}R -> {(w*r)[f].sum()/w[f].sum():+.3f}R per eenheid inzet; helften t {g(s,f&(i<e)):+.2f} {g(s,f&(i>=e)):+.2f}, samen {ech:+.2f}, beter dan {100*np.mean(np.array(los)<ech):.0f}% van de verschoven proeven')
_label=W.label
def label(naam,n,te,ts,kant):
    if naam[0]!='D':return _label(naam,n,te,ts,kant)
    s=SIG[naam][(te//86400).astype(int)];return s*kant if naam=='D9:0'else s
W.label=label;NAAM={'D1:0':('slot','VVIX hoog'),'D2:0':('slot','aandelen bewegen samen'),'D3:0':('slot','SKEW laag'),'D4:0':('slot','kas overheid daalt'),'D5:0':('goud','onrust olie hoog'),'D6:0':('goud','bezit Fed groeit'),'D7:0':('goud','kas overheid daalt'),'D8:0':('goud','slappe veiling 10 jaar'),'D9:0':('sweep','geld in de markt groeit'),'D10:0':('sweep','VVIX hoog')}
W.PROEF.clear();W.PROEF.update({k:(b,SW if b=='sweep'else LG,u)for k,(b,u)in NAAM.items()})
if __name__=='__main__'and sys.argv[1]=='alles':alles(sys.argv[2])
elif __name__=='__main__':
    print('gunstig in % van de dagen 2016-2021:',{k:int(round(100*(SIG[k][D0:dn('2022-01-01')]>0).mean()))for k in NAAM},'eerste dag met signaal:',{k:str(np.datetime64(int(np.flatnonzero(SIG[k][D1:])[0])+D1,'D'))for k in NAAM})
    with PP(2)as pool:
        for naam in(NAAM if sys.argv[1]=='kies'else sys.argv[2:]):
            b,ramen,uit=W.PROEF[naam]
            if sys.argv[1]=='controle':ramen=((ramen[-1][1]+1,EIND),)
            h,t,beter,m,_=proef(naam,pool,ramen);ok=all(y>x for x,y in h)and beter>=(95 if sys.argv[1]=='kies'else 80)and m[1]>m[0]
            print(f'{b+" "+naam+" "+uit:38}',' | '.join(f'{x:.2f}->{y:.2f}'for x,y in h),f'| samen {t[0]:.2f}->{t[1]:.2f}; beter dan {beter:.0f}%; rekening {m[0]:.1f}->{m[1]:.1f}','GESLAAGD'if ok else'',flush=True)
