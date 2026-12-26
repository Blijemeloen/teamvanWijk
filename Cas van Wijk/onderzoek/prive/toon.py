# Ronde 149 B: per bouwsteen de maten over een periode. toon.py <van> <tot> <blokken.npz> [munten.npz]
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from maten import *
van,tot=int(sys.argv[1]),int(sys.argv[2])
b=np.load(sys.argv[3])
for k in b.files:
    if k.endswith('_r'):n=k[:-2];r=b[k];d=int(b[n+'_d0'])+np.arange(len(r));f=.01 if('uur'in n or'sweep'in n)else 1;regel(n,d,r*f,van,tot)
if len(sys.argv)>4:
    m=np.load(sys.argv[4])
    for k in m.files:
        if k!='dag':regel(k,m['dag'],m[k][0],van,tot)
