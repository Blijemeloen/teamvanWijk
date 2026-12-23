# C2: uitslag. c2_uit.py <van jaar> <tot jaar> <NQ-bestand> <ES-bestand>
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
a,b=int(sys.argv[1]),int(sys.argv[2]);z=np.load(U+'k/c2.npz');D=z['D'];jr=pd.to_datetime(D*86400,unit='s').year.to_numpy();k=(jr>=a)&(jr<=b);FK={'NQ':(.33,.66,1.),'ES':(.7,1.2,2.)};CK={'NQ':KOST['US100'],'ES':KOST['US500']}
SH=lambda x:x.mean()/x.std()*252**.5;DAG={}
def dagen(p,m,kost): # dagwinst in eigen dagbewegingen
    r=np.nan_to_num(z[m+'_kw']);s=z['s'+m][:,None];p=np.nan_to_num(p)*np.isfinite(z[m+'_kw']);dp=np.abs(np.diff(np.c_[np.zeros(len(p)),p,np.zeros(len(p))],axis=1)).sum(1);return ((p*r/s).sum(1)-dp*kost/2e4/s[:,0]),dp
print('Sharpe per jaar; kosten CFD van FTMO en van futures (micro)')
for m,f in (('NQ',sys.argv[3]),('ES',sys.argv[4])):
    P=np.load(f)
    for n in P.files:
        p=np.clip(20*P[n],-1,1);y=z[m+'_'+n.split('_')[0]];g=k[:,None]&np.isfinite(P[n])&np.isfinite(y);ic=np.corrcoef(P[n][g],np.clip(y[g]/np.repeat(z['s'+m][:,None],25,1)[g],-4,4))[0,1]
        u={q:dagen(p,m,q)[0][k] for q in {0,*FK[m],*CK[m]}};dp=dagen(p,m,0)[1][k];DAG[m,n]=u;j=jr[k];br=u[0]
        print(f"{m} {n:13s} samenhang {ic:+.4f} omzet {dp.mean():.1f}/dag | bruto {SH(u[0]):+.2f} | futures echt {SH(u[FK[m][0]]):+.2f} hoog {SH(u[FK[m][1]]):+.2f} (t {tw(u[FK[m][1]]):+.1f}) x3 {SH(u[FK[m][2]]):+.2f} | CFD echt {SH(u[CK[m][0]]):+.2f} hoog {SH(u[CK[m][1]]):+.2f} | futures hoog per jaar "+' '.join('%d %+.1f'%(q,SH(u[FK[m][1]][j==q])) for q in np.unique(j)))
for lab,sel in (('alle 18 samen',lambda q:True),('NQ alle 9',lambda q:q[0]=='NQ'),('ES alle 9',lambda q:q[0]=='ES')):
    for kn,F in (('futures',FK),('CFD',CK)):
        v=[np.mean([DAG[q][F[q[0]][i]] for q in DAG if sel(q)],0) for i in range(3)];j=jr[k];print(f"{lab} {kn}: echt {SH(v[0]):+.2f} hoog {SH(v[1]):+.2f} (t {tw(v[1]):+.1f}) x3 {SH(v[2]):+.2f} | hoog per jaar "+' '.join('%d %+.1f'%(q,SH(v[1][j==q])) for q in np.unique(j)))
