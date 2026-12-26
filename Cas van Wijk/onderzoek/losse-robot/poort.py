# Ronde 148: langzame trend als poort voor Eigen account. poort.py <uitmap> <kraken M15-csv> <goud 0H.bin ...>, oudste eerst; bitcoin vanaf 2023 uit <btc 1H.bin>.
# Per serverdag het deel van het risico voor goud en bitcoin, uit slotkoersen tot en met de vorige dag. J = hoger dan n dagen terug, G = boven het gemiddelde van n slotkoersen.
import sys,struct,bisect,os
uit,kraken,btc,*goud=sys.argv[1:];os.makedirs(uit,exist_ok=True)
def uren(p):return[(int(x[0]),x[4])for x in struct.iter_unpack('6d',open(p,'rb').read())]
def dagen(R):
    D={}
    for t,c in R:D[t//86400]=c
    return D
G={}
for p in goud:
    for d,c in dagen(uren(p)).items():G[d]=c
K=[]
for l in open(kraken):
    x=l.split(',');t=int(x[0])//1000
    if t<1672531200:K.append((t+7200,float(x[4]))) # UTC naar servertijd (winter): de laatste koers ligt altijd voor het einde van de serverdag
B=dagen(K);B.update({d:c for d,c in dagen(uren(btc)).items()if d>=19358})
def stand(D,soort,n):
    d=sorted(D);c=[D[x]for x in d];som=[0]
    for x in c:som.append(som[-1]+x)
    def f(dag):
        i=bisect.bisect_left(d,dag)-1 # laatste slot voor deze dag
        if i<0:return None
        if soort=='J':
            j=bisect.bisect_right(d,d[i]-n)-1;return None if j<0 else c[i]>c[j]
        return None if i+1<n else c[i]>(som[i+1]-som[i+1-n])/n
    return f
def maak(naam,poort,n,dicht,ook=True,beide=False):
    P=[stand(D,poort,n)for D in(G,B)];Q=[stand(D,'G',200)for D in(G,B)]if beide else None;tel=[0,0,0]
    with open(f'{uit}/{naam}.txt','w')as f:
        for dag in range(13879,20807):
            w=[]
            for m in(0,1):
                a=P[m](dag)
                if beide:b=Q[m](dag);x=1 if a is None or b is None else(a+b)/2
                else:x=1 if a is None or a else dicht
                w.append(1 if m==1 and not ook else x)
            f.write(f'{dag} {w[0]} {w[1]}\n');tel[0]+=1;tel[1]+=w[0];tel[2]+=w[1]
    print(naam,'gemiddeld open: goud %.2f bitcoin %.2f'%(tel[1]/tel[0],tel[2]/tel[0]))
maak('V1','J',365,0);maak('V2','J',365,.5);maak('V3','G',200,0);maak('V4','G',200,.5);maak('V5','J',365,0,beide=True);maak('V6','J',365,0,ook=False);maak('V7','G',200,0,ook=False)
for n in(270,450):
    maak(f'J{n}','J',n,0);maak(f'Jh{n}','J',n,.5);maak(f'Jg{n}','J',n,0,ook=False)
for n in(150,250):
    maak(f'G{n}','G',n,0);maak(f'Gh{n}','G',n,.5);maak(f'Gg{n}','G',n,0,ook=False)
