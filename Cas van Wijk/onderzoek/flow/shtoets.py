# Ronde 105 S: koopdruk en open posities van goudfutures in Shanghai tegenover de wereldgoudkoers erna.
# <venv>/python -I flow/shtoets.py <map met dagbestanden> <XAU_M5.csv servertijd> <van> <tot> [uit.csv]
import sys,glob,os,numpy as np,pandas as pd
sh,px,van,tot=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);KOST=2.3  # bp heen en terug bij hoge kosten (motor: 0,64 spread + 1,2 slip + 0,48 commissie)
R=[]
for f in sorted(glob.glob(sh+'/2*.csv')):
    d=int(os.path.basename(f)[:8]);j=d//10000
    if j<van-1 or j>tot or os.path.getsize(f)<100: continue
    a=pd.read_csv(f,names='t con o h l c v s doi oi qi'.split());a['u']=(a.t//3600000)%24+((a.t//60000)%60)/60
    dag=pd.Timestamp(str(d)).value//10**6;x=a[a.t>=dag]          # dagsessie: vanaf 00:00 UTC van de handelsdag
    e=x[(x.u>=1)&(x.u<2)];n=a[a.t<dag]                             # eerste uur 09:00-09:55 Shanghai; nacht = sessie van de avond ervoor
    hoofd=a.groupby('con').v.sum().idxmax()
    q=lambda y:(y.s.sum(),y.v.sum(),y.doi.sum())
    r=dict(d=d,dag=dag,hoofd=hoofd);r['es'],r['ev'],r['eo']=q(e);r['ns'],r['nv'],r['no']=q(n);r['ds'],r['dv'],r['do']=q(x);r['oi']=a.sort_values('t').groupby('con').oi.last().sum()
    h=e[e.con==hoofd].sort_values('t');r['er']=np.log(h.c.iloc[-1]/h.o.iloc[0]) if len(h)>5 else np.nan;R.append(r)
D=pd.DataFrame(R)
P=pd.read_csv(px,names='t o h l c v'.split(),usecols=['t','o','c']);st=pd.to_datetime(P.t,unit='ms');ny=(st-pd.Timedelta(hours=7)).dt.tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT');P['u']=ny.dt.tz_convert('UTC').dt.tz_localize(None);P=P.dropna(subset=['u']).drop_duplicates('u').set_index('u').sort_index();O=P.o
def prijs(ts,tol=60): # eerste open op of na ts, hoogstens tol minuten later
    i=O.index.searchsorted(ts);ok=i<len(O);w=np.full(len(ts),np.nan);ii=np.where(ok,i,0);dt=(O.index.values[ii]-ts.values)/np.timedelta64(1,'m');w=np.where(ok&(dt<=tol),O.values[ii],np.nan);return w
T=pd.to_datetime(D.dag,unit='ms');p=lambda h,m=0,dd=0:prijs(pd.DatetimeIndex(T+pd.Timedelta(hours=h,minutes=m)+pd.Timedelta(days=dd)))
D['controle']=np.log(p(1,55)/p(1,0));D['r_2_4']=np.log(p(4)/p(2));D['r_2_8']=np.log(p(8)/p(2));D['r_2_17']=np.log(p(17)/p(2));D['r_7_13']=np.log(p(13)/p(7,5));D['r_7_20']=np.log(p(20)/p(7,5))
D['p7']=p(7,5);D['r_dag']=np.log(D.p7.shift(-1)/D.p7);D['r_5d']=np.log(D.p7.shift(-5)/D.p7)
z=lambda x,w=60:((x-x.shift(1).rolling(w,min_periods=30).mean())/x.shift(1).rolling(w,min_periods=30).std())
D['z_eerste']=z(D.es/D.ev.replace(0,np.nan));D['z_eerste_oi']=z(D.eo/D.oi);D['z_nacht']=z(D.ns/D.nv.replace(0,np.nan));D['tot']=(D.es*0+D.ns+D.ds)/(D.nv+D.dv);D['z_dag']=z(D.tot);D['z_dag5']=z(D.tot.rolling(5).mean())
D['doi1']=z(np.log(D.oi/D.oi.shift(1)).clip(-.3,.3));D['doi5']=z(np.log(D.oi/D.oi.shift(5)).clip(-.5,.5));D['j']=D.d//10000;D=D[(D.j>=van)&(D.j<=tot)]
if len(sys.argv)>5: D.to_csv(sys.argv[5],index=False)
print('dagen',len(D),D.d.min(),D.d.max(),'| controle klok: Shanghai eerste uur tegenover wereldgoud corr %.3f'%D.er.corr(D.controle),'| druk met eigen prijsbeweging in dat uur %.2f'%D.z_eerste.corr(D.er))
def toets(s,r):
    x=D[[s,r,'j']].dropna();x=x[np.isfinite(x[s])];y=x[r]*1e4;c=np.corrcoef(x[s],y)[0,1];n=len(x);g=np.sign(x[s])*y;h=x[s].abs()>1;w=lambda q:(q.mean(),q.mean()/(q.std()/np.sqrt(len(q))))
    jr=' '.join(f'{int(k)%100:02d}:{v:+.0f}' for k,v in g.groupby(x.j).mean().items());print(f'  {s:12s}->{r:7s} n {n:4d} corr {c:+.3f} t {c*np.sqrt(n):+.1f} | mee met het teken {w(g)[0]:+.1f} bp t {w(g)[1]:+.1f}, |z|>1 {w(g[h])[0]:+.1f} bp t {w(g[h])[1]:+.1f} (n {h.sum()}) | per jaar {jr}')
for s,rs in (('z_eerste',('r_2_4','r_2_8','r_2_17')),('z_eerste_oi',('r_2_4','r_2_8','r_2_17')),('z_nacht',('r_2_4','r_2_8','r_2_17')),('z_dag',('r_7_13','r_7_20','r_dag','r_5d')),('z_dag5',('r_dag','r_5d')),('doi1',('r_7_13','r_7_20','r_dag','r_5d')),('doi5',('r_dag','r_5d'))):
    for r in rs: toets(s,r)
print('kosten hoog ongeveer %.1f bp per trade'%KOST)
