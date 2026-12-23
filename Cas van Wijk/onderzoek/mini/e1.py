# E: optiestromen (agressief gekochte calls min puts) -> index. Kiesjaren juni 2014 - 2022.
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
from concurrent.futures import ProcessPoolExecutor
EIND=19358
def doe(a):
    s,mk=a;f=pd.read_parquet(f'{U}k/flow/{s}.parquet').sort_values('ts');d,m=ny(f.ts.to_numpy());k=(m>=570)&(m<975)&(d<EIND);f=f[k];d,m=d[k],m[k];D,j=np.unique(d,return_inverse=True);b=(m-570)//5
    G=lambda x:(lambda A:(np.add.at(A,(j,b),x.to_numpy(float)),A)[1])(np.zeros((len(D),81)))
    cp=G(f.call_ask_premium-f.call_bid_premium);pp=G(f.put_ask_premium-f.put_bid_premium);tp=G(f.call_premium+f.put_premium);cv=G(f.call_ask_volume-f.call_bid_volume);pv=G(f.put_ask_volume-f.put_bid_volume);tv=G(f.call_volume+f.put_volume)
    cs=lambda x:np.concatenate([np.zeros((len(D),1)),np.cumsum(x,1)],1);C={n:cs(x) for n,x in dict(cp=cp,pp=pp,tp=tp,cv=cv,pv=pv,tv=tv).items()}
    P=Prijs(mk);d0=pd.to_datetime(D*86400,unit='s');t0=d0.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None).values.astype('datetime64[s]').astype('int64') # middernacht NY
    # let op zomertijd: middernacht + minuten klopt op handelsdagen
    T=np.r_[np.arange(30,390,30),385];q=t0[:,None]+(570+T)[None]*60;e=P.op(q.ravel()).reshape(q.shape);op=P.op(t0+570*60);sl=P.op(t0+955*60+0);sl2=P.op(t0+960*60-300);
    i=np.searchsorted(P.t,t0+960*60)-1;sc=np.where((t0+960*60-P.t[i])<=900,P.c[i],np.nan);pc=np.r_[np.nan,sc[:-1]];n5=np.r_[sc[5:],[np.nan]*5];n1=np.r_[sc[1:],np.nan]
    x60=P.op((q+3600).ravel()).reshape(q.shape);x60[:,T+60>390]=np.nan;x60[:,T+60==390]=np.where(True,sc[:,None],0)[:,[0]*int((T+60==390).sum())]
    k5=T//5;F={}
    def imb(a,b,t,l,r): return ((C[a][:,r]-C[a][:,l])-(C[b][:,r]-C[b][:,l]))/np.maximum(C[t][:,r]-C[t][:,l],1)
    for w,l in (('30m',np.maximum(k5-6,0)),('dag',k5*0)):
        F['calls-puts premie '+w]=(imb('cp','pp','tp',l,k5),w);F['calls-puts volume '+w]=(imb('cv','pv','tv',l,k5),w)
        F['alleen calls '+w]=((C['cp'][:,k5]-C['cp'][:,l])/np.maximum(C['tp'][:,k5]-C['tp'][:,l],1),w);F['alleen puts '+w]=((C['pp'][:,k5]-C['pp'][:,l])/np.maximum(C['tp'][:,k5]-C['tp'][:,l],1),w)
        F['drukte '+w]=(np.log(np.maximum(C['tp'][:,k5]-C['tp'][:,l],1)),w)
    dn=(C['cp'][:,-1]-C['pp'][:,-1]);dt=C['tp'][:,-1];r5n=pd.Series(dn).rolling(5).sum().shift(1).to_numpy();r5t=pd.Series(dt).rolling(5).sum().shift(1).to_numpy();F['calls-puts premie 5 dagen']=(np.repeat((r5n/r5t)[:,None],len(T),1),'5d');g1=np.r_[np.nan,(dn/dt)[:-1]];F['calls-puts premie gisteren']=(np.repeat(g1[:,None],len(T),1),'g')
    pr={'30m':np.log(e/np.c_[op,e[:,:-1]]),'dag':np.log(e/op[:,None])};pr['30m'][:,-1]=np.log(e[:,-1]/e[:,-2]);uit=[]
    zp={w:np.clip(zrol(x),-4,4) for w,x in pr.items()};A={}
    for n,(f0,w) in F.items():
        zf=np.clip(zrol(f0),-4,4);A[n]=zf
        if w in zp and 'drukte' not in n:
            z=zf;p=zp[w];ok=np.isfinite(z)&np.isfinite(p);xy=pd.DataFrame(np.where(ok,z*p,np.nan)).rolling(120,min_periods=40).mean().shift(1);xx=pd.DataFrame(np.where(ok,p*p,np.nan)).rolling(120,min_periods=40).mean().shift(1);A[n+' los van koers']=z-(xy/xx).to_numpy()*p
    X={'60m':x60,'slot':np.repeat(sc[:,None],len(T),1),'1 dag':np.repeat(n1[:,None],len(T),1),'5 dagen':np.repeat(n5[:,None],len(T),1)}
    h=np.searchsorted(D,17500)
    for n,zf in A.items():
        zf=np.clip(zf,-3,3)
        for xn,x in X.items():
            y=np.log(x/e)*1e4;kol=[len(T)-1] if 'dag' in xn else range(len(T)-1);y=y[:,kol];z=zf[:,kol];ok=np.isfinite(z)&np.isfinite(y)&(np.abs(y)<1500);p=np.where(ok,z*y,0);w=np.where(ok,np.abs(z),0);dd=ok.any(1);lin=p.sum()/w.sum();d5=p.sum(1)[dd]
            if xn=='5 dagen': d5=np.add.reduceat(d5,np.arange(0,len(d5),5))
            q=ok&(np.abs(z)>1.5);sg=np.sign(z)*y;v=np.where(q,sg,0).sum(1);uit.append([mk,s,n,xn,lin,tw(d5),int(q.sum()),sg[q].mean() if q.any() else np.nan,tw(v[q.any(1)]),sg[:h][q[:h]].mean(),sg[h:][q[h:]].mean()])
    return uit
if __name__=='__main__':
    with ProcessPoolExecutor(4) as E: R=sum(E.map(doe,(('SPY','US500'),('QQQ','US100'),('IWM','US2000'),('DIA','US30'))),[])
    print(len(R),'metingen (SPY/QQQ/IWM juni 2014-2022, DIA okt 2021-2022). + = mee met de optiekopers. Kosten hoog: US500 2.6, US100 2.2, US2000 10, US30 1.8')
    R.sort(key=lambda r:-abs(r[5] if np.isfinite(r[5]) else 0))
    for r in R[:30]: print('%-6s %-4s %-38s %-7s lineair %+6.2f bp (t %+4.1f) | sterk n %5d %+6.1f bp (t %+4.1f) helften %+.1f/%+.1f'%tuple(r))
