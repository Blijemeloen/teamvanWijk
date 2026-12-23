# E, rest: optiestromen op GLD -> goud. Kiesjaren okt 2021 - 2022. Zelfde maten als SPY/QQQ (e1.py), prijs = goud M5 (bied, begin van de balk).
import os
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import hulp,e1,numpy as np
from hulp import B
class G(hulp.Prijs):
    def __init__(s,n):
        if n!='XAU': return super().__init__(n)
        a=np.fromfile(B+'r108/k/M5.bar',np.float64).reshape(-1,7);s.t=(a[:,0]//1000).astype('int64');s.o=a[:,1];s.c=a[:,4]
e1.Prijs=G
R=e1.doe(('GLD','XAU'));print(len(R),'metingen, GLD okt 2021-2022. Kosten goud echt/hoog/x3 1.5/2.5/4.0 bp')
R.sort(key=lambda r:-abs(r[5] if np.isfinite(r[5]) else 0))
f='%-4s %-4s %-38s %-7s lineair %+6.2f bp (t %+4.1f) | sterk n %5d %+6.1f bp (t %+4.1f) helften %+.1f/%+.1f'
for r in R[:12]: print(f%tuple(r))
print('--- de twee maten die op QQQ het best waren')
for r in R:
    if (r[2],r[3]) in (('calls-puts volume 30m','60m'),('calls-puts volume 30m','slot'),('alleen calls 30m','slot'),('alleen calls 30m','60m')): print(f%tuple(r))
