# Ronde 100: kans op draaien per kenmerk. python3 -I -B niveau/analyse.py <uit> <npz> nul | kies | controle [paren=a|b]
import sys,os,json,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'breed'));from markt import FX,SLIP
A='EURUSD USDJPY EURJPY GBPUSD GBPJPY'.split();Z='AUDUSD NZDUSD USDCAD USDCHF EURGBP'.split()
def laad(U,N,paren,toev=''):
    K=json.load(open(f'{U}/kolommen.json'));D={}
    for j,n in enumerate(paren):
        a=np.fromfile(f'{U}/{n}{toev}.f64','<f8').reshape(-1,len(K));a=a[a[:,K.index('gat')]<=.05];slot=float(np.load(f'{N}/D_{n}.npz')['c'][-1]);kost=(FX[n]/slot+SLIP)*a[:,K.index('p')]/a[:,K.index('atr')]
        for i,k in enumerate(K):D.setdefault(k,[]).append(a[:,i])
        D.setdefault('paar',[]).append(np.full(len(a),j));D.setdefault('kost',[]).append(kost)
    D={k:np.concatenate(v) for k,v in D.items()};D['week']=((D['dagnr'] if 'dagnr' in D else D['t']//86400)+3)//7;D['jaar']=(D['t'].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970);return D
def kans(y,w,m):
    # kans met standaardfout per week
    y,w=y[m],w[m]
    if len(y)<30:return np.nan,np.nan,len(y)
    p=y.mean();_,i=np.unique(w,return_inverse=True);return p,np.sqrt((np.bincount(i,y-p)**2).sum())/len(y),len(y)
def verschil(y,w,a,b):
    pa,pb=y[a].mean(),y[b].mean();u,i=np.unique(w,return_inverse=True);e=np.bincount(i[a],(y[a]-pa)/a.sum(),len(u))-np.bincount(i[b],(y[b]-pb)/b.sum(),len(u));return pa-pb,(pa-pb)/np.sqrt((e**2).sum())
def tweek(r,w):
    u,i=np.unique(w,return_inverse=True);q=np.bincount(i,r);v=np.arange(u[0],u[-1]+1);s=np.zeros(len(v));s[(u-u[0]).astype(int)]=q;return s.mean()/s.std()*np.sqrt(len(s))
# kenmerk: (naam, functie, grenzen of codes, etiketten); eerste groep is de vergelijking
def groepen(D):
    k=D['kant'];zelf=np.where(k>0,D['n']-D['ntop'],D['ntop']);s=lambda x,g:np.digitize(x,g);r=(D['k20']*k)%20
    G={'draaipunten ooit':(s(D['n'],[1,3,6,10]),['0','1-2','3-5','6-9','10+']),'draaipunten laatste jaar':(s(D['n1j'],[1,2,3,5]),['0','1','2','3-4','5+']),
     'draaipunten t.o.v. omgeving':(s((D['n']-D['omg'])/np.sqrt(np.maximum(D['omg'],.5)),[-.5,.5,1.5,2.5]),['minder','gelijk','meer','veel meer','piek']),'draaipunten zelfde kant':(s(zelf,[1,2,4,7]),['0','1','2-3','4-6','7+']),
     'dagen bezocht':(s(D['dagen'],[1,20,100,300]),['0','1-19','20-99','100-299','300+']),'achter elkaar gehouden':(s(np.where(D['bez']>0,D['houd']+1,0),[1,2,3,4]),['nooit bezocht','laatst gebroken','1x','2x','3x+']),
     'rond getal':(np.select([D['k20']==0,D['k20']==10,D['k20']%2==0],[3,2,1],0),['..5','..0','50','00']),'tijd op prijs 60 dagen':(s(D['tijdr'],[.5,.9,1.1,1.5]),['weinig','minder','gelijk','meer','veel']),
     'laatste draaipunt geleden':(np.select([D['oudz']<0,D['oudz']>250,D['oudz']>60,D['oudz']>20,D['oudz']>5],[0,1,2,3,4],5),['nooit','>250 d','61-250 d','21-60 d','6-20 d','0-5 d'])}
    for a,b in(('vd','vorige dag'),('vw','vorige week'),('vm','vorige maand'),('vj','vorig jaar')):G['top/bodem '+b]=(D[a].astype(int),['geen','zelfde kant','andere kant'])
    for a,b in(('ob1','H1'),('ob4','H4'),('obd','D1')):G['orderblock '+b]=(np.select([D[a]==0,D[a]<0,D[a]<1],[0,1,2],3),['geen','al geraakt','vers','vers+sterk'])
    G['voorbij rond getal (pips)']=(np.where(r>10,20-r,-r).astype(int)//2+5,['-50..-45','-40..','-30..','-20..','-10..-5','0..5','10..','20..','30..','40..'])
    return G
def tabel(D,y='y50',kort=False):
    m0=~np.isnan(D[y]);w=D['week'];b={'y25':.25,'y50':.5,'y100':1}[y];p,se,n=kans(D[y],w,m0);print(f"alles {100*p:.2f}% ±{100*se:.2f} (n {n}, onbeslist {100*(1-m0.mean()):.1f}%) | kosten gemiddeld {np.mean(D['kost'][m0])/b:.3f} van de inzet")
    for g,(c,E) in groepen(D).items():
        r=[]
        for i,e in enumerate(E):
            p,se,n=kans(D[y],w,m0&(c==i));r.append(f'{e} {100*p:.1f}±{100*se:.1f} ({n})')
        q=[(c==i)&m0 for i in range(len(E))];x=''
        if q[0].sum()>30 and q[-1].sum()>30:v,t=verschil(D[y],w,q[-1],q[0]);x=f' || laatste-eerste {100*v:+.1f} t {t:.1f}'
        print(f'  {g:28}',' | '.join(r)+x)
if __name__=='__main__':
    U,N,wat=sys.argv[1:4]
    if wat=='nul':
        for s in sys.argv[4:]:print('kunstmatig',s);tabel(laad(U,N,A+Z,'_nul'+s))
    if wat=='kies':
        D=laad(U,N,A);m=D['jaar']<=2022;D={k:v[m] for k,v in D.items()};print('KEUZE',A,'2005-2022')
        for y in('y50','y25','y100'):print('== barriere',{'y25':'0,25','y50':'0,5','y100':'1'}[y],'ATR');tabel(D,y)
        print('== als trade 1:1 op 0,5 ATR (t per week; winst in % van de inzet)')
        y=D['y50'];g=~np.isnan(y);w=D['week']
        for k,(c,E) in groepen(D).items():
            for i,e in enumerate(E):
                q=g&(c==i)
                if q.sum()<300:continue
                r=[2*y[q]-1-f*D['kost'][q]/.5 for f in(0,1,2,3)];h=D['jaar'][q]<=2013
                print(f"  {k:28} {e:14} n {q.sum():6} | bruto {100*r[0].mean():5.1f} t {tweek(r[0],w[q]):5.1f} | echt {100*r[1].mean():5.1f} t {tweek(r[1],w[q]):5.1f} | hoog {100*r[2].mean():5.1f} t {tweek(r[2],w[q]):5.1f} | helften {100*r[2][h].mean():5.1f}/{100*r[2][~h].mean():5.1f} | x3 {100*r[3].mean():5.1f}")
