// Ronde 109 A: mini-scalps. Elke minuut een beslissing op het slot van die minuut, instap 250 ms later op de eerste tik (goud) of op de opening van de volgende minuut (balken).
// mini ticks <map> <van JJJJ-MM> <tot> <uit>   |  mini balken <minuten.bin> <uit>     schrijft <uit>.trades en <uit>.ken (kenmerken per 5 minuten met uitkomsten)
// Koersen zijn het midden; kosten gaan er later als vast bedrag af. Bij twijfel in balken telt de stop eerst.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
#include <dirent.h>
using namespace std;typedef int64_t I;
struct Tk{I t;int32_t b,a;};struct Min{I t;double o,h,l,c,up,dn;size_t k;};
vector<Tk>T;vector<Min>M;bool tik=false;
struct Uit{I ti,tu;double in,br;int reden;};
static inline double mid(const Tk&x){return .0005*(x.b+x.a);}
// uitkomst van een trade na minuut i. tp/sl in prijs, mx minuten. geeft false zonder instap
static bool trade(size_t i,int dir,double tp,double sl,int mx,Uit&u){size_t n=M.size(),j=i+1;if(j>=n||M[j].t-M[i].t>300000)return false;double e;I te;size_t k=0;
  if(tik){I w=M[i].t+60250;while(j<n){size_t z=j+1<n?M[j+1].k:T.size();for(k=M[j].k;k<z&&T[k].t<w;k++);if(k<z)break;j++;}if(j>=n||M[j].t-M[i].t>300000)return false;e=mid(T[k]);te=T[k].t;}else{e=M[j].o;te=M[j].t;}
  double up=dir>0?e+tp:e+sl,lo=dir>0?e-sl:e-tp;I eind=te+mx*60000LL;u.ti=te;u.in=e;
  for(size_t q=j;q<n;q++){const Min&m=M[q];if(q>j&&m.t-M[q-1].t>1800000){u.tu=M[q-1].t+60000;u.br=dir*(M[q-1].c-e);u.reden=3;return true;}
    if(q>j&&m.t>=eind){u.tu=m.t;u.br=dir*(m.o-e);u.reden=2;return true;}
    if(m.h<up&&m.l>lo)continue;
    if(tik){size_t z=q+1<n?M[q+1].k:T.size();for(size_t a=q==j?k:m.k;a<z;a++){double p=mid(T[a]);if(p>=up||p<=lo){bool win=(p>=up)==(dir>0);u.tu=T[a].t;u.br=win?tp:dir*(p-e);u.reden=win?1:0;return true;}}}
    else{double st=dir>0?lo:up;bool S=dir>0?m.l<=lo:m.h>=up,W=dir>0?m.h>=up:m.l<=lo;if(S){double p=q>j&&dir*(m.o-st)<0?m.o:st;u.tu=m.t+60000;u.br=dir*(p-e);u.reden=0;return true;}if(W){u.tu=m.t+60000;u.br=tp;u.reden=1;return true;}}}
  return false;}
