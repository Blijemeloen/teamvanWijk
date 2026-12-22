# Ronde 100: officiele dagkoersen van voor de minuutkoersen. python3 -I -B niveau/oud.py <map fed> <ecb zip> <uit map>
# Fed H.10 (1971-1998, middagkoers New York) en ECB (1999-nu, 14.15 uur). Mark omgerekend naar euro met de vaste koers 1,95583.
import sys,re,io,csv,json,zipfile,datetime as D
F,E,U=sys.argv[1:4];MND={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
def txt(n):
    r={}
    for l in open(f'{F}/{n}',encoding='latin-1'):
        m=re.match(r'\s*(\d+)-([A-Z][a-z]{2})-(\d\d)\s+([\d.]+)\s*$',l)
        if m and float(m[4])>0:j=int(m[3]);r[D.date(1900+j,MND[m[2]],int(m[1]))]=float(m[4])
    return r
ja,uk,ge=({**txt(f'dat89_{k}.txt'),**txt(f'dat96_{k}.txt')} for k in('ja','uk','ge'))
z=zipfile.ZipFile(E);R=list(csv.reader(io.StringIO(z.read('eurofxref-hist.csv').decode())));i=[R[0].index(k) for k in('USD','JPY','GBP')]
ecb={D.date.fromisoformat(r[0]):[float(r[k]) for k in i] for r in R[1:] if r[0]}
G=D.date(1999,1,4);S={'EURUSD':{d:1.95583/v for d,v in ge.items() if d<G},'USDJPY':{d:v for d,v in ja.items() if d<G},'GBPUSD':{d:v for d,v in uk.items() if d<G}}
S['EURJPY']={d:S['EURUSD'][d]*S['USDJPY'][d] for d in S['EURUSD'] if d in S['USDJPY']};S['GBPJPY']={d:S['GBPUSD'][d]*S['USDJPY'][d] for d in S['GBPUSD'] if d in S['USDJPY']};S['EURGBP']={d:S['EURUSD'][d]/S['GBPUSD'][d] for d in S['EURUSD'] if d in S['GBPUSD']}
for d,(u,j,g) in ecb.items():
    for n,v in(('EURUSD',u),('USDJPY',j/u),('GBPUSD',u/g),('EURJPY',j),('GBPJPY',j/g),('EURGBP',g)):S[n][d]=v
uit={}
for n,r in S.items():
    L=sorted(r.items());uit[n]=[[(d-D.date(1970,1,1)).days,round(v,6 if v<20 else 4)] for d,v in L];q=[(abs(L[k][1]/L[k-1][1]-1),str(L[k][0])) for k in range(1,len(L))];gat=max((L[k][0]-L[k-1][0]).days for k in range(1,len(L)))
    lo,hi=min(L,key=lambda a:a[1]),max(L,key=lambda a:a[1]);print(n,len(L),'dagen',L[0][0],'t/m',L[-1][0],'| laagste %.4f %s | hoogste %.4f %s'%(lo[1],lo[0],hi[1],hi[0]),'| grootste dagsprong %.1f%% %s'%(100*max(q)[0],max(q)[1]),'| langste gat',gat,'dagen')
json.dump(uit,open(f'{U}/oud.json','w'),separators=(',',':'))
