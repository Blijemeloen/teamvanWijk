// H: 1.3 op FTMO Futures. fut <bin> <kosten 0/1/2> <startjaar> <eindjaar> <einddag jjjjmmdd> [vol]. Drukt per instelling de geslaagde starts per jaar af.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>
#include <cstring>
#include <ctime>
using namespace std;
struct Seg{int s,m,k0,k1;double p0,p1,u,w;int st,id;double dist;int dr;};
struct Rek{const char*n;double cap,doel,dd,dl,best;int mc;};
static Rek RK[]={{"Pro50",50000,3000,3000,1000,.5,5},{"Pro100",100000,6000,4500,1500,.5,10},{"Pro150",150000,9000,6000,2000,.5,15},{"Growth50",50000,3000,2000,1e9,.4,5},{"Growth100",100000,6000,3000,1e9,.4,10},{"Growth150",150000,9000,4500,1e9,.4,15}};
static double KG[3]={1.1e-4,2.2e-4,3.3e-4},KB[3]={8e-4,12e-4,20e-4};
int ns,D0;vector<double> O;vector<vector<Seg>> SE;inline double px(int m,int s,int k,int q){return O[((size_t)(m*ns+s)*88+k)*4+q];}
struct Uit{int res;int dag;int n;double cap;};
// een rekening vanaf sessie s: 1 geslaagd, -1 kwijt, 0 tijd op. dag = sessie van het einde.
Uit reken(const Rek&R,int s,int se,double k,double eg,int ck,bool heel,int*mx){
 double bal=R.cap,top=R.cap,best=0;const double SZ[2]={10,.1};struct P{int m,dr,id,k1;double n,e,p1,ru;};vector<P> pos;
 for(;s<se;s++){auto&L=SE[s];if(L.empty())continue;double b0=bal;double vl=min(R.cap,top-R.dd),dv=b0-R.dl,grens=max(vl,dv),dagdoel=R.best*R.doel;bool stop=false;pos.clear();size_t i=0;
  for(int q=0;q<88&&!stop;q++){
   for(;i<L.size()&&L[i].k0==q;i++){auto&g=L[i];double f=k*(g.st?1:eg);if(g.w*f>.9)f=.9/g.w;double ru=g.u*f*b0/100/SZ[g.m]; // contracten
     double n;if(!heel)n=ru;else{double al=0,te=ru;for(auto&p:pos)if(p.m==g.m&&p.dr==g.dr){al+=p.n;te+=p.ru;}n=max(0.,floor(te+.5)-al);double mxr=floor(.009*bal/(SZ[g.m]*g.dist)+1e-9);n=min(n,mxr);double minis=0;for(auto&p:pos)minis+=p.m?p.n:p.n/10;double vrij=R.mc-minis;n=min(n,floor((g.m?vrij:vrij*10)+1e-9));if(n<1)n=0;}
     if(n<=0&&!heel)continue;double c=(g.m?KB:KG)[ck]/2*g.p0*SZ[g.m]*n;bal-=c;pos.push_back({g.m,g.dr,g.id,g.k1,n,g.p0,g.p1,ru});}
   double laag=bal,nu=bal;for(auto&p:pos){double c=(p.m?KB:KG)[ck]/2*p.e*SZ[p.m]*p.n;bool uit=p.k1==q;double lo=p.dr>0?px(p.m,s,q,2):px(p.m,s,q,1),cl=uit?p.p1:px(p.m,s,q,3);if(isnan(lo)||isnan(cl)){lo=cl=p.e;}double a=uit?(p.dr>0?max(lo,min(p.p1,lo>p.p1?lo:p.p1)):min(lo,max(p.p1,lo<p.p1?lo:p.p1))):lo;if(uit)a=p.p1;laag+=p.n*SZ[p.m]*(a-p.e)*p.dr-c;nu+=p.n*SZ[p.m]*(cl-p.e)*p.dr-c;}
   if(laag<=grens)return {-1,s,0,0};
   for(size_t j=0;j<pos.size();){auto&p=pos[j];if(p.k1==q){double c=(p.m?KB:KG)[ck]/2*p.p1*SZ[p.m]*p.n;bal+=p.n*SZ[p.m]*(p.p1-p.e)*p.dr-c;pos.erase(pos.begin()+j);}else j++;}
   double winst=nu-R.cap,dag=nu-b0;double b2=max(best,dag);if((winst>=R.doel&&b2<=R.best*winst)||dag>=dagdoel){for(auto&p:pos){double cl=px(p.m,s,q,3);if(isnan(cl))cl=p.e;double c=(p.m?KB:KG)[ck]/2*cl*SZ[p.m]*p.n;bal+=p.n*SZ[p.m]*(cl-p.e)*p.dr-c;}pos.clear();stop=true;}
  }
  best=max(best,bal-b0);top=max(top,bal);if(bal<=min(R.cap,top-R.dd)&&bal<R.cap)return {-1,s,0,0};if(bal-R.cap>=R.doel&&best<=R.best*(bal-R.cap)+1e-9)return {1,s,0,0};
 }return {0,s,0,0};}
