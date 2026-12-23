# F4: marktneutraal tussen de FTMO-aandelen, tegen of mee met de sterkste/zwakste. Kiesjaren 2016-2022. Winst per been in bp.
import numpy as np,glob,os
M=os.environ['WERKMAP'].rstrip('/')+'/'+'r109/k/dag/';SY=sorted(os.path.basename(f)[:-4] for f in glob.glob(M+'*.dag'))
def lees(s):
    a=np.fromfile(M+s+'.dag',np.int32,1)[0];b=np.fromfile(M+s+'.dag',np.int32);D=b[1:1+a].copy();B=b[1+a:1+2*a].copy();A=np.fromfile(M+s+'.dag',np.float32,offset=4+8*a).reshape(5,a,390);return D,B,A
D=np.unique(np.concatenate([lees(s)[0] for s in SY]));D=D[(D>=20160104)&(D<=20230131)];nD=len(D);nS=len(SY)
O=np.full((nS,nD,390),np.nan,np.float32);C=O.copy()
for i,s in enumerate(SY):
    d,B,A=lees(s);k=np.isin(d,D);j=np.searchsorted(D,d[k]);o=A[0][k];c=A[3][k]
    f=np.where(np.isfinite(c),np.arange(390),-1);np.maximum.accumulate(f,1,out=f);cf=np.take_along_axis(c,np.maximum(f,0),1);cf[f<0]=np.nan
    O[i,j]=np.where(np.isfinite(o),o,cf);C[i,j]=cf
sl=C[:,:,389];op=np.where(np.isfinite(O[:,:,0]),O[:,:,0],O[:,:,1:6].max(2));pc=np.full_like(sl,np.nan);pc[:,1:]=sl[:,:-1]
r=np.log(sl/pc);bad=np.abs(r)>.5;r[bad]=np.nan
vol=np.full_like(r,np.nan)
for d in range(21,nD): vol[:,d]=np.nanstd(r[:,d-20:d],1)
H=np.stack([np.log(C[:,:,29+30*h]/(O[:,:,30*h] if h else op)) for h in range(13)],2) # halfuurrendementen
def gem(x,n):  # gemiddelde van de vorige n dagen
    y=np.full_like(x,np.nan);c=np.cumsum(np.nan_to_num(x),1);y[:,n:]=(c[:,n-1:-1]-np.concatenate([np.zeros_like(c[:,:1]),c[:,:-n-1]],1))/n if n<x.shape[1] else np.nan;return y
uit=[];k=(D<=20221231);k[:30]=False
for m0 in (30,60,90,120,180,240,300,330,360):
    p=C[:,:,m0-1];h=m0//30
    S={'sinds opening':np.log(p/op),'sinds slot gisteren':np.log(p/pc),'laatste 30 min':np.log(p/C[:,:,m0-31]) if m0>30 else None,'laatste 60 min':np.log(p/C[:,:,m0-61]) if m0>60 else None,'gisteren hele dag':np.concatenate([np.full((nS,1),np.nan),r[:,:-1]],1),
       'zelfde halfuur gisteren':gem(H[:,:,h],1),'zelfde halfuur 5 dagen':gem(H[:,:,h],5),'zelfde halfuur 20 dagen':gem(H[:,:,h],20)}
    e=O[:,:,m0];X={'30 min':C[:,:,min(389,m0+29)],'60 min':C[:,:,min(389,m0+59)],'slot':sl}
    no=np.full_like(sl,np.nan);no[:,:-1]=O[:,1:,5];ns=np.full_like(sl,np.nan);ns[:,:-1]=sl[:,1:];X['morgen 09:35']=no;X['morgen slot']=ns
    for sn,s in S.items():
        if s is None: continue
        z=s/vol;z[~np.isfinite(z)]=np.nan
        for xn,x in X.items():
            if m0>=360 and xn=='60 min': continue
            y=np.log(x/e)*1e4;y=np.where(np.abs(y)>4000,np.nan,y);g=np.isfinite(z)&np.isfinite(y);q=np.where(g,z,np.nan);n=g.sum(0);dd=k&(n>=20)
            o=np.argsort(np.where(g,z,np.inf),0)[:,dd];yy=y[:,dd];lo=np.take_along_axis(yy,o[:5],0).mean(0);nn=n[dd];hi=np.array([yy[o[nn[i]-5:nn[i],i],i].mean() for i in range(len(nn))])
            b=(lo-hi)/2;uit.append((b.mean(),b.mean()/(b.std(ddof=1)/np.sqrt(len(b))),m0,sn,xn,len(b),b[:len(b)//2].mean(),b[len(b)//2:].mean()))
print(len(uit),'combinaties; positief = tegen de beweging in; winst per been in bp, kosten echt 3.8 en hoog 7.6');uit.sort()
for u in uit[:8]+uit[-14:]: print('%+6.1f bp t %+5.1f  %02d:%02d %-24s tot %-13s n %d helften %+.1f/%+.1f'%(u[0],u[1],(570+u[2])//60,(570+u[2])%60,u[3],u[4],u[5],u[6],u[7]))
a=np.array([u[0] for u in uit]);print('boven de hoge kosten van 7.6 bp:',int((np.abs(a)>7.6).sum()),' boven 3.8 bp:',int((np.abs(a)>3.8).sum()))
