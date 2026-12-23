# B: nieuws in de eerste seconden op goudtikken. b1.py <van> <tot>   (kiesjaren 2021-05 t/m 2022-12)
import sys,glob,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hulp import *
van,tot=sys.argv[1:3];dt=np.dtype([('t','<i8'),('b','<i4'),('a','<i4')]);F=[f for f in sorted(glob.glob(B+'r108/k/tb/*.bin')) if van<=os.path.basename(f)[:7]<=tot];rij=[]
for f in F:
    a=np.memmap(f,dt,'r');t=np.asarray(a['t']);p=(a['b'].astype(float)+a['a'])*.0005;m=t//60000
    q=t//900000;_,i=np.unique(q,return_index=True);hi=np.maximum.reduceat(p,i);lo=np.minimum.reduceat(p,i);rg=pd.Series(hi-lo).rolling(96,min_periods=60).mean().to_numpy();qq=q[i]
    dagen=pd.date_range(pd.Timestamp(int(t[0]),unit='ms').normalize(),pd.Timestamp(int(t[-1]),unit='ms').normalize(),freq='B')
    for d in dagen:
        for u in ('08:30','10:00','14:00'):
            T0=pd.Timestamp(f'{d.date()} {u}',tz='America/New_York').value//10**6;k=np.searchsorted(t,T0-200)-1
            if k<1000 or k+50>=len(t) or T0-t[k]>60000: continue
            j=np.searchsorted(qq,T0//900000)-1;A=rg[j]
            if not A>0: continue
            p0=p[k]
            for w in (5,15,60):
                x=np.searchsorted(t,T0+w*1000)-1;g=p[x]-p0;e=np.searchsorted(t,T0+w*1000+250)
                if e>=len(t)-10 or t[e]-T0>w*1000+10000: continue
                r=[d.year,T0//86400000,u,w,g/A,A/p0*1e4]
                for ri in (1,-1):
                    s=np.sign(g)*ri
                    for h in (5,15,60):
                        z=min(np.searchsorted(t,t[e]+h*60000),len(t)-1);st=abs(g) # stop: mee = koers van voor het nieuws, tegen = even ver aan de andere kant
                        v=s*(p[e:z+1]-p[e]);b=np.flatnonzero(v<=-max(st,.1*A));r.append((v[b[0]] if len(b) else v[-1])/p[e]*1e4)
                rij.append(r)
D=pd.DataFrame(rij,columns=['j','dag','uur','w','g','A']+[f'{r}{h}' for r in('mee','tegen') for h in(5,15,60)]);D.to_pickle(U+f'uit/b_{van}_{tot}.pkl');K=KOST['XAU'];n=0;uit=[]
for u in ('alle','08:30','10:00','14:00'):
    for w in (5,15,60):
        for th in (.5,1):
            x=D[(D.w==w)&(D.g.abs()>=th)&((D.uur==u)|(u=='alle'))]
            for c in D.columns[6:]:
                n+=1;v=x[c]
                if len(v)>=25: uit.append((tw(v),u,w,th,c,len(v),v.mean(),v.mean()-K[0]-2,tw(v-K[1]-2),v[x.dag<D.dag.median()].mean(),v[x.dag>=D.dag.median()].mean()))
print(n,'varianten;',len(D)//3,'momenten; kosten hoog 2.5 + 2 extra bij nieuws = 4.5 bp');uit.sort(reverse=True)
for z in uit[:12]: print('t %+.1f  %s NY, reactie %ds > %.1fx, %s min: n %d bruto %+.1f bp, na echte kosten %+.1f, t na hoge kosten %+.1f, helften %+.1f/%+.1f'%z)
