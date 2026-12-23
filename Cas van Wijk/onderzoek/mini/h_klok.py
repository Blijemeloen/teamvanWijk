import sys,numpy as np,pandas as pd
# waar valt de dagpauze van goud, als servertijd = UTC+2/+3 (EU-zomertijd)?
for f in sys.argv[1:]:
    a=np.fromfile(f+'.m0').reshape(-1,5);t=pd.to_datetime(a[:,0],unit='ms');u=t.tz_localize('Europe/Athens',ambiguous='NaT',nonexistent='NaT');ny=u.tz_convert('America/New_York');g=np.diff(a[:,0])/6e4;k=np.flatnonzero((g>30)&(g<300));d=pd.DataFrame(dict(m=ny[k].month,uur=ny[k].hour*100+ny[k].minute,dag=ny[k].day));print(f.split('/')[-1],len(a),'laatste balk voor de pauze (NY):',d.uur.value_counts().head(5).to_dict());print('   maart 10-28:',d[(d.m==3)&(d.dag>=13)&(d.dag<=27)].uur.value_counts().head(4).to_dict(),' okt 26-31:',d[(d.m==10)&(d.dag>=26)].uur.value_counts().head(3).to_dict())
