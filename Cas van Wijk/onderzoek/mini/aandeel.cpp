// Ronde 109 F: regels op losse aandelen, per minuut binnen de beursdag (09:30-16:00 New York). g++ -O2 -std=c++17 -o aandeel aandeel.cpp
// aandeel <map> <uit.bin> <regel> <instellingen...> -- <symbool> ...
// orb k stop      : eerste k minuten geven richting (kaars), instap op de rand, stop = stop x ATR14, dicht op het slot
// ruis N m        : ruiszone N dagen, keer m, elk halfuur kijken, uit bij grens of VWAP of slot
// gat g d stop    : opening minstens g ATR van het slot van gisteren; d=1 mee, -1 tegen; instap 09:35, stop x ATR, dicht op het slot
// Record 36 bytes: symbool, dag, richting, minuut in, minuut uit, bruto (deel van de instapkoers), stopafstand (deel), volume t.o.v. 14 dagen, gat in ATR, ATR als deel van de koers
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
using namespace std;const int M=390;
struct R{int32_t s,d;int16_t dir,in,uit,x;float br,st,rv,gat,atr,koers;};
struct Dag{int32_t d,br;const float*o,*h,*l,*c,*v;int n;float op,hi,lo,sl,vo,pc,atr,av;};
vector<vector<float>> opslag;
static vector<Dag> laad(const string&f){FILE*F=fopen(f.c_str(),"rb");if(!F){fprintf(stderr,"mist %s\n",f.c_str());exit(1);}int32_t n;fread(&n,4,1,F);vector<int32_t>D(n),B(n);fread(D.data(),4,n,F);fread(B.data(),4,n,F);opslag.emplace_back((size_t)5*n*M);auto&A=opslag.back();fread(A.data(),4,A.size(),F);fclose(F);
  vector<Dag>V(n);double a=0;int q=0;
  for(int i=0;i<n;i++){Dag&x=V[i];x.d=D[i];x.br=B[i];float*p=A.data();size_t k=(size_t)i*M,T=(size_t)n*M;x.o=p+k;x.h=p+T+k;x.l=p+2*T+k;x.c=p+3*T+k;x.v=p+4*T+k;x.n=0;x.op=0;x.hi=0;x.lo=1e9;x.vo=0;
    for(int j=0;j<M;j++)if(!isnan(x.c[j])){if(!x.op)x.op=x.o[j];x.hi=max(x.hi,x.h[j]);x.lo=min(x.lo,x.l[j]);x.sl=x.c[j];x.vo+=x.v[j];x.n=j+1;}
    x.pc=B[i]||!i?0:V[i-1].sl;x.atr=q>=14?a:0;double tr=x.hi-x.lo;if(x.pc)tr=max(tr,max((double)fabs(x.hi-x.pc),(double)fabs(x.lo-x.pc)));if(q<14)a=(a*q+tr)/(q+1);else a+=(tr-a)/14;q++;
    if(B[i]&&i){q=1;a=x.hi-x.lo;x.atr=0;}
    double s=0;int g=0;for(int j=i-1;j>=0&&g<14;j--,g++)s+=V[j].vo;x.av=g?s/g:0;}
  return V;}