static int dagnr(int y,int m,int d){struct tm t{};t.tm_year=y-1900;t.tm_mon=m-1;t.tm_mday=d;return (int)(timegm(&t)/86400);}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");double h[3];if(fread(h,8,3,f)!=3)return 1;ns=(int)h[0];D0=(int)h[1];int ng=(int)h[2];O.resize((size_t)2*ns*88*4);if(fread(O.data(),8,O.size(),f)!=O.size())return 1;vector<double> G(ng*12);if(fread(G.data(),8,G.size(),f)!=G.size())return 1;fclose(f);SE.resize(ns);
 for(int i=0;i<ng;i++){double*g=&G[i*12];SE[(int)g[0]].push_back({(int)g[0],(int)g[1],(int)g[2],(int)g[3],g[4],g[5],g[6],g[7],(int)g[8],(int)g[9],g[10],(int)g[11]});}
 int ck=atoi(v[2]),y0=atoi(v[3]),y1=atoi(v[4]),ed=atoi(v[5]);int EIND=dagnr(ed/10000,ed/100%100,ed%100);bool alles=c>6&&!strcmp(v[6],"vol");
 vector<double> KS={.2,.3,.4,.5,.6,.8,1.};vector<int> KN={1,2,3,5,8};vector<double> EG={1,.5};
 if(alles){double w[2][2]={{0,0},{0,0}};vector<double> jw(y1-y0+1,0);for(auto&L:SE)for(auto&g:L){double r=g.u*(g.p1-g.p0)*g.dr;time_t t=(time_t)(g.s+D0)*86400;struct tm*x=gmtime(&t);int y=x->tm_year+1900;if(y>=y0&&y<=y1){jw[y-y0]+=r;w[g.m][0]+=r;}}printf("som van alle delen, %% van vast saldo, zonder kosten: goud %.1f btc %.1f | per jaar",w[0][0],w[1][0]);for(double x:jw)printf(" %.1f",x);printf("\n");return 0;}
 // eigen instelling: fut ... een <rekening> <k> <eg> <heel>
 for(int r=0;r<6;r++)for(double k:KS)for(double eg:EG)for(int heel=1;heel>=((alles||c>7)?0:1);heel--){
   if(c>7&&!strcmp(v[6],"een")&&(atoi(v[7])!=r||fabs(atof(v[8])-k)>1e-9||fabs(atof(v[9])-eg)>1e-9||heel!=atoi(v[10])))continue;
   vector<vector<int>> ok(KN.size(),vector<int>(y1-y0+1,0));vector<double> pog(KN.size(),0),kw(KN.size(),0),duur(KN.size(),0);int tot=0;
   for(int y=y0;y<=y1;y++){int a=dagnr(y,1,1),b=min(dagnr(y,12,31),EIND-90);for(int q=0;q<183;q++){int t0=a+(int)llround((double)(b-a)*q/182);int s=t0-D0,se=min(ns,t0+90-D0);if(s<0)s=0;tot++;int n=0,s2=s,res=0,eind=0;while(n<8&&s2<se){n++;Uit u=reken(RK[r],s2,se,k,eg,ck,heel,0);res=u.res;eind=u.dag;if(res==1||res==0)break;s2=u.dag+1;
        }
      // per maximum aantal rekeningen
      for(size_t z=0;z<KN.size();z++){bool g=res==1&&n<=KN[z];ok[z][y-y0]+=g;pog[z]+=min(n,KN[z]);kw[z]+=(n>KN[z])||(n==KN[z]&&res==-1);if(g)duur[z]+=eind-s+1;}
    }}
   for(size_t z=0;z<KN.size();z++){int som=0,mn=999;for(int x:ok[z]){som+=x;mn=min(mn,x);}printf("%s %.1f %.1f %s %d %d %d %.2f %.3f %.0f",RK[r].n,k,eg,heel?"heel":"deel",KN[z],som,mn,pog[z]/tot,kw[z]/tot,duur[z]/max(1,som));for(int x:ok[z])printf(" %d",x);printf("\n");}
 }}
