# Ronde 113: startlicht. Op welke dag koop je de challenge? python3 -I mini/licht.py <map met j-*.json van breed/jacht.cjs> kies|controle <uitmap duur 2007-2017 goud>,<2018-2022> [... of voor controle: licht map,map,map,map]
# Elke kalenderdag is een start van 1.3 (fase 1 = v13.json, fase 2 = h13.json, gemaakt met p38 en "duur"). Een licht gebruikt alleen slotkoersen van vóór de startdag.
import sys,os,glob,json,numpy as np,pandas as pd
J,doe=sys.argv[1:3];KAL=pd.bdate_range('2004-01-01','2026-12-18')
def slot(f):
    c=pd.Series({int(k):v for k,v in json.load(open(f))['slot'].items()}).sort_index();c.index=pd.to_datetime(c.index,unit='D');c=c[c.index.weekday<5]
    return c.reindex(KAL).ffill(limit=5)
C={os.path.basename(f)[2:-5]:slot(f) for f in sorted(glob.glob(J+'/j-*.json'))};R={n:np.log(c).diff() for n,c in C.items()}
kracht=lambda n,W:R[n].rolling(W,min_periods=int(W*.9)).sum()/(R[n].rolling(W,min_periods=int(W*.9)).std()*W**.5)
G={W:kracht('XAU',W) for W in (63,126,252)};B={W:kracht('BTC5',W) for W in (63,126,252)}
RANG={W:pd.concat({n:kracht(n,W) for n in C},axis=1).rank(axis=1,ascending=False)['XAU'].where(G[W].notna()) for W in (126,252)}
vol=R['XAU'].rolling(20).std();VR=vol/vol.rolling(750,min_periods=250).median()
def lichten(lijn):
    # naam -> (reeks 0/1 per werkdag, buren); lijn = functie die per kalenderdag de stand van 1.3 geeft
    L={}
    for W in (63,126,252):
        for g in (0,1,1.5):L[f'goud {W} >= {g}']=G[W]>=g
        for g in (0,1):L[f'goud en BTC {W} >= {g}']=(G[W]>=g)&((B[W]>=g)|B[W].isna())
        L[f'goud {W} >= 1 en druk']=(G[W]>=1)&(VR>=1)
    for W in (126,252):
        for K in (2,4,8):L[f'goud bij beste {K} op {W}']=RANG[W]<=K
    for g in (1,1.25):L[f'druk >= {g}']=VR>=g
    for N in (120,250):L[f'lijn 1.3 hoger dan {N} dagen terug']=lijn(N)
    return L
BUUR={}
for i,W in enumerate((63,126,252)):
    o=[x for j,x in enumerate((63,126,252)) if abs(i-j)==1]
    for g,n in ((0,(1,)),(1,(0,1.5)),(1.5,(1,))):BUUR[f'goud {W} >= {g}']=[f'goud {W} >= {x}' for x in n]+[f'goud {x} >= {g}' for x in o]
    for g in (0,1):BUUR[f'goud en BTC {W} >= {g}']=[f'goud en BTC {W} >= {1-g}']+[f'goud en BTC {x} >= {g}' for x in o]
    BUUR[f'goud {W} >= 1 en druk']=[f'goud {x} >= 1 en druk' for x in o]
for W in (126,252):
    for K,n in ((2,(4,)),(4,(2,8)),(8,(4,))):BUUR[f'goud bij beste {K} op {W}']=[f'goud bij beste {x} op {W}' for x in n]+[f'goud bij beste {K} op {378-W}']
