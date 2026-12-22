# Ronde 101: telling van fibo.cjs met de vooraf vastgelegde eisen. python3 -I -B niveau/fibo.py <uit> <npz> <onderdeel>
# onderdeel: nul (kunstmatige koersen), kies (90 toetsen op 2005-2022), controle, hoofd (vier hoofdregels per jaar), curve (elke terugloop van 30% tot 90%)
import sys,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'breed'));from markt import FX,SLIP
U,N,WAT=sys.argv[1:4];A='EURUSD USDJPY EURJPY GBPUSD GBPJPY'.split();Z='AUDUSD NZDUSD USDCAD USDCHF EURGBP'.split();NACHT=.00003
KOL='id t jaar kant uit R inzet nachten trend sterk blok week'.split()
def laad(paren,nul=''):
    d=[]
    for i,n in enumerate(paren):
        a=np.fromfile(f'{U}/{n}{nul}.f64','<f8').reshape(-1,len(KOL));kost=FX[n]/float(np.load(f'{N}/D_{n}.npz')['c'][-1])+SLIP
        d.append(np.c_[a,kost*a[:,6],a[:,7]*NACHT*a[:,6],np.full(len(a),i)])
    d=np.concatenate(d);return {k:d[:,i] for i,k in enumerate(KOL+['k','na','paar'])}
def netto(D,m,f):return D['R'][m]-f*D['k'][m]-(f>0)*D['na'][m]
def t(r,w):
    if len(r)<30:return 0.
    s=np.bincount((w-w.min()).astype(int),r);return s.mean()/s.std()*np.sqrt(len(s))
def regels():
    uit=[]
    for z in(.5,1,2):
        for f in(.382,.5,.618,.786):
            for krap in(0,1):
                if krap and f==.786:continue
                for flt in('geen','trend','sterk','blok'):uit.append((f'beweging {z} ATR, {f*100:.1f}%, stop {"krap" if krap else "begin"}, filter {flt}',100000*krap+z*2000+f*1000,flt))
    for q,x in enumerate((.25,.5,1)):
        uit.append((f'zonder Fibonacci: sterk niveau, stop {x} ATR',300000+q,'geen'));uit.append((f'zonder Fibonacci: vers orderblock, stop {x} ATR',300010+q,'geen'))
    return uit
def kies(D,i,flt):
    m=np.abs(D['id']-i)<.01
    return m if flt=='geen' else m&(D[flt]>0) if flt!='geheugen' else m&((D['sterk']>0)|(D['blok']>0))
def rij(D,m):
    n=int(m.sum());r=[netto(D,m,f) for f in(0,1,2,3)];nodig=100*(1+(2*D['k'][m]+D['na'][m]).mean())/4 if n else 0
    return n,100*(D['uit'][m]==1).mean() if n else 0,nodig,r
