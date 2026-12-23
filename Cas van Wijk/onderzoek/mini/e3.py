# E, laatste deel: optiestromen van losse aandelen -> het aandeel zelf, marktneutraal (vijf hoogste min vijf laagste). Kiesjaren okt 2021 - 2022. Winst per been in bp.
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *;import glob,os
M=U+'k/dag/';SY=[s for s in sorted(os.path.basename(f)[:-4] for f in glob.glob(M+'*.dag')) if os.path.exists(f'{U}k/flow/{s}.parquet')]
van,tot=(int(a) for a in sys.argv[1:3])
def lees(s):
    a=np.fromfile(M+s+'.dag',np.int32,1)[0];b=np.fromfile(M+s+'.dag',np.int32,1+2*a);return b[1:1+a].copy(),np.fromfile(M+s+'.dag',np.float32,offset=4+8*a).reshape(5,a,390)
DD=np.unique(np.concatenate([lees(s)[0] for s in SY]));DD=DD[(DD>=van)&(DD<=tot)];nD,nS=len(DD),len(SY);dn=(pd.to_datetime(DD.astype(str)).values.astype('datetime64[D]')).astype(int)
O=np.full((nS,nD,390),np.nan,np.float32);C=O.copy();FL={k:np.zeros((nS,nD,79),np.float32) for k in ('cp','pp','tp','cv','pv','tv')}
for i,s in enumerate(SY):
    d,A=lees(s);k=np.isin(d,DD);j=np.searchsorted(DD,d[k]);o=A[0][k];c=A[3][k];f=np.where(np.isfinite(c),np.arange(390),-1);np.maximum.accumulate(f,1,out=f);cf=np.take_along_axis(c,np.maximum(f,0),1);cf[f<0]=np.nan;O[i,j]=np.where(np.isfinite(o),o,cf);C[i,j]=cf
    f=pd.read_parquet(f'{U}k/flow/{s}.parquet');d,m=ny(f.ts.to_numpy());k=(m>=570)&(m<960)&np.isin(d,dn);f=f[k];d,m=d[k],m[k];j=np.searchsorted(dn,d);b=(m-570)//5+1
    for n,x in dict(cp=f.call_ask_premium-f.call_bid_premium,pp=f.put_ask_premium-f.put_bid_premium,tp=f.call_premium+f.put_premium,cv=f.call_ask_volume-f.call_bid_volume,pv=f.put_ask_volume-f.put_bid_volume,tv=f.call_volume+f.put_volume).items(): np.add.at(FL[n][i],(j,b),x.to_numpy(np.float32))
FL={n:np.cumsum(x,2,dtype=np.float64) for n,x in FL.items()} # FL[..,b] = som van de eerste b balken van 5 minuten
sl=C[:,:,389];op=np.where(np.isfinite(O[:,:,0]),O[:,:,0],O[:,:,5]);pc=np.full_like(sl,np.nan);pc[:,1:]=sl[:,:-1];r=np.log(sl/pc);r[np.abs(r)>.5]=np.nan;vol=pd.DataFrame(r.T).rolling(20,min_periods=10).std().shift(1).to_numpy().T
def z60(x): f=pd.DataFrame(x.T);q=f.rolling(60,min_periods=20);return ((f-q.mean().shift(1))/q.std().shift(1)).to_numpy().T
def som(n,a,b): return FL[n][:,:,b]-FL[n][:,:,a]
def dagen(x,n): return pd.DataFrame(x.T).rolling(n,min_periods=n).sum().shift(1).to_numpy().T
uit=[]
for m0 in (30,90,150,210,270,330,385):
    b=m0//5;S={}
    for w,a in (('30m',max(b-6,0)),('dag',0)):
        t=np.maximum(som('tp',a,b),1);v=np.maximum(som('tv',a,b),1);S['premie calls-puts '+w]=(som('cp',a,b)-som('pp',a,b))/t;S['volume calls-puts '+w]=(som('cv',a,b)-som('pv',a,b))/v;S['alleen calls '+w]=som('cp',a,b)/t;S['drukte '+w]=np.log(t)
    if m0==30:
        for n in (1,5): t=np.maximum(dagen(FL['tp'][:,:,78],n),1);S[f'premie calls-puts {n} dagen terug']=dagen(FL['cp'][:,:,78]-FL['pp'][:,:,78],n)/t;S[f'volume calls-puts {n} dagen terug']=dagen(FL['cv'][:,:,78]-FL['pv'][:,:,78],n)/np.maximum(dagen(FL['tv'][:,:,78],n),1);S[f'alleen puts {n} dagen terug']=-dagen(FL['pp'][:,:,78],n)/t
    e=O[:,:,m0] if m0<390 else sl;no=np.full_like(sl,np.nan);no[:,:-1]=O[:,1:,5];n1=np.full_like(sl,np.nan);n1[:,:-1]=sl[:,1:];n5=np.full_like(sl,np.nan);n5[:,:-5]=sl[:,5:];X={'60 min':C[:,:,min(389,m0+59)],'slot':sl,'morgen 09:35':no,'morgen slot':n1,'5 dagen':n5}
    if m0>330: X.pop('60 min')
    if m0==385: X.pop('slot')
    rk=(np.log(e/op)/vol)
    for sn,s in S.items():
        zs=np.clip(z60(s),-4,4)
        for var,zz in (('',zs),(' los van koers',None)):
            if zz is None:
                if 'drukte' in sn or 'terug' in sn: continue
                a=zs-np.nanmean(zs,0);q=np.nan_to_num(rk-np.nanmean(rk,0));bt=np.nansum(np.nan_to_num(a)*q,0)/np.maximum((q*q).sum(0),1e-9);zz=a-bt*q
            for xn,x in X.items():
                y=np.log(x/e)*1e4;y=np.where(np.abs(y)>4000,np.nan,y);g=np.isfinite(zz)&np.isfinite(y);n=g.sum(0);dd=n>=15;o=np.argsort(np.where(g,zz,np.inf),0)[:,dd];yy=y[:,dd];lo=np.take_along_axis(yy,o[:5],0).mean(0);nn=n[dd];hi=np.array([yy[o[nn[i]-5:nn[i],i],i].mean() for i in range(len(nn))]);p=(hi-lo)/2
                if len(p)<60: continue
                q=np.add.reduceat(p,np.arange(0,len(p),5))/5 if xn=='5 dagen' else p;uit.append((tw(q),p.mean(),m0,sn+var,xn,len(p),p[:len(p)//2].mean(),p[len(p)//2:].mean()))
uit=[u for u in uit if np.isfinite(u[0])];uit.sort(key=lambda u:-abs(u[0]));print(nS,'aandelen',nD,'dagen',len(uit),'metingen. + = mee met de optiekopers. Kosten per been: echt 3.8, hoog 7.6 bp (vijf dagen: plus rente)')
for u in uit[:16]: print('t %+5.1f %+6.1f bp  %02d:%02d %-38s tot %-13s n %d helften %+.1f/%+.1f'%(u[0],u[1],(570+u[2])//60,(570+u[2])%60,u[3],u[4],u[5],u[6],u[7]))
a=np.array([u[0] for u in uit]);print('t boven 3:',int((np.abs(a)>3).sum()),'| verwacht bij puur toeval ongeveer',round(len(uit)*.0027,1),'| meeste winst na hoge kosten met t>=3:',max([abs(u[1])-7.6 for u in uit if abs(u[0])>=3] or [float('nan')]))
