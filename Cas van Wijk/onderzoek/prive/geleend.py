# Ronde 159 B: leenrente en posities met geleend geld op Bitfinex als weging van de sweep, zelfde meetlat als weging.py (ronde 151).
# geleend.py kies|controle <map met bfx_long.csv, bfx_short.csv (seconden,stand) en fusd.json>   (TVW_DATA zoals in basis.py)
import sys,json,numpy as np
_a=sys.argv;sys.argv=['x','niets'];import weging as W;sys.argv=_a
M=_a[2].rstrip('/')+'/';from concurrent.futures import ProcessPoolExecutor as PP
def uurreeks(naam):
    a=np.array([[float(x)for x in r.split(',')]for r in open(M+naam)]);t=(a[:,0]//3600).astype(int);v=np.full(int(t[-1])+2,np.nan);v[t]=a[:,1]
    i=np.flatnonzero(~np.isnan(v));j=np.maximum.accumulate(np.where(np.isnan(v),0,np.arange(len(v))));w=v[j];w[np.arange(len(v))-j>48]=np.nan;w[:i[0]]=np.nan;return w # hoogstens twee dagen oud
LO,SH=uurreeks('bfx_long.csv'),uurreeks('bfx_short.csv');n=min(len(LO),len(SH));LO,SH=LO[:n],SH[:n]
F=json.load(open(M+'fusd.json'));RENTE=np.full(max(int(x[0]//86400000)for x in F)+2,np.nan)
for x in F:RENTE[int(x[0]//86400000)]=x[2]
def _gem(v,i,m):
    c=np.r_[0,np.nancumsum(v)];g=np.r_[0,np.cumsum(~np.isnan(v))];j=np.maximum(i-m,0);k=np.clip(i,0,len(v));h=g[k]-g[np.minimum(j,len(v))];return np.where((h>=.8*m)&(i<=len(v)),(c[k]-c[np.minimum(j,len(v))])/np.maximum(h,1),np.nan)
oud=W.label
def label(naam,m,te,ts,kant):
    s,k=naam.split(':')
    if s not in('L1','L2','L3'):return oud(naam,m,te,ts,kant)
    k=int(k)
    if s=='L1': # dagen die helemaal voorbij zijn
        u=(te//86400).astype(int);r=np.zeros(len(te))
        for q,d in enumerate(u):
            if d-k<0 or d>len(RENTE):continue
            a,b=RENTE[d-7:d],RENTE[d-k:d]
            if (~np.isnan(a)).sum()>=5 and (~np.isnan(b)).sum()>=.8*k:r[q]=1 if np.nanmean(a)<np.nanmedian(b)else -1
        return r*kant
    i=(te//3600).astype(int) # het laatste hele uur voor de instap
    v=LO/(LO+SH)if s=='L2'else LO+SH;nu=np.where((i-1>=0)&(i-1<len(v)),v[np.clip(i-1,0,len(v)-1)],np.nan);r=np.nan_to_num(-np.sign(nu-_gem(v,i,24*k)));return r*kant if s=='L2'else r
W.label=label;J=W.J_;R=(J(2017,2018),J(2019,2021))
for s,u in(('L1','leenrente laag = koop'),('L2','weinig kopers = koop'),('L3','weinig schuld')):
    for k in(90,45,180):W.PROEF[f'{s}:{k}']=('sweep',R,f'{u}, {k} dagen')
if __name__=='__main__':
    te=np.concatenate([W.TIJD[m][0]for m in W.TR]);m=(te>=R[0][0]*86400)&(te<(R[1][1]+1)*86400);print('reeksen vanaf',np.datetime64(int(np.flatnonzero(~np.isnan(LO))[0]),'h'),'en',np.datetime64(int(np.flatnonzero(~np.isnan(RENTE))[0]),'D'),'| signaal bekend bij',{s:f"{100*np.mean([x!=0 for q in W.TR for x in label(s+':90',q,*W.TIJD[q])[(W.TIJD[q][0]>=R[0][0]*86400)&(W.TIJD[q][0]<(R[1][1]+1)*86400)]]):.0f}%"for s in('L1','L2','L3')})
    with PP(4)as pool:
        if _a[1]=='kies':
            print('Sharpe van de sweep zonder -> met: helft 1 | helft 2 | samen; beter dan x% van 500 verschoven; rekening per maand bij 30% val')
            for s in _a[3:]or('L1','L2','L3'):
                for k in(90,45,180):
                    n=f'{s}:{k}';h,t,beter,g,_=W.proef(n,pool,R,500 if k==90 else 100);ok=k==90 and h[0][1]>h[0][0]and h[1][1]>h[1][0]and beter>=95 and g[1]>g[0]
                    print(f'{"PLAN "if k==90 else"  buur "}{n:7}{W.PROEF[n][2]:36} {h[0][0]:.2f}->{h[0][1]:.2f} | {h[1][0]:.2f}->{h[1][1]:.2f} | {t[0]:.2f}->{t[1]:.2f}; {beter:.0f}%; {g[0]:.1f}->{g[1]:.1f}',' GESLAAGD'if ok else'',flush=True)
        else:
            for n in _a[3:]:
                lo=R[1][1]+1;h,t,beter,g,r=W.proef(n,pool,((lo,W.EIND),));print(f'CONTROLE {n} {W.PROEF[n][2]} vanaf 2022: Sharpe {t[0]:.2f}->{t[1]:.2f}, beter dan {beter:.0f}%, rekening {g[0]:.1f}->{g[1]:.1f}% per maand')
