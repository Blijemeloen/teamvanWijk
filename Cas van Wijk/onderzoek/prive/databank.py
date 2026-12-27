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
_label=W.label
def label(naam,n,te,ts,kant):
    if naam[0]!='D':return _label(naam,n,te,ts,kant)
    s=SIG[naam][(te//86400).astype(int)];return s*kant if naam=='D9:0'else s
W.label=label;NAAM={'D1:0':('slot','VVIX hoog'),'D2:0':('slot','aandelen bewegen samen'),'D3:0':('slot','SKEW laag'),'D4:0':('slot','kas overheid daalt'),'D5:0':('goud','onrust olie hoog'),'D6:0':('goud','bezit Fed groeit'),'D7:0':('goud','kas overheid daalt'),'D8:0':('goud','slappe veiling 10 jaar'),'D9:0':('sweep','geld in de markt groeit'),'D10:0':('sweep','VVIX hoog')}
W.PROEF.clear();W.PROEF.update({k:(b,SW if b=='sweep'else LG,u)for k,(b,u)in NAAM.items()})
if __name__=='__main__':
    print('gunstig in % van de dagen 2016-2021:',{k:int(round(100*(SIG[k][D0:dn('2022-01-01')]>0).mean()))for k in NAAM},'eerste dag met signaal:',{k:str(np.datetime64(int(np.flatnonzero(SIG[k][D1:])[0])+D1,'D'))for k in NAAM})
    with PP(2)as pool:
        for naam in(NAAM if sys.argv[1]=='kies'else sys.argv[2:]):
            b,ramen,uit=W.PROEF[naam]
            if sys.argv[1]=='controle':ramen=((ramen[-1][1]+1,EIND),)
            h,t,beter,m,_=proef(naam,pool,ramen);ok=all(y>x for x,y in h)and beter>=(95 if sys.argv[1]=='kies'else 80)and m[1]>m[0]
            print(f'{b+" "+naam+" "+uit:38}',' | '.join(f'{x:.2f}->{y:.2f}'for x,y in h),f'| samen {t[0]:.2f}->{t[1]:.2f}; beter dan {beter:.0f}%; rekening {m[0]:.1f}->{m[1]:.1f}','GESLAAGD'if ok else'',flush=True)
