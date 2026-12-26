# Hulpje: maten per kalenderjaar van een reeks dagrendementen
import numpy as np
def jaren(dag):return np.array(dag,dtype='datetime64[D]').astype('datetime64[Y]').astype(int)+1970
def sharpe(r):return r.mean()/r.std()*np.sqrt(365)if len(r)>20 and r.std()>0 else 0.
def val(r):e=np.cumprod(1+r);return(e/np.maximum.accumulate(np.r_[1,e])[1:]-1).min()
def regel(naam,dag,r,van=2016,tot=2026):
    j=jaren(dag);m=(j>=van)&(j<=tot);x=r[m];per=' '.join(f'{y%100}:{100*(np.prod(1+r[j==y])-1):+.0f}'for y in range(van,tot+1)if(j==y).any()and np.abs(r[j==y]).sum()>0)
    print(f'{naam:26} Sharpe {sharpe(x):+.2f} per jaar {100*(np.prod(1+x)**(365/max(len(x),1))-1):+.1f}% schommeling {100*x.std()*365**.5:.0f}% val {100*val(x):.0f}% | {per}')