HOOFD=[('H1 Fibonacci 61,8%',1*2000+618,'geen'),('H2 Fibonacci 61,8% + geheugen',1*2000+618,'geheugen'),('H3 sterk niveau, 1:3',300001,'geen'),('H4 vers orderblock, 1:3',300011,'geen')]
if __name__=='__main__':
    if WAT=='nul':
        for q in('_nul1','_nul2'):
            D=laad(A+Z,q)
            for naam,i,flt in HOOFD+[('gewoon niveau, 1:3 (stop 0,5 ATR)',300021,'geen')]:
                m=kies(D,i,flt);n,w,_,r=rij(D,m);print(f'{q[1:]} {naam:38} n {n:6} doel geraakt {w:4.1f}% | voor kosten {100*r[0].mean():+5.1f}% van de inzet (t {t(r[0],D["week"][m]):+.1f}) | tijd op {100*(D["uit"][m]==2).mean():.1f}%')
    if WAT=='kies':
        D=laad(A);oud=D['jaar']<=2022;goed=0;tel=[]
        for naam,i,flt in regels():
            m=kies(D,i,flt)&oud;n,w,nd,r=rij(D,m);
            if n<30:print(f'{naam:62} n {n}');continue
            h=D['jaar'][m]<=2013;q=[t(x,D['week'][m]) for x in r];ok=q[2]>=3 and r[2][h].mean()>0 and r[2][~h].mean()>0 and r[3].mean()>0;goed+=ok;tel.append(r[2].mean()>0)
            print(f'{naam:62} n {n:6} doel {w:4.1f}% nodig {nd:4.1f}% | voor kosten {100*r[0].mean():+6.1f}% t {q[0]:+4.1f} | echt {100*r[1].mean():+6.1f}% | hoog {100*r[2].mean():+6.1f}% t {q[2]:+5.1f} helften {100*r[2][h].mean():+6.1f}/{100*r[2][~h].mean():+6.1f} | x3 {100*r[3].mean():+6.1f}%{"  KEUZE" if ok else ""}')
        print(f'{len(tel)} toetsen met minstens 30 trades, {sum(tel)} positief bij hoge kosten, {goed} halen de eis')
    if WAT=='controle':
        for kop,P,nw in(('zelfde paren 2023-2026',A,True),('andere paren 2005-2022',Z,False),('andere paren 2023-2026',Z,True)):
            D=laad(P);per=(D['jaar']>2022)==nw;tel=[];print('==',kop)
            for naam,i,flt in regels()+[(h[0],h[1],h[2]) for h in HOOFD]:
                m=kies(D,i,flt)&per;n,w,nd,r=rij(D,m)
                if n<30:continue
                q=t(r[2],D['week'][m]);hoofd=naam[0]=='H' # hoofdregels staan ook in de 90 toetsen: niet dubbel tellen
                if not hoofd:tel.append(r[2].mean()>0)
                if q>=2 or hoofd:print(f'{naam:62} n {n:6} doel {w:4.1f}% nodig {nd:4.1f}% | voor kosten {100*r[0].mean():+6.1f}% t {t(r[0],D["week"][m]):+4.1f} | hoog {100*r[2].mean():+6.1f}% t {q:+4.1f} | x3 {100*r[3].mean():+6.1f}%')
            print(f'   {sum(tel)} van {len(tel)} positief bij hoge kosten')
    if WAT=='hoofd':
        D=laad(A+Z)
        for naam,i,flt in HOOFD:
            print('==',naam)
            for kop,j in[('2005-2013',(2005,2013)),('2014-2022',(2014,2022)),('2005-2022',(2005,2022))]+[(str(y),(y,y)) for y in range(2023,2027)]+[('2023-2026',(2023,2026))]:
                m=kies(D,i,flt)&(D['jaar']>=j[0])&(D['jaar']<=j[1]);n,w,nd,r=rij(D,m)
                if n:print(f'   {kop:10} trades {n:5} | doel geraakt {w:4.1f}% nodig {nd:4.1f}% | per trade: voor kosten {100*r[0].mean():+6.1f}% t {t(r[0],D["week"][m]):+4.1f}, echt {100*r[1].mean():+6.1f}%, hoog {100*r[2].mean():+6.1f}% t {t(r[2],D["week"][m]):+4.1f}, x3 {100*r[3].mean():+6.1f}% | som hoog {r[2].sum():+7.1f}R')
    if WAT=='curve':
        D=laad(A+Z);fs=np.arange(30,91);W=D['week'];w0=int(W.min());nw=int(W.max())-w0+1;M=[]
        for f in fs:
            m=np.abs(D['id']-(200000+f))<.01;r=D['R'][m];wk=(W[m]-w0).astype(int);M.append((m.sum(),100*(D['uit'][m]==1).mean(),100*r.mean(),np.bincount(wk,r,nw),np.bincount(wk,minlength=nw)))
        for f,x in zip(fs,M):print(f'{f}% n {x[0]:6} doel geraakt {x[1]:5.2f}% voor kosten {x[2]:+5.1f}%')
        print('Fibonacci tegenover de buren (3 tot en met 6 punten ernaast), verschil in resultaat voor kosten:')
        for f in(38,50,62,79):
            i=f-30;b=[j for j in range(len(fs)) if 3<=abs(j-i)<=6];e=M[i][3].sum()/M[i][4].sum();bu=sum(M[j][3] for j in b);bn=sum(M[j][4] for j in b);g=bu.sum()/bn.sum()
            d=(M[i][3]-e*M[i][4])/M[i][4].sum()-(bu-g*bn)/bn.sum();print(f'  {f}%: {100*e:+.1f}% tegen {100*g:+.1f}% bij de buren, verschil {100*(e-g):+.1f} (t {(e-g)/np.sqrt((d**2).sum()):+.1f})')
