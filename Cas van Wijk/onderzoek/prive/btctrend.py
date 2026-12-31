# Ronde 160: versies van de bitcointrend. btctrend.py <btctrend-programma> <uren.bin> kies|bevestig [naam ...]   (uren.bin: tijd,open,hoog,laag,slot in servertijd)
import sys,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
PROG,BIN,WAT=sys.argv[1:4]
G={'instap':[(f'N={x}',f'N{x}')for x in(24,48,72,96,144,192,240)],'uitstap':[(f'X={x}',f'X{x}')for x in(12,24,36,48,72,96)],'stop':[(f'K={x}',f'K{x}')for x in(2,3,4,5,6)],
 'eenheden':[(f'E={x}',f'E{x}')for x in(1,2,3,4,6)],'afstand':[(f'stap={x}',f'stap{x}')for x in(.5,1,1.5,2)],'uurbeweging':[(f'A={x}',f'A{x}')for x in(24,48,96,168)],
 'tijd':[(f'tijd={x}',f'tijd{x}')for x in(24,48,72)],'nacht':[('nacht=1','nacht')],'break-even':[(f'be={x}',f'be{x}')for x in(1,2)],'meeschuiven':[(f'tr={x}',f'tr{x}')for x in(3,5,8)],
 'drukte':[('druk=-1','rustig'),('druk=1','druk')],'gemiddelde':[(f'dma={x}',f'dma{x}')for x in(20,50,100)],'omlaag':[('kort=1','kort'),('beide','beide')]}
NU={'N96','X24','K3','E3','stap1','A48'}
j=lambda s:int(np.datetime64(s,'D').astype(int))
RAMEN={'kies':[(j('2013-04-01'),j('2014-11-01')),(j('2014-11-01'),j('2016-06-01')),(j('2016-06-01'),j('2018-01-01'))],'bevestig':[(j('2018-01-01'),j('2021-01-01')),(j('2021-01-01'),j('2023-01-01'))]}[WAT]
BEWEGING=float(open(sys.argv[2]+'.nu').read()) # middelste uurbeweging van 2025 en 2026 als deel van de prijs, zie het log
def draai(opt,groei):
    if'beide'in opt:
        r=[o for o in opt if o!='beide'];a,x,na=draai(r,groei);b,y,nb=draai(r+['kort=1'],groei);return a,x+y,na+nb
    u=subprocess.run([PROG,BIN,*opt,*([f'groei={BEWEGING}']if groei else[])],capture_output=True,text=True,check=True).stdout.strip().split('\n');e=np.array([[float(x)for x in q.split()]for q in u[:-1]]);return e[:,0].astype(int),e[:,1],int(u[-1].split()[1])
def sh(d,r,a,b):x=r[(d>=a)&(d<b)];return x.mean()/x.std()*365**.5
def maat(opt):
    o=[]
    for g in(0,1):d,r,n=draai(opt,g);o.append(([sh(d,r,*w)for w in RAMEN],sh(d,r,RAMEN[0][0],RAMEN[-1][1]),365*r[(d>=RAMEN[0][0])&(d<RAMEN[-1][1])].mean()))
    return o
def toon(naam,m,nu):
    s=[]
    for (b,t,r),(b0,t0,_)in zip(m,nu):s.append(' '.join(f'{x:5.2f}'for x in b)+f' | {t:5.2f} ({t-t0:+.2f}) | {r:6.1f}R')
    print(f'{naam:14}'+'   ||   '.join(s),flush=True)
if __name__=='__main__':
    with TP(4)as pool:
        nu=maat([]);print('Sharpe per blok | samen (verschil met nu) | R per jaar     links kosten van nu, rechts kosten die meegroeien met de beweging');toon('NU',nu,nu)
        if WAT=='bevestig'or len(sys.argv)>4:
            for q in sys.argv[4:]:toon(q,maat(q.split(',')),nu)
        else:
            for g,L in G.items():
                U=list(pool.map(lambda x:nu if x[1]in NU else maat([x[0]]),L))
                for i,(o,naam)in enumerate(L):
                    if naam in NU:continue
                    m=U[i];buur=[U[k]for k in(i-1,i+1)if 0<=k<len(L)and L[k][1]not in NU]if g not in('drukte','omlaag','nacht')else[]
                    ok=all(m[c][1]>=nu[c][1]+.1 and sum(m[c][0][b]>nu[c][0][b]for b in range(3))>=2 and(not buur or np.mean([x[c][1]for x in buur])>nu[c][1])for c in(0,1));toon(naam+(' <<'if ok else''),m,nu)
