// Ronde 160: de bitcointrend van de robot met één instelling anders. Zelfde regels en volgorde als uurtrend() in blokken.py.
// btctrend <uren.bin: tijd,open,hoog,laag,slot als float64> naam=waarde ...   Uit: per dag "dagnummer R", laatste regel "# instappen, nachten"
// N instap, X uitstap, K stop, E eenheden, stap, A uren van de uurbeweging, tijd (uur), nacht=1, be (keer de inzet), tr (keer de uurbeweging), druk=-1 rustig of 1 druk, dma (dagen), kort=1, groei=beweging van nu (kosten groeien mee)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <string>
#include <map>
#include <vector>
#include <algorithm>
using namespace std;struct Uur{double t,o,h,l,c;};struct Pos{double in,q,st,vorig,t,r0;bool be;};
int main(int n,char**v){map<string,double>a={{"N",96},{"X",24},{"K",3},{"E",3},{"stap",1},{"A",48},{"tijd",0},{"nacht",0},{"be",0},{"tr",0},{"druk",0},{"dma",0},{"kort",0},{"groei",0},{"plaf",2/.9},{"kant",4.1e-4},{"rente",8.3e-4},{"spread",.5e-4}};
 for(int i=2;i<n;i++){string s=v[i];auto p=s.find('=');if(p==string::npos||!a.count(s.substr(0,p))){fprintf(stderr,"onbekend: %s\n",v[i]);return 1;}a[s.substr(0,p)]=atof(s.c_str()+p+1);}
 vector<Uur>B;FILE*f=fopen(v[1],"rb");if(!f)return 1;Uur u;while(fread(&u,sizeof u,1,f)==1)B.push_back(u);fclose(f);if(a["kort"]>0)for(auto&b:B)b={b.t,-b.o,-b.l,-b.h,-b.c};
 const int m=B.size(),N=a["N"],X=a["X"],A=a["A"],E=a["E"],G=(int)a["dma"]*24;vector<double>som(m+1,0),slot(m+1,0);
 for(int i=0;i<m;i++){const double w=i?B[i-1].c:B[i].o;som[i+1]=som[i]+max(B[i].h,w)-min(B[i].l,w);slot[i+1]=slot[i]+B[i].c;}
 auto atr=[&](int i,int k){return(som[i]-som[i-k])/k;};auto dag=[&](int i){return(long)floor(B[i].t/86400);};
 const long d0=dag(0);vector<double>R(dag(m-1)-d0+1,0);vector<Pos>P;double top=0,piek=0,vast=0;int tel=0,dicht=-1;long T=0,nachten=0;const double K=a["K"];
 for(int i=480;i<m;i++){const long x=dag(i)-d0;const double at=atr(i,A),fk=a["groei"]>0?max(.2,atr(i,48)/fabs(B[i-1].c)/a["groei"]):1,kk=a["kant"]*fk;double hoog=-1e18,laag=1e18;
  for(int j=i-N;j<i;j++)hoog=max(hoog,B[j].h);for(int j=i-X;j<i;j++)laag=min(laag,B[j].l);
  auto weg=[&](Pos&p,double prijs,long wanneer){const double k=fabs(prijs)*kk;R[wanneer]+=p.q*(prijs-p.vorig-k);vast+=p.q*(prijs-p.in-k);};
  if(!P.empty()&&dag(i)!=dag(i-1)){const double e=dag(i)-dag(i-1);vector<Pos>b;for(auto&p:P){if(a["nacht"]>0&&B[i-1].c<=p.in){weg(p,B[i-1].c,dag(i-1)-d0);continue;}const double k=p.q*fabs(B[i-1].c)*a["rente"]*fk*e;R[x]-=k;vast-=k;nachten+=e;b.push_back(p);}P=b;}
  if(a["tijd"]>0){vector<Pos>b;for(auto&p:P){const double oud=(B[i].t-p.t)/3600;if(oud>=a["tijd"]&&oud<a["tijd"]+1&&B[i-1].c<=p.in){weg(p,B[i].o,x);continue;}b.push_back(p);}P=b;}
  if(P.empty()){tel=0;vast=0;}
  {vector<Pos>b;for(auto&p:P){double st=max(p.st,laag);if(p.be&&a["be"]>0)st=max(st,p.in);if(a["tr"]>0)st=max(st,piek-a["tr"]*at);p.st=st;if(B[i].l<=st){weg(p,min(B[i].o,st),x);dicht=i;}else b.push_back(p);}P=b;}
  if(P.empty()&&dicht==i){tel=0;vast=0;}
  const double niv=P.empty()?hoog:top+a["stap"]*at;bool mag=true;
  if(P.empty()){if(a["druk"]!=0)mag=(atr(i,48)-atr(i,480))*a["druk"]>0;if(G>0){const int g=min(G,i);mag=mag&&B[i-1].c>(slot[i]-slot[i-g])/g;}}
  if(mag&&tel<E&&dicht!=i&&B[i].h>=niv&&(!P.empty()||tel==0)){const double p=max(B[i].o,niv),st=niv-K*at;double ruim=a["plaf"]+vast;for(auto&q:P)ruim+=q.q*(max(q.st,laag)-q.in);const double r=min(1.,ruim);
   if(r>=.25&&a["spread"]*fk*fabs(p)<=.15*K*at){const double q=r/(K*at),k=fabs(p)*kk;R[x]-=q*k;vast-=q*k;tel++;top=p;T++;if(P.empty())piek=p;const double s=max(st,laag);if(B[i].l<=s){R[x]+=q*(s-p-k);vast+=q*(s-p-k);dicht=i;}else P.push_back({p,q,st,p,B[i].t,K*at,false});if(P.empty()){tel=0;vast=0;}}}
  piek=max(piek,B[i].h);for(auto&p:P){R[x]+=p.q*(B[i].c-p.vorig);p.vorig=B[i].c;if(a["be"]>0&&B[i].h>=p.in+a["be"]*p.r0)p.be=true;}
  if(P.empty()){tel=0;vast=0;}}
 for(size_t i=0;i<R.size();i++)printf("%ld %.5f\n",d0+(long)i,R[i]);printf("# %ld %ld\n",T,nachten);}
