// Motor voor ronde 114 (goudrobot nagebootst): gebruik motor <werkmap> <taken> <uitvoer>, aangeroepen door toets.py. Leest balk.bin (minuten, midden), tikbestanden en signalen; voert een lijst opdrachten uit.
// Omgeving MARGE = deel van de positie waaronder de broker sluit (standaard 0,5/1000 = hefboom 1:1000 en 50% marge).
// opdracht per regel: naam set stap start terug maxN stop(ATR, 0=geen) tijd(min, 0=geen) hs$ hsbp schaal(0=$, 1=ATR, 2=$ en ook de stop in $) van tot hef(0=geen) comm$
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <cstdlib>
#include <vector>
#include <string>
#include <map>
#include <fstream>
#include <sstream>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
using namespace std;
struct Tk{int64_t t;int32_t b,a;};struct Bk{int64_t t,off;int32_t m,n;double o,h,l,c;};
#pragma pack(push,1)
struct Sg{int64_t i;int32_t r;float a;};
#pragma pack(pop)
struct Uit{int64_t in,uit;double r,n,p0,av,px,pnl,diep,atr,nd,eq;};   // pnl en diep in $ per ounce, opgeteld over de orders (zonder commissie); eq = saldo na afloop bij hef>0
struct Job{string nm,set;double stap,start,terug;int maxN;double stop,tijd,hs,hsbp;int sch;int64_t van,tot;double hef,com;};
template<class T>vector<T> lees(string f){FILE*F=fopen(f.c_str(),"rb");if(!F){fprintf(stderr,"mist %s\n",f.c_str());exit(1);}fseek(F,0,SEEK_END);size_t n=ftell(F)/sizeof(T);rewind(F);vector<T>v(n);if(fread(v.data(),sizeof(T),n,F)!=n)exit(1);fclose(F);return v;}
int main(int c,char**v){const char*e=getenv("MARGE");const double MG=e?atof(e):.5/1000;string S=v[1];auto B=lees<Bk>(S+"/balk.bin");vector<const Tk*>M;{ifstream f(S+"/mnd.txt");string m;while(getline(f,m)){int d=open(m.c_str(),O_RDONLY);struct stat q;fstat(d,&q);M.push_back((const Tk*)mmap(0,q.st_size,PROT_READ,MAP_PRIVATE,d,0));close(d);}}
 map<string,vector<Sg>>G;vector<Job>J;{ifstream f(v[2]);string l;while(getline(f,l)){istringstream s(l);Job j;s>>j.nm>>j.set>>j.stap>>j.start>>j.terug>>j.maxN>>j.stop>>j.tijd>>j.hs>>j.hsbp>>j.sch>>j.van>>j.tot>>j.hef>>j.com;J.push_back(j);if(!G.count(j.set))G[j.set]=lees<Sg>(S+"/sig_"+j.set+".bin");}}
 vector<string>R(J.size());int64_t NB=B.size();
 #pragma omp parallel for schedule(dynamic)
 for(size_t q=0;q<J.size();q++){Job&j=J[q];auto&g=G[j.set];vector<Uit>U;int64_t i=j.van,tot=j.tot>0?min(j.tot,NB):NB;size_t k=0;while(k<g.size()&&g[k].i<i)k++;double saldo=1;bool dood=false;int64_t td=0;double maxdd=0;
  while(!dood){while(k<g.size()&&g[k].i<i)k++;if(k>=g.size()||g[k].i>=tot)break;i=g[k].i;double r=g[k].r,A=g[k].a,sc=j.sch==1?A:1.;double hs=j.hs+j.hsbp*1e-4*B[i].o;
   double px=B[i].o+r*hs,som=px,last=px;int n=1;double pk=-1e9;Uit u{};u.in=B[i].t;u.r=r;u.p0=px;u.atr=A;double unit=j.hef>0?saldo*j.hef/px:0;double stopd=j.stop>0?(j.sch==2?j.stop:j.stop*A):1e18;bool klaar=false;int64_t i0=i;double st=j.start*sc,tr=j.terug*sc,sp=j.stap*sc;
   auto fl=[&](double mid){return r*(n*(mid-r*hs)-som);};    // open resultaat in $ per ounce, alle orders samen
   auto sluit=[&](double mid,int64_t t){u.uit=t;u.px=mid-r*hs;u.pnl=fl(mid);klaar=true;};
   for(;!klaar&&i<tot;i++){auto&b=B[i];if(i>i0){if(j.tijd>0&&b.t-u.in>=j.tijd*60000-1){sluit(b.o,b.t);break;}
      double np=b.o+r*hs;if(n<j.maxN&&r*(last-np)>=sp-1e-9){n++;som+=np;last=np;}}
     double goed=r>0?b.h:b.l,sl=r>0?b.l:b.h;double fb=fl(goed)/n,fs=fl(sl);
     bool kijk=(j.start>0&&(pk>=st||fb>=st))||(fs<=-stopd);double eqs=1e9,mg=0;if(unit>0){mg=unit*n*sl*MG;eqs=saldo+unit*fs;if(eqs<=mg)kijk=true;}
     if(!kijk){if(fs<u.diep){u.diep=fs;u.nd=n;}continue;}
     const Tk*T=M[b.m]+b.off;for(int z=0;z<b.n;z++){double mid=(T[z].b+T[z].a)/2000.;double f=fl(mid);if(f<u.diep){u.diep=f;u.nd=n;}
       if(f<=-stopd){sluit(mid,T[z].t);break;}
       if(unit>0&&saldo+unit*f<=unit*n*mid*MG){sluit(mid,T[z].t);dood=true;td=T[z].t;break;}
       double p=f/n;if(j.start>0){if(p>pk)pk=p;if(pk>=st&&p<=pk-tr){sluit(mid,T[z].t);break;}}}}
   if(!klaar){if(i>=tot){u.uit=B[tot-1].t;u.px=B[tot-1].c-r*hs;u.pnl=fl(B[tot-1].c);u.r=r*2;}}   // r=±2: aan het eind nog open
   u.n=n;u.av=som/n;if(unit>0){maxdd=min(maxdd,unit*u.diep/saldo);saldo+=unit*(u.pnl-j.com*n);u.eq=saldo;}U.push_back(u);if(!klaar)break;if(i<=i0)i=i0+1;}
  char z[400];snprintf(z,400,"%s %s %lld %zu %d %lld %.6g %.4f",j.nm.c_str(),j.set.c_str(),(long long)B[j.van].t,U.size(),(int)dood,(long long)(dood?td:(U.empty()?0:U.back().uit)),saldo,maxdd);R[q]=z;
  if(j.hef==0||c>4){FILE*F=fopen((S+"/uit/"+j.nm+".u").c_str(),"wb");fwrite(U.data(),sizeof(Uit),U.size(),F);fclose(F);}}
 FILE*F=fopen(v[3],"w");for(auto&x:R)fprintf(F,"%s\n",x.c_str());fclose(F);}
