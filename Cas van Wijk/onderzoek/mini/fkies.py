# F: uitslag per regel op de kiesjaren (t/m 2022). R = winst gedeeld door de stopafstand; t over dagen.
import os
import numpy as np,sys
U=os.environ['WERKMAP'].rstrip('/')+'/'+'r109/uit/F/'
T=np.dtype([('s','<i4'),('d','<i4'),('dir','<i2'),('in','<i2'),('uit','<i2'),('x','<i2'),('br','<f4'),('st','<f4'),('rv','<f4'),('gat','<f4'),('atr','<f4'),('koers','<f4')])
SYM=open(U+'symbolen.txt').read().split();K={'echt':3.8e-4,'hoog':7.6e-4,'x3':11.4e-4}
def tdag(x,d):  # t-waarde met dagen als eenheid (som per dag)
    u,i=np.unique(d,return_inverse=True);s=np.bincount(i,x);return s.mean()/(s.std(ddof=1)/np.sqrt(len(s))) if len(s)>20 else np.nan
def regel(naam,a,extra=''):
    if len(a)<100: print(naam.ljust(26),'te weinig',len(a));return
    R=a['br']/a['st'];h=R-K['hoog']/a['st'];e=R-K['echt']/a['st'];x=R-K['x3']/a['st'];d=a['d'];H=d<20190701;L=a['dir']>0
    print(f"{naam:26s} n {len(a):6d} raak {np.mean(R>0):.0%} bruto {a['br'].mean()*1e4:+6.1f} bp {R.mean():+.3f}R (t {tdag(R,d):+.1f}) | echt {e.mean():+.3f} (t {tdag(e,d):+.1f}) hoog {h.mean():+.3f} (t {tdag(h,d):+.1f}) x3 {x.mean():+.3f} | helften hoog {h[H].mean():+.3f}/{h[~H].mean():+.3f} | bruto koop/verkoop {R[L].mean():+.3f}/{R[~L].mean():+.3f} {extra}")
if __name__=='__main__':
    van,tot=(int(x) for x in (sys.argv[1:3] if len(sys.argv)>2 else (20160101,20221231)))
    for n in 'orb_5_5 orb_5_10 orb_5_10_ruim orb_5_20 orb_5_50 orb_15_10 orb_15_20 orb_30_10 orb_30_20 ruis_14_1 ruis_14_1.5 ruis_90_1 ruis_90_1.5 gat_.25_mee gat_.5_mee gat_1_mee gat_2_mee gat_.25_tegen gat_.5_tegen gat_1_tegen gat_2_tegen'.split():
        a=np.fromfile(U+n+'.bin',T);a=a[(a['d']>=van)&(a['d']<=tot)&(a['atr']>.005)]
        for rv in ((0,1,2,3,5) if 'orb' in n else (0,2)):
            regel(f'{n} vol>={rv}',a[a['rv']>=rv])
        if n in('orb_5_10','orb_5_20'):  # per dag de 3 met het hoogste volume
            o=np.lexsort((-a['rv'],a['d']));b=a[o];_,i=np.unique(b['d'],return_index=True);r=np.arange(len(b))-np.repeat(i,np.diff(np.r_[i,len(b)]));regel(n+' top 3 van de dag',b[(r<3)&(b['rv']>=1)])
