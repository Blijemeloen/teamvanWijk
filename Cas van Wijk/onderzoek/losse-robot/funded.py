# Ronde 135 C: 1.3 Plus nagespeeld op een funded rekening (alleen onderzoek, zit niet in de robot).
# python3 -B losse-robot/funded.py <lege map>  maakt robot.inc en sim.cpp in die map en bouwt <map>/sim. Daarna:
# <map>/sim starten <candlemap> <jaar> filter=<bestand> keus=<bestand> saldo=10000 fijn=1 sluitslip=0.0001 comuit=0.5 omkeer=1 dagen=365 starts=61 elke=2 hefg=50 hefb=3.33 fund=0.48
# fund = keer de grootte van 1.3 Plus, buffer = procent boven de start dat blijft staan bij het uitbetalen (3), wkb=1 = bitcoin ook dicht in het weekend.
# Regel F: jaar;start;kwijt;dagen;uitbetaald in % van de start;stand aan het eind in %.
import os,re,subprocess,sys
W=os.path.abspath(sys.argv[1]);D=os.path.dirname(os.path.abspath(__file__));s=open(D+'/../../kantoor/TVW-Plus.mq5',encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
r('bool Echt(){','double FUND=1;int WKB=0;bool Wkd(const int m,const long nu){const long w=(nu/86400+4)%7,s=nu%86400;return (m==0||WKB>0)&&(w==6||w==0||(w==5&&s>=84600));}\nbool Echt(){')
r('double Doel(){return start*(fase==2?1.05:1.10);}','double Doel(){return start*1000;}')
r('if(soort==DEAL_TYPE_BALANCE&&stadium==LOOPT&&ArraySize(T)>0)start+=geld;','')
r('wens=MathMin(0.9,GEWICHT[deel]*Rem()*filter)/100*saldo;','wens=MathMin(0.9,GEWICHT[deel]*Rem()*filter*FUND)/100*saldo;')
r('if(nu<pauze[m]||fout[deel]>=3||','if(Wkd(m,nu)||nu<pauze[m]||fout[deel]>=3||')
r('Plafond();}Beheer();}','Plafond();}Beheer();for(int i=0;i<ArraySize(T);i++)if(T[i].open&&Wkd(T[i].deel/2,nu))Sluit(i,T[i].deel,"weekend");}')
open(W+'/r.mq5','w',encoding='utf8').write(s)
subprocess.run(['node','-e',r'''const fs=require('fs'),path=require('path'),[D,W]=process.argv.slice(1);const b=fs.readFileSync(D+'/proef.cjs','utf8').replace("path.join(__dirname,'..','..','kantoor','TVW-Plus.mq5')",'MQ5'),i=b.indexOf('function omzetten(){'),j=b.indexOf('\n}\n',i)+2;
fs.writeFileSync(W+'/robot.inc',new Function('fs','path','__dirname','MQ5',b.slice(i,j)+';return omzetten()')(fs,path,D,W+'/r.mq5'));fs.copyFileSync(D+'/mt5.hpp',W+'/mt5.hpp')''',D,W],check=True)
s=open(D+'/sim.cpp',encoding='utf8').read()
r('Uitslag draai(long t0,long eind,int tweede=0){','double fUit=0,fEind=0;long fLaatst=0;\nUitslag draai(long t0,long eind,int tweede=0){fUit=0;fLaatst=t0;')
r('  if(s.t/86400!=dag){',"""  if(s.t/86400!=dag&&(s.t/86400+4)%7==6&&s.t-fLaatst>=14*86400-3600&&R->start>0){const double x=std::min(sim.saldo,sim.saldo+sim.open())-R->start*(1+getal("buffer",3)/100);if(x>=.005*R->start){sim.saldo-=x;nacht-=x;fUit+=x;fLaatst=s.t;sim.D.push_back({0,0,DEAL_ENTRY_IN,DEAL_TYPE_BALANCE,s.t+sim.klok,0,0,0,-x,0,0,0,'x'});}}
  if(s.t/86400!=dag){""")
r('Robot*R=nieuw(),*R2=nullptr;','Robot*R=nieuw(),*R2=nullptr;R->FUND=getal("fund",1);R->WKB=(int)getal("wkb");')
r(' delete R;delete R2;return u;}',' fEind=(sim.saldo+sim.open())/acc*100-100;delete R;delete R2;return u;}')
r('u.gat,u.diep);}\n if(getal("hefg")','u.gat,u.diep);printf("F;%d;%d;%d;%.1f;%.2f;%.2f\\n",jaar,q,u.res==-1,(u.t-d*86400)/86400.,fUit/acc0*100,fEind);}\n if(getal("hefg")')
r('dagnr(2026,12,1)-D)','dagnr(2026,12,1)-(jaar==2026?180:D))');r('challenge(d*86400,(d+D)*86400,regel)','challenge(d*86400,std::min(d+D,dagnr(2026,12,1))*86400,regel)')
r(' for(int q=(int)getal("eerste",0);',' const double acc0=getal("saldo",10000);\n for(int q=(int)getal("eerste",0);')
open(W+'/sim.cpp','w',encoding='utf8').write(s)
subprocess.run(['g++','-O3','-march=native','-std=c++20','-w','-o',W+'/sim',W+'/sim.cpp'],check=True);print('gebouwd')
