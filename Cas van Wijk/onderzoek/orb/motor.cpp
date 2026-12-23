// Ronde 108: backtestmotor TVW-ORB (opening range breakout M15 op goud). Bouwen: g++ -O2 -std=c++17 -o motor orb/motor.cpp
// motor <koersen.bar | tickmap> <nul|echt|hoog|x3|bron> <uit.bin> <sessies a-b van 0-19> <van jaar> <tot en met jaar> <nieuws.csv|-> [alles|basis|combi:<filters,met,komma>[:<beheer>]] [toon:<sessie>:<soort>:<doel>] [wacht=<ms>] [slip=<deel van de prijs>]
// Uitvoer per trade 32 bytes: variant, tijd in en uit (s UTC), reden, richting, netto per ounce, risico per ounce, grootste tegenloop, grootste terugval. variant = sessie*NS*ND + soort*ND + doel.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
#include <dirent.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
using namespace std;typedef int64_t I;
const I MIN=60000,HR=3600000,DAG=86400000,M15=15*MIN;
// ---- tijd: alles in ms UTC, zomertijd volgens de regels van Londen en New York
static I dagen(int y,int m,int d){y-=m<=2;I e=(y>=0?y:y-399)/400;unsigned a=y-e*400,b=(153*(m+(m>2?-3:9))+2)/5+d-1,c=a*365+a/4-a/100+b;return e*146097+(I)c-719468;}
static int jaar(I t){I z=(t>=0?t/DAG:(t-DAG+1)/DAG)+719468,e=(z>=0?z:z-146096)/146097;unsigned d=z-e*146097,y=(d-d/1460+d/36524-d/146096)/365,q=d-(365*y+y/4-y/100),m=(5*q+2)/153;return (int)(y+e*400)+(m>=10);}
static int wd(I d){return (int)(((d+4)%7+7)%7);}
static I zondag(int y,int m,int n){I a=dagen(y,m,1);return (a+(7-wd(a))%7+7*(n-1))*DAG;}
static I laatsteZondag(int y,int m){I a=dagen(m==12?y+1:y,m==12?1:m+1,1)-1;return (a-wd(a))*DAG;}
static int nyOff(I t){static map<int,pair<I,I>>c;int y=jaar(t);auto i=c.find(y);if(i==c.end())i=c.insert({y,{zondag(y,3,2)+7*HR,zondag(y,11,1)+6*HR}}).first;return t>=i->second.first&&t<i->second.second?-4:-5;}
static int ldOff(I t){static map<int,pair<I,I>>c;int y=jaar(t);auto i=c.find(y);if(i==c.end())i=c.insert({y,{laatsteZondag(y,3)+HR,laatsteZondag(y,10)+HR}}).first;return t>=i->second.first&&t<i->second.second?1:0;}
static I server(I t){return t+(nyOff(t)+7)*HR;}
static int nachten(I a,I b){I x=server(a)/DAG,y=server(b)/DAG;int n=0;for(I q=x+1;q<=y;q++){int w=wd(q);n+=w==0||w==6?0:w==4?3:1;}return n;}
struct Sessie{const char*n;int zone,start,eind;};// zone 0 Tokio, 1 Londen, 2 New York; minuten plaatselijke tijd
const Sessie S[4]={{"Azie",0,540,1020},{"Londen",1,480,990},{"NewYork",2,480,1020},{"Beurs",2,570,960}};const int SCH[5]={-60,-30,0,30,60};
static int zoneOff(int z,I t){return z==0?9:z==1?ldOff(t):nyOff(t);}
static I plaats(int z,I dag,int m){I t=dag*DAG+m*MIN;return t-zoneOff(z,t-zoneOff(z,t)*HR)*HR;}
// ---- varianten
const int ND=19,NS=22;struct Doel{int soort;double x;};// 0 dollars, 1 keer risico, 2 keer ATR, 3 keer range
const Doel D[ND]={{0,1},{0,2},{0,3},{0,5},{0,7.5},{0,10},{0,15},{0,20},{1,.5},{1,1},{1,1.5},{1,2},{1,3},{2,1},{2,2},{2,3},{3,.5},{3,1},{3,2}};
enum{BASIS,TWEEDE,EMA,ATRH,ATRL,VOL1,VOL15,RMIN,RMAX,SPREAD,NIEUWS,BUIT25,BUIT50,RETEST,H1T,H4T,BE05,BE1,TRAIL1,TRAILA,HELFT,SLOT};
const int BEHEER[NS]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,3,4,5,6};
struct Uit{I t;double v;int reden;double mae,ddi;};// v = resultaat per ounce voor kosten; reden 0 stop, 1 doel, 2 sessie-einde, 3 einde koersen
struct Rec{int32_t var,tin,tuit;int16_t reden,dir;float net,rd,mae,ddi;};
struct Kaars{I t;double o,h,l,c,v,s;};
struct Ev{bool ok=false;int dir=0;I tb=0,tin=0,eind=0;size_t pos=0;double in=0,sl=0,rh=0,rl=0,atr=0;bool vers=false;unsigned mag=0;};
static double K=1,COM=.00003,SLIP=.00002;static I WACHT=200;
// ---- één trade: loopt over v (winst per ounce) tot elke versie van het winstdoel dicht is
struct Loop{const Ev&e;int bh;double dist,vs,vt[ND],run=0,mae=0,ddi=0,atr;int ord[ND],nx=0;bool half=false;Uit*u;
 Loop(const Ev&e_,int b,Uit*o):e(e_),bh(b),u(o){dist=fabs(e.in-e.sl);vs=-dist;atr=e.atr;for(int j=0;j<ND;j++){const Doel&d=D[j];vt[j]=d.soort==0?d.x:d.soort==1?d.x*dist:d.soort==2?d.x*atr:d.x*(e.rh-e.rl);ord[j]=j;}sort(ord,ord+ND,[&](int a,int b){return vt[a]<vt[b]||(vt[a]==vt[b]&&a<b);});}
 double prijs(double v)const{return e.in+e.dir*v;}
 double tel(double v)const{return half?.5*dist+.5*v:v;}
 void dicht(I t,double v,int reden,bool markt){if(markt)v-=prijs(v)*SLIP;mae=max(mae,-v);ddi=max(ddi,run-v);for(;nx<ND;nx++)u[ord[nx]]={t,tel(v),reden,mae,ddi};}
 // doelen tot en met vh; bij 'helft dicht' eerst 1R
 void doelen(I t,double vh,bool gelijk){auto raak=[&](double d){return gelijk?vh>=d:vh>d;};while(nx<ND&&raak(vt[ord[nx]])){double d=vt[ord[nx]];if(bh==5&&!half&&d>dist)half=true;u[ord[nx]]={t,tel(d),1,mae,ddi};nx++;}if(bh==5&&!half&&nx<ND&&raak(dist)){half=true;}}
 void beheer(){if(bh==1&&run>=.5*dist)vs=max(vs,0.);else if(bh==2&&run>=dist)vs=max(vs,0.);else if(bh==3&&run>=dist)vs=max(vs,run-dist);else if(bh==4)vs=max(vs,run-2*atr);else if(bh==5&&half)vs=max(vs,0.);}
};
// ---- koersbron 1: M5-balken
struct Balken{vector<Kaars>b;
 bool open(const char*p){FILE*f=fopen(p,"rb");if(!f)return false;fseek(f,0,SEEK_END);size_t n=ftell(f)/56;rewind(f);vector<double>x(n*7);bool g=fread(x.data(),56,n,f)==n;fclose(f);for(size_t i=0;i<n;i++){const double*q=&x[i*7];b.push_back({(I)q[0],q[1],q[2],q[3],q[4],q[5],q[6]});}return g;}
 vector<Kaars>m15(){vector<Kaars>r;for(auto&x:b){I t=x.t/M15*M15;if(r.empty()||r.back().t!=t)r.push_back({t,x.o,x.h,x.l,x.c,x.v,x.s});else{auto&k=r.back();k.h=max(k.h,x.h);k.l=min(k.l,x.l);k.c=x.c;k.v+=x.v;}}return r;}
 bool instap(Ev&e){size_t i=lower_bound(b.begin(),b.end(),e.tb,[](const Kaars&k,I t){return k.t<t;})-b.begin();if(i>=b.size()||b[i].t>=e.tb+M15)return false;double s=b[i].s*K;e.in=e.dir>0?(b[i].o+s)*(1+SLIP):b[i].o*(1-SLIP);e.tin=b[i].t;e.pos=i;return true;}
 bool limiet(Ev&e,double px){size_t i=lower_bound(b.begin(),b.end(),e.tb,[](const Kaars&k,I t){return k.t<t;})-b.begin();for(;i<b.size()&&b[i].t<e.eind;i++){double s=b[i].s*K;if(e.dir>0?b[i].l+s<px:b[i].h>px){e.in=e.dir>0?min(px,b[i].o+s):max(px,b[i].o);e.tin=b[i].t;e.pos=i;e.vers=true;return true;}}return false;}
 void trade(const Ev&e,int bh,Uit*u){Loop L(e,bh,u);for(size_t i=e.pos;i<b.size();i++){const Kaars&k=b[i];double s=k.s*K,vo,vl,vh,vc;I t=k.t+5*MIN-1000;if(e.dir>0){vo=k.o-e.in;vl=k.l-e.in;vh=k.h-e.in;vc=k.c-e.in;}else{vo=e.in-k.o-s;vl=e.in-k.h-s;vh=e.in-k.l-s;vc=e.in-k.c-s;}
   if(i>e.pos&&vo<=L.vs){L.dicht(t,vo,0,true);return;}if(vl<=L.vs){L.dicht(t,L.vs,0,true);return;}
   L.mae=max(L.mae,-vl);L.ddi=max(L.ddi,L.run-vl);if(!(e.vers&&i==e.pos)){L.doelen(t,vh,false);if(L.nx>=ND)return;L.run=max(L.run,vh);L.beheer();}
   if(bh==6&&k.t+5*MIN>=e.eind){L.dicht(t,vc,2,true);return;}}
  double s=b.back().s*K;L.dicht(b.back().t+5*MIN-1000,e.dir>0?b.back().c-e.in:e.in-b.back().c-s,3,false);}
};
// ---- koersbron 2: echte ticks
#pragma pack(push,1)
struct Tk{I t;int32_t b,a;};
#pragma pack(pop)
struct Ticks{vector<const Tk*>p;vector<size_t>n;
 bool open(const char*d){vector<string>f;DIR*q=opendir(d);if(!q)return false;while(auto*x=readdir(q)){string s=x->d_name;if(s.size()>4&&s.substr(s.size()-4)==".bin")f.push_back(string(d)+"/"+s);}closedir(q);sort(f.begin(),f.end());for(auto&s:f){int h=::open(s.c_str(),O_RDONLY);struct stat st;fstat(h,&st);void*m=mmap(0,st.st_size,PROT_READ,MAP_SHARED,h,0);close(h);if(m==MAP_FAILED)return false;p.push_back((const Tk*)m);n.push_back(st.st_size/sizeof(Tk));}return !p.empty();}
 vector<Kaars>m15(){vector<Kaars>r;for(size_t m=0;m<p.size();m++)for(size_t i=0;i<n[m];i++){const Tk&x=p[m][i];I t=x.t/M15*M15;double b=x.b*1e-3;if(r.empty()||r.back().t!=t)r.push_back({t,b,b,b,b,1,(x.a-x.b)*1e-3});else{auto&k=r.back();if(b>k.h)k.h=b;if(b<k.l)k.l=b;k.c=b;k.v++;}}return r;}
 bool zoek(I t,size_t&m,size_t&i){for(m=0;m<p.size();m++)if(p[m][n[m]-1].t>=t){i=lower_bound(p[m],p[m]+n[m],t,[](const Tk&x,I q){return x.t<q;})-p[m];return true;}return false;}
 bool instap(Ev&e){size_t m,i;if(!zoek(e.tb,m,i))return false;I t0=p[m][i].t;if(t0>=e.tb+M15||!zoek(t0+WACHT,m,i)||p[m][i].t>=e.tb+M15)return false;const Tk&x=p[m][i];double b=x.b*1e-3,a=b+(x.a-x.b)*1e-3*K;e.in=e.dir>0?a*(1+SLIP):b*(1-SLIP);e.tin=x.t;e.pos=(m<<40)|(i+1);return true;}
 bool limiet(Ev&e,double px){size_t m,i;if(!zoek(e.tb+WACHT,m,i))return false;for(;m<p.size();m++,i=0)for(;i<n[m];i++){const Tk&x=p[m][i];if(x.t>=e.eind)return false;double b=x.b*1e-3,a=b+(x.a-x.b)*1e-3*K;if(e.dir>0?a<=px:b>=px){e.in=e.dir>0?min(px,a):max(px,b);e.tin=x.t;e.pos=(m<<40)|(i+1);return true;}}return false;}
 void trade(const Ev&e,int bh,Uit*u){Loop L(e,bh,u);size_t m=e.pos>>40,i=e.pos&((1ull<<40)-1);double v=0;for(;m<p.size();m++,i=0){const Tk*q=p[m];size_t z=n[m];for(;i<z;i++){const Tk&x=q[i];double b=x.b*1e-3;v=e.dir>0?b-e.in:e.in-b-(x.a-x.b)*1e-3*K;
    if(v<=L.vs){L.dicht(x.t,v,0,true);return;}if(bh==6&&x.t>=e.eind){L.dicht(x.t,v,2,true);return;}
    L.mae=max(L.mae,-v);L.ddi=max(L.ddi,L.run-v);
    if(v>L.run){L.run=v;if(v>=L.vt[L.ord[L.nx]]||(bh==5&&!L.half&&v>=L.dist)){L.doelen(x.t,v,true);if(L.nx>=ND)return;}if(bh)L.beheer();}}}
  L.dicht(p.back()[n.back()-1].t,v,3,false);}
};
// ---- kenmerken op M15, alleen met gesloten kaarsen
struct Ken{double atr,atrGem,e50,e200,volGem;int h1,h4;};
static vector<Ken>kenmerken(const vector<Kaars>&k){vector<Ken>r(k.size());double tr=0,sa=0,e50=0,e200=0,sv=0,eh=0,e4=0;int nh=0,n4=0,h1=0,h4=0;vector<double>T(k.size()),A(k.size());const double a50=2/51.,a200=2/201.;const int NA=1840;
 auto sluitH=[&](double c){eh=nh?eh+a50*(c-eh):c;nh++;h1=nh<50?0:c>eh?1:-1;};auto sluit4=[&](double c){e4=n4?e4+a50*(c-e4):c;n4++;h4=n4<50?0:c>e4?1:-1;};I hb=-1,qb=-1;double hc=0,qc=0;
 for(size_t i=0;i<k.size();i++){double p=i?k[i-1].c:k[i].o;T[i]=max(k[i].h,p)-min(k[i].l,p);tr+=T[i];if(i>=14)tr-=T[i-14];A[i]=tr/min<double>(14,i+1);sa+=A[i];if(i>=(size_t)NA)sa-=A[i-NA];e50=i?e50+a50*(k[i].c-e50):k[i].c;e200=i?e200+a200*(k[i].c-e200):k[i].c;
  I h=k[i].t/HR,q=server(k[i].t)/(4*HR);if(hb>=0&&h!=hb)sluitH(hc);hb=h;hc=k[i].c;if((k[i].t+M15)%HR==0){sluitH(hc);hb=-1;}if(qb>=0&&q!=qb)sluit4(qc);qb=q;qc=k[i].c;if((server(k[i].t)+M15)%(4*HR)==0){sluit4(qc);qb=-1;}
  r[i]={A[i],i>=(size_t)NA?sa/NA:0,e50,i>=600?e200:0,i>=20?sv/20:0,h1,h4};sv+=k[i].v;if(i>=20)sv-=k[i-20].v;}
 return r;}