#pragma pack(push,1)
struct Rec{uint8_t r,p,d;int8_t dir;uint8_t reden,x[3];I ti,tu;float br,maat,sl;};
#pragma pack(pop)
int main(int c,char**v){string mode=v[1],uit;
  if(mode=="ticks"){tik=true;string d=v[2],a=v[3],z=v[4];uit=v[5];vector<string>f;DIR*q=opendir(d.c_str());while(auto*x=readdir(q)){string s=x->d_name;if(s.size()==11&&s.substr(0,7)>=a&&s.substr(0,7)<=z)f.push_back(d+"/"+s);}closedir(q);sort(f.begin(),f.end());
    size_t tot=0;for(auto&s:f){FILE*F=fopen(s.c_str(),"rb");fseek(F,0,SEEK_END);size_t n=ftell(F)/16;rewind(F);T.resize(tot+n);if(fread(&T[tot],16,n,F)!=n)return 1;tot+=n;fclose(F);}
    double pm=0;for(size_t k=0;k<T.size();k++){double p=mid(T[k]);I m=T[k].t/60000*60000;if(M.empty()||M.back().t!=m)M.push_back({m,p,p,p,p,0,0,k});Min&b=M.back();b.h=max(b.h,p);b.l=min(b.l,p);b.c=p;if(pm){if(p>pm)b.up++;else if(p<pm)b.dn++;}pm=p;}
  }else{FILE*F=fopen(v[2],"rb");uit=v[3];double r[6];double pc=0;while(fread(r,8,6,F)==6){Min b{(I)r[0]*1000,r[1],r[2],r[3],r[4],0,0,0};double g=pc?b.c-pc:0;if(g>0)b.up=r[5];else if(g<0)b.dn=r[5];pc=b.c;M.push_back(b);}fclose(F);}
  size_t n=M.size();fprintf(stderr,"%s: %zu tikken, %zu minuten\n",uit.c_str(),T.size(),n);
  // kenmerken
  vector<float>A(n,0),e60(n),e240(n),e1440(n),vw(n),dop(n),dhi(n),dlo(n),cu(n+1,0),im5(n,0),z5(n,0),act(n,0);vector<double>ct(n+1,0),cd(n+1,0);
  {vector<double>rg;double hh=0,ll=0;I cur=-1;double s=0;double a60=0,a240=0,a1440=0,pv=0,vv=0;I dag=-1;double o=0,h=0,l=0;double s5=0,q5=0;vector<float>iq(n,0);
   for(size_t i=0;i<n;i++){const Min&m=M[i];I k=m.t/900000;if(k!=cur){if(cur>=0){rg.push_back(hh-ll);s+=hh-ll;if(rg.size()>96)s-=rg[rg.size()-97];}cur=k;hh=m.h;ll=m.l;}else{hh=max(hh,m.h);ll=min(ll,m.l);}A[i]=rg.size()>=96?s/96:0;
    if(!i)a60=a240=a1440=m.c;a60+=(m.c-a60)*2/61;a240+=(m.c-a240)*2/241;a1440+=(m.c-a1440)*2/1441;e60[i]=a60;e240[i]=a240;e1440[i]=a1440;
    I d=(m.t-22*3600000LL)/86400000;double w=m.up+m.dn;if(d!=dag||(i&&m.t-M[i-1].t>2700000)){dag=d;pv=vv=0;o=m.o;h=m.h;l=m.l;}pv+=(m.h+m.l+m.c)/3*max(w,1.);vv+=max(w,1.);vw[i]=pv/vv;h=max(h,m.h);l=min(l,m.l);dop[i]=o;dhi[i]=h;dlo[i]=l;
    ct[i+1]=ct[i]+w;cd[i+1]=cd[i]+m.up-m.dn;if(i>=5){double t=ct[i+1]-ct[i-4];im5[i]=t?(cd[i+1]-cd[i-4])/t:0;}iq[i]=im5[i];s5+=im5[i];q5+=im5[i]*im5[i];if(i>=1440){s5-=iq[i-1440];q5-=iq[i-1440]*iq[i-1440];double g=s5/1440,sd=sqrt(max(1e-9,q5/1440-g*g));z5[i]=(im5[i]-g)/sd;double t=ct[i+1]-ct[i-1439];act[i]=t?(ct[i+1]-ct[i-4])/(t/288):0;}}}
  auto ok=[&](size_t i){return i>=1500&&A[i]>0&&M[i].t-M[i-60].t<=75*60000LL;};
  auto hl=[&](size_t a,size_t b,double&h,double&l){h=-1e18;l=1e18;for(size_t q=a;q<b;q++){h=max(h,M[q].h);l=min(l,M[q].l);}};
  auto sig=[&](int r,int p,size_t i)->int{double a=A[i],c=M[i].c;switch(r){
    case 0:case 1:{double g=c-M[i-5].c;if(fabs(g)<(p?1:.5)*a)return 0;int s=g>0?1:-1;return r?-s:s;}
    case 2:{int s=c>e240[i]&&e60[i]>e240[i]?1:c<e240[i]&&e60[i]<e240[i]?-1:0;return s&&s*(M[i-10].c-c)>=(p?.5:.25)*a?s:0;}
    case 3:{int w=p?240:60;double h,l;hl(i-w,i,h,l);return c>h&&M[i-1].c<=h?1:c<l&&M[i-1].c>=l?-1:0;}
    case 4:{int w=p?240:60;double h,l,h5,l5;hl(i-w,i-5,h,l);hl(i-5,i+1,h5,l5);bool u=h5>h&&c<h-.1*a&&M[i-1].c>=h-.1*a,d=l5<l&&c>l+.1*a&&M[i-1].c<=l+.1*a;return u&&!d?-1:d&&!u?1:0;}
    case 5:{double g=c-vw[i];return fabs(g)>(p?4:2)*a?(g>0?-1:1):0;}
    default:{if(fabs(z5[i])<(p?3:2))return 0;int s=z5[i]>0?1:-1;return r==7?-s:s;}}};
  const double TP[6]={.5,.5,.5,1,1,2},SL[6]={.5,1,2,.5,1,1};vector<vector<Rec>>R(4);vector<thread>th;
  for(int w=0;w<4;w++)th.emplace_back([&,w]{for(int r=0;r<8;r++)for(int p=0;p<2;p++){if((r*2+p)%4!=w)continue;vector<int8_t>sg(n,0);for(size_t i=1500;i+1<n;i++)if(ok(i))sg[i]=sig(r,p,i);
     for(int d=0;d<6;d++){I vrij=0;for(size_t i=1500;i+1<n;i++){if(!sg[i]||M[i].t+60000<vrij)continue;Uit u;double a=A[i];if(!trade(i,sg[i],TP[d]*a,SL[d]*a,60,u))continue;vrij=u.tu;R[w].push_back({(uint8_t)r,(uint8_t)p,(uint8_t)d,sg[i],(uint8_t)u.reden,{0,0,0},u.ti,u.tu,(float)(u.br/u.in*1e4),(float)(a/u.in*1e4),(float)(SL[d]*a/u.in*1e4)});}}}});
  for(auto&t:th)t.join();th.clear();FILE*F=fopen((uit+".trades").c_str(),"wb");size_t tot=0;for(auto&q:R){fwrite(q.data(),sizeof(Rec),q.size(),F);tot+=q.size();}fclose(F);
  // kenmerken en uitkomsten elke 5 minuten: t, maat(bp), 27 kenmerken, uitkomst koop/verkoop bij 1/1 en 2/1 (bp), rendement na 5, 15, 60 minuten (bp)
  const int K=2+27+7;vector<vector<float>>Q(4);vector<vector<I>>QT(4);
  for(int w=0;w<4;w++)th.emplace_back([&,w]{size_t a0=1500+(n-1500)*w/4,a1=1500+(n-1500)*(w+1)/4;for(size_t i=a0;i<a1&&i+1<n;i++){if((M[i].t/60000+1)%5||!ok(i))continue;double a=A[i],c=M[i].c,h,l,h2,l2;Uit u[4],r1;bool g=true;
     g&=trade(i,1,a,a,60,u[0]);g&=trade(i,-1,a,a,60,u[1]);g&=trade(i,1,2*a,a,60,u[2]);g&=trade(i,-1,2*a,a,60,u[3]);if(!g)continue;float fr[3];int mm[3]={5,15,60};for(int q=0;q<3;q++){if(!trade(i,1,1e9,1e9,mm[q],r1))g=false;else fr[q]=r1.br/r1.in*1e4;}if(!g)continue;
     auto&z=Q[w];QT[w].push_back(M[i].t+60000);z.push_back(a/c*1e4);const int L[10]={1,2,5,10,15,30,60,120,240,1440};for(int q:L)z.push_back((c-M[i-q].c)/a);z.push_back((c-dop[i])/a);z.push_back((c-e60[i])/a);z.push_back((c-e240[i])/a);z.push_back((c-e1440[i])/a);z.push_back((c-vw[i])/a);
     hl(i-59,i+1,h,l);z.push_back((c-l)/max(h-l,1e-9));z.push_back((h-l)/a);hl(i-239,i+1,h2,l2);z.push_back((c-l2)/max(h2-l2,1e-9));z.push_back((h2-l2)/a);z.push_back((c-dlo[i])/max((double)dhi[i]-dlo[i],1e-9));
     auto im=[&](int q){double t=ct[i+1]-ct[i+1-q];return t?(cd[i+1]-cd[i+1-q])/t:0.;};z.push_back(im(1));z.push_back(z5[i]);z.push_back(im(15));z.push_back(im(60));z.push_back(act[i]);hl(i-14,i+1,h,l);z.push_back((h-l)/a);z.push_back((M[i].t/60000)%1440);
     for(int q=0;q<4;q++)z.push_back(u[q].br/u[q].in*1e4);for(int q=0;q<3;q++)z.push_back(fr[q]);}});
  for(auto&t:th)t.join();F=fopen((uit+".ken").c_str(),"wb");FILE*G=fopen((uit+".tijd").c_str(),"wb");size_t rij=0;for(int w=0;w<4;w++){fwrite(Q[w].data(),4,Q[w].size(),F);fwrite(QT[w].data(),8,QT[w].size(),G);rij+=QT[w].size();}fclose(F);fclose(G);
  printf("%s: %zu trades, %zu rijen kenmerken (%zu kolommen)\n",uit.c_str(),tot,rij,rij?(Q[0].size()+Q[1].size()+Q[2].size()+Q[3].size())/rij:0);}