static float som(const Dag&x,int a,int b){float s=0;for(int j=a;j<b;j++)if(!isnan(x.v[j]))s+=x.v[j];return s;}
int main(int c,char**w){string map=w[1],uit=w[2],r=w[3];vector<double>P;int i=4;for(;i<c&&strcmp(w[i],"--");i++)P.push_back(atof(w[i]));i++;bool ruim=getenv("RUIM")!=nullptr;FILE*F=fopen(uit.c_str(),"wb");vector<R>U;
  for(int s=0;i<c;i++,s++){auto V=laad(map+"/"+w[i]+".dag");int n=V.size();
    int k0=r=="orb"?(int)P[0]:5;vector<float>ov(n);for(int d=0;d<n;d++)ov[d]=som(V[d],0,k0);
    vector<vector<float>>mv(M);// ruiszone: |koers/opening-1| per minuut, per dag
    for(int d=0;d<n;d++){Dag&x=V[d];double m14=0;int g=0;for(int j=d-1;j>=0&&g<14;j--,g++)m14+=ov[j];float rv=g==14&&m14>0?ov[d]/(m14/14):0;bool ok=x.atr>0&&x.pc>0&&g==14&&x.n>=200&&x.op>0;
      R b{};b.s=s;b.d=x.d;b.rv=rv;b.gat=ok?(x.op-x.pc)/x.atr:0;b.atr=x.atr/x.op;b.koers=x.op;
      auto loop=[&](int dir,int j0,double e,double sl,int jbegin){// vanaf minuut j0 (al binnen); jbegin = instapminuut
        for(int j=j0;j<x.n;j++){if(isnan(x.c[j]))continue;double z=dir>0?x.l[j]:x.h[j];if(ruim&&j==jbegin)z=x.c[j];if(dir*(z-sl)<=0){double p=j>jbegin&&dir*(x.o[j]-sl)<0?x.o[j]:sl;b.uit=j;b.br=dir*(p/e-1);return;}}b.uit=x.n;b.br=dir*(x.sl/e-1);};
      if(r=="orb"&&ok){int k=P[0];float h=0,l=1e9,o=0,cl=0;for(int j=0;j<k;j++)if(!isnan(x.c[j])){if(!o)o=x.o[j];h=max(h,x.h[j]);l=min(l,x.l[j]);cl=x.c[j];}
        if(o&&cl!=o){int dir=cl>o?1:-1;double lv=dir>0?h:l,sd=P[1]*x.atr;for(int j=k;j<x.n-1;j++){if(isnan(x.c[j]))continue;double z=dir>0?x.h[j]:x.l[j];if(dir*(z-lv)>=0){double e=dir*(x.o[j]-lv)>0?x.o[j]:lv;b.dir=dir;b.in=j;b.st=sd/e;loop(dir,j,e,e-dir*sd,j);U.push_back(b);break;}}}}
      else if(r=="gat"&&ok){double g0=b.gat;if(fabs(g0)>=P[0]&&!isnan(x.c[4])){int dir=(g0>0?1:-1)*(P[1]>0?1:-1);int j=5;while(j<x.n&&isnan(x.o[j]))j++;if(j<x.n-1){double e=x.o[j],sd=P[2]*x.atr;b.dir=dir;b.in=j;b.st=sd/e;loop(dir,j,e,e-dir*sd,j);U.push_back(b);}}}
      else if(r=="ruis"){int N=P[0];double m=P[1];if(ok){double pv=0,vv=0,ub=max(x.op,x.pc),lb=min(x.op,x.pc),e=0;int pos=0;
          for(int j=0;j<x.n;j++){if(isnan(x.c[j]))continue;double tp=(x.h[j]+x.l[j]+x.c[j])/3;pv+=tp*x.v[j];vv+=x.v[j];if((j+1)%30&&j<x.n-1)continue;auto&q=mv[j];if((int)q.size()<N)continue;double sg=0;for(size_t z=q.size()-N;z<q.size();z++)sg+=q[z];sg/=N;double U1=ub*(1+m*sg),L1=lb*(1-m*sg),vw=vv?pv/vv:x.c[j],p=x.c[j];bool eind=j>=x.n-1;
            if(pos&&(eind||(pos>0?p<max(U1,vw):p>min(L1,vw)))){b.dir=pos;b.uit=j+1;b.br=pos*(p/e-1);b.st=.5*x.atr/e;U.push_back(b);pos=0;}
            if(!pos&&!eind&&(p>U1||p<L1)){pos=p>U1?1:-1;e=p;b.in=j+1;}}}
        for(int j=29;j<M;j++)if(!isnan(x.c[j])&&((j+1)%30==0))mv[j].push_back(fabs(x.c[j]/x.op-1));}
    }opslag.pop_back();}
  fwrite(U.data(),sizeof(R),U.size(),F);fclose(F);printf("%s %zu trades\n",uit.c_str(),U.size());}