static double med(vector<double>x){sort(x.begin(),x.end());return x[x.size()/2];}
template<class B>int draai(B&bron,int c,char**v){string kos=v[2];int a=0,z=19;sscanf(v[4],"%d-%d",&a,&z);int y0=atoi(v[5]),y1=atoi(v[6]);vector<I>nieuws;if(strcmp(v[7],"-")){FILE*f=fopen(v[7],"r");char r[4000];while(f&&fgets(r,4000,f))nieuws.push_back(atoll(r));if(f)fclose(f);}
 string wat=c>8?v[8]:"alles";int ts=-1,tk=-1,td=-1;for(int i=9;i<c;i++){sscanf(v[i],"toon:%d:%d:%d",&ts,&tk,&td);long w;double x;if(sscanf(v[i],"wacht=%ld",&w)==1)WACHT=w;if(sscanf(v[i],"slip=%lf",&x)==1)SLIP=x;}
 unsigned combi=0;int cbh=0;if(wat.rfind("combi:",0)==0){string s=wat.substr(6);size_t p=s.find(':');if(p!=string::npos){cbh=atoi(s.c_str()+p+1);s=s.substr(0,p);}char*q=&s[0];for(char*t=strtok(q,",");t;t=strtok(0,","))if(atoi(t)>0)combi|=1u<<atoi(t);}
 vector<Kaars>k=bron.m15();vector<Ken>f=kenmerken(k);map<I,size_t>ix;for(size_t i=0;i<k.size();i++)ix[k[i].t]=i;map<I,vector<double>>sd;for(auto&x:k)sd[x.t/DAG].push_back(x.s);vector<pair<I,double>>sm;for(auto&x:sd)sm.push_back({x.first,med(x.second)});
 FILE*uit=fopen(v[3],"wb");if(!uit)return 2;const bool alles=wat=="alles",cb=wat.rfind("combi:",0)==0;
 for(int cf=a;cf<=z;cf++){const Sessie&s=S[cf/5];int sch=SCH[cf%5];bool fil=alles&&cf%5==2;vector<Rec>R[NS*ND];I vrij[NS*ND];fill(vrij,vrij+NS*ND,(I)-1);vector<double>rg;
  for(I d=dagen(y0,1,1);d<=dagen(y1,12,31);d++){if(wd(d)%6==0)continue;I t0=plaats(s.zone,d,s.start+sch),te=plaats(s.zone,d,s.eind);auto x=ix.find(t0),y=ix.find(t0+M15);if(x==ix.end()||y==ix.end())continue;
   double rh=max(k[x->second].h,k[y->second].h),rl=min(k[x->second].l,k[y->second].l),w=rh-rl;double rm=rg.size()>=20?med(vector<double>(rg.end()-20,rg.end())):0;rg.push_back(w);if(!(w>0))continue;
   auto uitbraak=[&](size_t i,I na){for(;i<k.size()&&k[i].t+M15<te;i++)if(k[i].t+M15>na&&(k[i].c>rh||k[i].c<rl))return i;return (size_t)-1;};
   auto maak=[&](size_t i){Ev e;e.dir=k[i].c>rh?1:-1;e.tb=k[i].t+M15;e.eind=te;e.rh=rh;e.rl=rl;e.atr=f[i].atr;e.sl=e.dir>0?rl:rh;return e;};
   size_t i=uitbraak(y->second+1,0);if(i==(size_t)-1)continue;Ev e=maak(i);e.ok=bron.instap(e)&&e.dir*(e.in-e.sl)>0;if(!e.ok&&!fil)continue;const Ken&q=f[i];double sp=0;
   {unsigned m=0;auto zet=[&](int n,bool g){if(g)m|=1u<<n;};zet(EMA,q.e200>0&&e.dir*(k[i].c-q.e200)>0&&e.dir*(q.e50-q.e200)>0);zet(ATRH,q.atrGem>0&&q.atr>=q.atrGem);zet(ATRL,q.atrGem>0&&q.atr<q.atrGem);zet(VOL1,q.volGem>0&&k[i].v>=q.volGem);zet(VOL15,q.volGem>0&&k[i].v>=1.5*q.volGem);zet(RMIN,rm>0&&w>=.75*rm);zet(RMAX,rm>0&&w<=1.5*rm);
    auto j=lower_bound(sm.begin(),sm.end(),e.tb/DAG,[](const pair<I,double>&p,I g){return p.first<g;});if(j-sm.begin()>=20){vector<double>g;for(auto h=j-20;h<j;h++)g.push_back(h->second);size_t n=min(i+1,k.size()-1);sp=k[n].s;zet(SPREAD,sp<=1.5*med(g));}
    auto nw=lower_bound(nieuws.begin(),nieuws.end(),e.tb-30*MIN);zet(NIEUWS,nieuws.empty()||nw==nieuws.end()||*nw>e.tb+30*MIN);double deel=k[i].h>k[i].l?(e.dir>0?k[i].c-rh:rl-k[i].c)/(k[i].h-k[i].l):0;zet(BUIT25,deel>=.25);zet(BUIT50,deel>=.5);zet(H1T,q.h1==e.dir);zet(H4T,q.h4==e.dir);e.mag=m;}
   Uit u[7][ND]={},u2[ND]={},ur[ND]={};Ev e2,er;if(e.ok)for(int b=0;b<7;b++)if(!b||fil||(cb&&b==cbh))bron.trade(e,b,u[b]);
   for(int j=0;j<ND&&e.ok;j++)if(u[0][j].reden==0&&u[0][j].t<te){size_t n=uitbraak(i+1,u[0][j].t);if(n!=(size_t)-1){e2=maak(n);e2.ok=bron.instap(e2)&&e2.dir*(e2.in-e2.sl)>0;if(e2.ok)bron.trade(e2,0,u2);}break;}
   if(fil){er=maak(i);er.ok=bron.limiet(er,er.dir>0?rh:rl)&&er.dir*(er.in-er.sl)>0;if(er.ok)bron.trade(er,0,ur);}
   for(int so=0;so<NS;so++){if(so>TWEEDE&&!fil&&!(cb&&so==EMA))continue;const Ev*E=so==RETEST?&er:&e;if(!E->ok)continue;if(cb&&so==EMA){if((e.mag&combi)!=combi)continue;}else if(so>TWEEDE&&so!=RETEST&&so<BE05&&!(e.mag>>so&1))continue;
    const Uit*U=so==RETEST?ur:cb&&so==EMA?u[cbh]:u[BEHEER[so]];for(int j=0;j<ND;j++){int n=so*ND+j;if(E->tb<=vrij[n])continue;auto boek=[&](const Ev&g,const Uit&o){double com=g.in*COM,sw=nachten(g.tin,o.t)*g.in*(g.dir>0?.0002:.00005);vrij[n]=o.t;double rd=fabs(g.in-g.sl)+com,net=o.v-com-sw;
      R[n].push_back({cf*NS*ND+n,(int32_t)(g.tin/1000),(int32_t)(o.t/1000),(int16_t)o.reden,(int16_t)g.dir,(float)net,(float)rd,(float)o.mae,(float)o.ddi});
      if(cf==ts&&so==tk&&j==td)printf("%lld,%d,%.3f,%.3f,%.3f,%.3f,%lld,%.3f,%d,%.5f\n",(long long)g.tin,g.dir,g.rh,g.rl,g.in,g.sl,(long long)o.t,g.in+g.dir*o.v,o.reden,net/rd);};
     boek(*E,U[j]);if(so==TWEEDE&&U[j].reden==0&&e2.ok&&e2.tb>U[j].t)boek(e2,u2[j]);}}}
  for(auto&r:R)if(!r.empty())fwrite(r.data(),sizeof(Rec),r.size(),uit);
 }
 fclose(uit);return 0;}
int main(int c,char**v){if(c<8){fprintf(stderr,"zie de eerste regels van motor.cpp\n");return 1;}string kos=v[2];if(kos=="hoog"){K=1.6;SLIP=.00006;}else if(kos=="x3"){K=2.5;SLIP=.0001;}else if(kos=="nul"){K=0;SLIP=0;}else if(kos!="echt"&&kos!="bron")return 1;COM*=K;struct stat st;if(stat(v[1],&st))return 1;
 if(S_ISDIR(st.st_mode)){static Ticks t;if(!t.open(v[1]))return 1;return draai(t,c,v);}static Balken b;if(!b.open(v[1]))return 1;return draai(b,c,v);}
