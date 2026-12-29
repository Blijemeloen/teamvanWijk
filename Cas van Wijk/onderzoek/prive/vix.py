# Ronde 155 B: VIX-premie, regel van Simon & Campasano (verkoop de VIX-future als hij meer dan 0,10 per dag naar de VIX zakt). vix.py <map> [nieuw]
# <map> = de dagbestanden per contract van Cboe (CFE_<maand><jaar>_VX.csv tot 2013, daarna VX_<vervaldag>.csv), zelf ophalen bij Cboe. Ze staan niet in de repo. De VIX zelf komt uit de databank.
# Rendement op de rekening bij hoogstens 10% inzet, kopen en verkopen op de open van de volgende dag. Zonder 'nieuw' alleen 2007-2021.
import csv,glob,os,re,sys,datetime as d,numpy as np
MAP=sys.argv[1]
def dag(s):
    s=s.strip()
    return d.date.fromisoformat(s) if '-' in s else (lambda q:d.date(int(q[2]),int(q[0]),int(q[1])))(s.split('/'))
def exp(y,m):
    y2,m2=(y+(m==12),m%12+1);f=d.date(y2,m2,1);f+=d.timedelta((4-f.weekday())%7+14);return f-d.timedelta(30)
C={}
for f in sorted(glob.glob(os.path.join(MAP,'*.csv'))):
    rows=[r for r in csv.reader(open(f)) if r and re.match(r'\d',r[0].strip())]
    b=f.split('/')[-1]
    if b.startswith('CFE_'):e=exp(2000+int(b[5:7]),'FGHJKMNQUVXZ'.index(b[4])+1)
    else:e=d.date.fromisoformat(b[3:13])
    D={}
    for r in rows:
        try:t=dag(r[0]);o,h,l,c,s=(float(x or 0) for x in r[2:7])
        except Exception as x:print(f,r,x);continue
        D[t]=(o,s,float(r[8] or 0),h,l)
    if e in C:
        for k,v in D.items():C[e].setdefault(k,v)
    else:C[e]=D
# contracten die hooguit 2 dagen schelen zijn dezelfde
for e in sorted(C):
    for g in list(C):
        if g!=e and abs((g-e).days)<=2 and len(C.get(e,{}))>=len(C[g]) and e in C:
            for k,v in C[g].items():C[e].setdefault(k,v)
            del C[g]
vix={}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','databank','gegevens','vix.csv')).read().split('\n')[1:]:
    if l:a=l.split(',');vix[d.date.fromisoformat(a[0])]=float(a[1])
G=d.date(2007,3,26) # tot die dag stonden de koersen keer tien
for e in C:
    for t,v in list(C[e].items()):
        if t<G and v[1]>60:C[e][t]=(v[0]/10,v[1]/10,v[2],v[3]/10,v[4]/10)
D=sorted(t for t in {t for q in C.values() for t in q} if t in vix and t>=d.date(2006,6,1));E=sorted(C)
nr={t:i for i,t in enumerate(D)}
def rest(t,e):
    if e in nr:return nr[e]-nr[t]
    return int(np.busday_count(t,e))
def reeks(in_=.10,uit=.05,min_=10,kost=.20,beide=False,later=1,cap=.10,doel=.01,rand=False):
    """dagreeks: rendement op de rekening bij doel% per gewone dagbeweging, hoogstens cap van de rekening. Handel op de open van dag+later (later=0: slot van dezelfde dag)"""
    n=len(D);r=np.zeros(n);pos=0;con=None;w=0;wis=0;hand=0;H=[];pend=None;w_=np.zeros(n)
    def slot(e,t):
        v=C[e].get(t);return v[1] if v and v[1]>0 else None
    vorig=None
    for i,t in enumerate(D):
        # keuze van gisteren uitvoeren op de open
        if pos and slot(con,t):
            a=slot(con,t);r[i]+=pos*w*(a-vorig)/vorig;basis=vorig;vorig=a
        if pend is not None:
            p2,c2,w2=pend;pend=None
            if (p2,c2)!=(pos,con) :
                if later==0:raise SystemExit
                # sluiten op de open: het deel van open naar slot terugdraaien
                if pos:
                    o=C[con][t][0] or C[con][t][1];r[i]-=pos*w*(vorig-o)/basis;r[i]-=w*kost/2/basis;hand+=1
                pos,con,w=p2,c2,w2
                if pos:
                    v=C[con][t];o=v[0] or v[1];r[i]+=pos*w*(v[1]-o)/o-w*kost/2/o;vorig=v[1];hand+=1
        w_[i]=pos*w
        # signaal op het slot
        k=[e for e in E if e>t and rest(t,e)>=min_ and slot(e,t)]
        if not k:continue
        e=k[0];f=slot(e,t);roll=(f-vix[t])/rest(t,e)
        q=pos
        if pos<=0 and roll<-in_ and beide:q=1
        elif pos>=0 and roll>in_:q=-1
        elif pos==-1 and roll<uit:q=0
        elif pos==1 and roll>-uit:q=0
        # schommeling van dit contract
        h=[slot(e,D[j]) for j in range(max(0,i-14),i+1)];h=[x for x in h if x];sd=np.std(np.diff(np.log(h))) if len(h)>5 else .05
        c2=e if q else None
        if q and pos==q and con and rest(t,con)>=min_:c2=con
        nw=min(cap,doel/max(sd,.01)) if q else 0
        if (q,c2)!=(pos,con):pend=(q,c2,nw)
    return r,w_,hand
J=np.array([t.year for t in D])
def sh(r):return r.mean()/r.std()*252**.5 if r.std()>0 else 0
def toon(n,k):
    r,w,h=reeks(**k);a=(J>=2007)&(J<=2015);b=(J>=2016)&(J<=2021);c=J>=2022
    s=f'{n:28} {sh(r[a]):5.2f} {sh(r[b]):5.2f}';j=range(2007,2022)
    if NIEUW:s+=f' {sh(r[c]):5.2f}';j=range(2022,2027)
    m=a|b if not NIEUW else c;x=np.cumprod(1+r[m]);v=(x/np.maximum.accumulate(x)-1).min()
    print(s,f'| val {100*v:5.1f}% slechtste dag {100*r[m].min():5.1f}% | in de markt {100*(w[m]!=0).mean():3.0f}% trades {h/2/len(set(J)):3.0f}/jr |',' '.join(f'{100*r[J==y].sum():+.0f}' for y in j))
NIEUW='nieuw' in sys.argv[2:]
if __name__=='__main__':
    print('dagen',len(D),D[0],D[-1]);print('Sharpe 2007-15, 2016-21; winst per jaar in % van de rekening bij hoogstens 10%')
    for n,k in (('V1 verkoop',{}),('V2 beide kanten',dict(beide=True)),('grens 0,05/0,025',dict(in_=.05,uit=.025)),('grens 0,15/0,075',dict(in_=.15,uit=.075)),('minstens 5 dagen',dict(min_=5)),('contract later (30 dagen)',dict(min_=30)),('dubbele kosten',dict(kost=.40)),('zonder kosten',dict(kost=0.))):toon(n,k)
