# Ronde 96: voorspelt de stand (hoog/laag tegenover mediaan 60 dagen) het rendement? python3 info/toets.py <dag.csv>
import sys,glob,json,numpy as np,pandas as pd
def h1(p):
    d=pd.read_csv(glob.glob('../marktdata-mt5/'+p)[0],sep='\t');d.index=pd.to_datetime(d['<DATE>']+' '+d['<TIME>'],format='%Y.%m.%d %H:%M:%S');return d['<OPEN>']
O=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True);X=O.drop(columns='paxg')
S=(X>X.rolling(60,min_periods=40).median()).astype(float).where(X.notna())
P={'b':h1('BTCUSD_H1*'),'g':h1('XAUUSD__H1*')};R={}
for k,o in P.items():
    d=o.groupby(o.index.normalize()).first();d=d[d.index.weekday<5] if k=='g' else d
    for n in(1,5):R[k,n]=np.log(d.shift(-n)/d)*1e4
def t(a,s,n):
    h,l=a[s==1],a[s==0];return (h.mean()-l.mean())/np.sqrt(h.var()/len(h)+l.var()/len(l))/np.sqrt(n) if min(len(h),len(l))>20 else 0
rng=np.random.default_rng(96);T=[];Z=np.zeros(2000)
for f in S:
    for n in(1,5):
        r=R[f[0],n].dropna();s=S[f].reindex(r.index);ok=s.notna()&(r.index>='2023-01-01')&(r.index<'2026-12-01');r,s=r[ok],s[ok];y=r.index.year;a,b=r.to_numpy(),s.to_numpy()
        d=lambda m:a[m&(b==1)].mean()-a[m&(b==0)].mean()
        k,c=(y<=2024),(y>=2025);T.append((f,n,round(t(a,b,n),2),round(d(k)),round(d(c)),round(t(a[c],b[c],n),2),*[round(d(y==j)) for j in range(2023,2027)]))
        sh=rng.integers(60,len(a)-60,2000);Z=np.maximum(Z,[abs(t(a,np.roll(b,i),n)) for i in sh])
T=pd.DataFrame(T,columns=['bron','dagen','t','bp23_24','bp25_26','t25_26',2023,2024,2025,2026]);print(T.to_string(index=False))
print('zelfde richting in beide helften:',int((np.sign(T.bp23_24)==np.sign(T.bp25_26)).sum()),'van',len(T),'| sterkste |t|',T.t.abs().max(),'| toeval 50%/95% grens',np.quantile(Z,[.5,.95]).round(2),'| p',round((Z>=T.t.abs().max()).mean(),3))
F={}
for f in S:
    g=np.sign(T[(T.bron==f)&(T.dagen==5)].bp23_24.iloc[0]);F[f]={str(d.date()):int(v==(1 if g>0 else 0)) for d,v in S[f].dropna().items() if d>=pd.Timestamp('2022-12-25')}
json.dump(F,open('data/info/stand.json','w'),separators=(',',':'))
# Weekend: PAXG vrijdag 21:00 UTC -> zondag 21:00 UTC tegen gat en vervolg op maandag
o=P['g'];d=o.groupby(o.index.normalize()).agg(['first']);L=[];c=o.to_numpy();ix=o.index
for q in np.where((ix[1:]-ix[:-1])>pd.Timedelta(hours=40))[0]:
    ma=ix[q+1].normalize();vr,zo=ma-pd.Timedelta(days=3),ma-pd.Timedelta(days=1)
    if ma.weekday()!=0 or q+10>=len(c) or vr not in O.index:continue
    L.append((ma.year,np.log(O.paxg[zo]/O.paxg[vr])*1e4,np.log(c[q+1]/c[q])*1e4,np.log(c[q+10]/c[q+2])*1e4))
W=pd.DataFrame(L,columns=['j','pax','gat','na']).dropna();print('weekenden',len(W),'corr PAXG-gat',W.pax.corr(W.gat).round(2),'| corr PAXG-vervolg',W.pax.corr(W.na).round(2),'| per jaar',W.groupby('j').apply(lambda x:round(x.pax.corr(x.na),2)).to_dict())
