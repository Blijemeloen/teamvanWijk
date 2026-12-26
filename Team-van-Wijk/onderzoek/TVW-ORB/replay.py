"""Translate existing MT5 source with the project's shim and replay real ticks."""
from pathlib import Path
import subprocess as sp,sys,numpy as np,tempfile,shutil
src=Path('../../../Cas van Wijk/onderzoek/orb/ea')
ticks=Path(sys.argv[2])
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp)
    for p in ['mt5.hpp','sim.cpp']:shutil.copy(src/p,w)
    sp.run([sys.executable,src/'naar_cpp.py',Path(sys.argv[1])/'TVW-ORB.mq5',w/'ea.inc'],check=True)
    sp.run(['g++','-O2','-std=c++20','-o',w/'sim',w/'sim.cpp'],check=True)
    for mon in ['2020-02','2020-03']:
        t,b,a=np.memmap(ticks/(mon+'.ticks'),dtype='<f8',mode='r').reshape(-1,3).T
        v=np.empty(len(t),dtype=[('t','<i8'),('b','<i4'),('a','<i4')])
        if mon=='2020-02':fee=b[0]*100*.00003
        v['t']=t;v['b']=np.rint(b*1000);v['a']=np.rint(a*1000);v.tofile(w/(mon+'.bin'))
    (w/'history').touch()
    for mode,args in dict(observe=[],missing=['AlleenMeekijken=0','CommissiePerLot=-1'],demo=['AlleenMeekijken=0'],real=['AlleenMeekijken=0','modus=2'],limit=['AlleenMeekijken=0','RisicoPct=1'],news=['AlleenMeekijken=0','nieuws=1']).items():
        (w/mode/'TvW/orb').mkdir(parents=True)
        p=sp.run([w/'sim',w/'history',w,w/mode,'2020-02','2020-03','digits=3','DemoRekening=5001','CommissiePerLot='+str(fee),'slip=0.00006',*args],check=True,capture_output=True,text=True)
        n=sum(x[0].isdigit() for x in p.stdout.splitlines() if x)
        print(mode,n,'init refused' if 'OnInit geweigerd' in p.stdout else 'init ok')
        assert (n>0)==(mode=='demo')