BUUR['druk >= 1']=['druk >= 1.25'];BUUR['druk >= 1.25']=['druk >= 1'];BUUR['lijn 1.3 hoger dan 120 dagen terug']=['lijn 1.3 hoger dan 250 dagen terug'];BUUR['lijn 1.3 hoger dan 250 dagen terug']=['lijn 1.3 hoger dan 120 dagen terug']
class Set:
    def __init__(s,map):
        a=json.load(open(map+'/v13.json'));b=json.load(open(map+'/h13.json'));s.D=a['D'];s.jaren=a['jaren'];F=a['dagen'];H=b['dagen'];einde=a['endT']/864e5;s.dag=[];s.ok=[]
        s.stand={int(k):v for k,v in a['lijn']} # hele resultaatlijn, ook van vóór het eerste jaar
        for k in sorted(map_int(F)):
            y=(np.datetime64('1970-01-01')+k).astype('datetime64[Y]').astype(int)+1970
            if y not in s.jaren or k+s.D>einde:continue
            e=(k+s.D)*864e5;f=F[str(k)][0];ok=0
            if f[0]==1 and f[1]<e:
                d2=int(f[2]//864e5)+1
                if d2*864e5<e:
                    g=H[str(d2)][1];ok=int(g[0]==1 and g[1]<e)
            s.dag.append(k);s.ok.append(ok)
        s.dag=np.array(s.dag);s.ok=np.array(s.ok);s.jr=(s.dag.astype('datetime64[D]').astype('datetime64[Y]').astype(int)+1970)
    def lijn(s,N):
        st=pd.Series(s.stand).sort_index();st=st.reindex(range(st.index[0],st.index[-1]+1)).ffill(limit=5);g=(st/st.shift(N)>1).where(st.shift(N).notna());g.index=pd.to_datetime(g.index,unit='D')
        return g.shift(-1).reindex(KAL)==1 # stand bij het begin van morgen = slot van vandaag
    def groen(s,l):
        w=pd.to_datetime(s.dag,unit='D');p=KAL.searchsorted(w)-1;return l.to_numpy()[p] # laatste werkdag vóór de startdag
def map_int(F):return [int(k) for k in F]
def meet(s,l,y0,y1):
    k=(s.jr>=y0)&(s.jr<=y1);g=s.groen(l)&k;n=g.sum();kans=s.ok[g].mean()*100 if n else float('nan');wis=int((np.diff(np.r_[0,s.groen(l)[k].astype(int)])==1).sum());return n/k.sum()*100,kans,s.ok[k].mean()*100,wis
if doe=='kies':
    a,b=[Set(m) for m in sys.argv[3].split(',')];BL=[(a,2007,2012),(a,2013,2017),(b,2018,2022)];LA=lichten(a.lijn);LB=lichten(b.lijn);U={}
    print('alle dagen:',' | '.join('%d-%d %.0f%%'%(y0,y1,s.ok[(s.jr>=y0)&(s.jr<=y1)].mean()*100) for s,y0,y1 in BL))
    for n in LA:U[n]=[meet(s,(LA if s is a else LB)[n],y0,y1) for s,y0,y1 in BL]
    W={n:np.array([x[1]-x[2] for x in u]) for n,u in U.items()};goed=[]
    for n,u in U.items():
        ok=min(x[0] for x in u)>=20 and np.nanmin(W[n])>0 and all((W[q]>0).sum()>=2 for q in BUUR[n]);goed.append(n) if ok else None
        print(('* ' if ok else '  ')+n.ljust(36),' | '.join('groen %3.0f%% kans %3.0f%% (%+3.0f) %2dx aan'%(x[0],x[1],x[1]-x[2],x[3]) for x in u),'| gemiddeld %+.1f'%np.nanmean(W[n]))
    print(len(U),'lichten; door:',sorted(goed,key=lambda n:-np.nanmean(W[n])))
else:
    n=sys.argv[3]
    for m in sys.argv[4].split(','):
        s=Set(m);l=lichten(s.lijn)[n];r=[(y,)+meet(s,l,y,y) for y in s.jaren];q=meet(s,l,s.jaren[0],s.jaren[-1])
        print(os.path.basename(m).ljust(12),' | '.join('%d groen %3.0f%% kans %3.0f%% (alle %2.0f%%)'%(y,x0,x1,x2) for y,x0,x1,x2,_ in r),'| samen groen %.0f%% kans %.0f%% (alle %.0f%%)'%q[:3])
