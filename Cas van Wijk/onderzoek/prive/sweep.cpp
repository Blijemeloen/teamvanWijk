// Ronde 149 A: liquidity sweep met break-even. sweep <koersen.bin> <spread als deel van de prijs> <glijden per kant> <rente per nacht> [houd=<seconden>] [weekend=0] [trades=<versie>] [volg=<kaarsen>] [half=<R>] [betijd] [trend=<dagen>] [fijn=<koersen.bin>] [limiet=<1|2|3>] [meer] (betijd: ook het moment van break-even bij elke trade; fijn: signalen op de eerste koersen, sluiten op deze fijnere; limiet: na de omslag van structuur (C3) instappen op een teruglopende prijs, 6 kaarsen geldig: 1 = doorbroken niveau, 2 = halverwege, 3 = geveegd niveau; meer: ook het begin van de kaars die het niveau veegde)
// koersen: float64 [t in seconden servertijd (New York + 7), o, h, l, c], kwartierkaarsen. Uitvoer per versie en jaar: aantal, som van R, som van R^2, winnaars.
// g++ -O3 -march=native -std=c++20 -o sweep sweep.cpp
#include <bits/stdc++.h>
using namespace std;
struct K{double t,o,h,l,c;};
struct Blok{double t,h,l,c;int eind;}; // eind = eerste kwartier na dit blok
static vector<K> B,F;
vector<K> lees(const char*n){vector<K>u;FILE*f=fopen(n,"rb");if(!f){fprintf(stderr,"niet te openen: %s\n",n);exit(1);}K k;while(fread(&k,sizeof k,1,f)==1)u.push_back(k);fclose(f);return u;}
vector<Blok> blokken(long s,long schuif=0){vector<Blok>u;for(size_t i=0;i<B.size();i++){const long k=((long)B[i].t+schuif)/s;if(u.empty()||((long)u.back().t+schuif)/s!=k)u.push_back({(double)(k*s-schuif),B[i].h,B[i].l,B[i].c,0});auto&b=u.back();b.h=max(b.h,B[i].h);b.l=min(b.l,B[i].l);b.c=B[i].c;b.eind=i+1;}return u;}
int jaar(double t){time_t x=(time_t)t;tm g;gmtime_r(&x,&g);return g.tm_year+1900;}
const double DOEL[5]={1,2,3,5,0},BE[3]={0,.5,1};
int main(int a,char**v){
 B=lees(v[1]);
 const double sp=atof(v[2]),sl=atof(v[3]),nacht=atof(v[4]);const int N=B.size();
 int los=-1,volg=0,dagen=50,limiet=0;bool betijd=false,meer=false;double houd=86400,stap=1e9,half=0;bool weekend=true;for(int i=5;i<a;i++){const string s=v[i];if(s.rfind("houd=",0)==0)houd=atof(v[i]+5);else if(s=="weekend=0")weekend=false;else if(s=="betijd")betijd=true;else if(s=="meer")meer=true;else if(s.rfind("limiet=",0)==0)limiet=atoi(v[i]+7);else if(s.rfind("trades=",0)==0)los=atoi(v[i]+7);else if(s.rfind("volg=",0)==0)volg=atoi(v[i]+5);else if(s.rfind("half=",0)==0)half=atof(v[i]+5);else if(s.rfind("trend=",0)==0)dagen=atoi(v[i]+6);else if(s.rfind("fijn=",0)==0)F=lees(v[i]+5);else return fprintf(stderr,"onbekend: %s\n",v[i]),1;}
 for(int i=1;i<N;i++)stap=min(stap,B[i].t-B[i-1].t);
 const bool los_fijn=!F.empty();if(!los_fijn)F=B;double fst=1e9;const int NF=F.size();for(int i=1;i<NF;i++)fst=min(fst,F[i].t-F[i-1].t);
 if(los_fijn&&volg)return fprintf(stderr,"volg kan niet samen met fijn\n"),1;
 vector<double>atr(N);double e=B[0].h-B[0].l;for(int i=0;i<N;i++){const double tr=i?max(B[i].h,B[i-1].c)-min(B[i].l,B[i-1].c):B[i].h-B[i].l;e+=(tr-e)/14;atr[i]=e;}
 auto D=blokken(86400),W=blokken(604800,-3*86400+86400*7),H=blokken(3600),V=blokken(14400); // week begint op zondag of maandag, 1 januari 1970 was een donderdag
 vector<int>iD(N),iW(N);{size_t d=0,w=0;for(int i=0;i<N;i++){while(i>=D[d].eind)d++;while(i>=W[w].eind)w++;iD[i]=d;iW[i]=w;}}
 vector<int>trend(D.size(),0);vector<double>dr(D.size(),0);{double s=0,q=0;for(size_t d=0;d<D.size();d++){if((int)d>dagen)trend[d]=D[d-1].c>s/dagen?1:-1;s+=D[d].c;if((int)d>=dagen)s-=D[d-dagen].c;dr[d]=q;q+=((D[d].h-D[d].l)-q)/(d<14?d+1:14);}} // trend en dagbereik tot en met gisteren
 // Niveaus: elk niveau leeft van kwartier 'van' tot 'tot', en telt alleen de eerste keer dat de prijs erdoor gaat.
 struct Niv{int soort,kant,van,tot;double p;};vector<Niv>L;
 for(size_t d=1;d<D.size();d++)for(int k:{1,-1})L.push_back({0,k,D[d-1].eind,D[d].eind,k>0?D[d-1].h:D[d-1].l});
 for(size_t d=0;d<D.size();d++){const int s=d?D[d-1].eind:0;double h=-1,l=1e18;int e1=s;for(int i=s;i<D[d].eind;i++){const long u=(long)B[i].t%86400;if(u>=3600&&u<32400){h=max(h,B[i].h);l=min(l,B[i].l);}if(u<32400)e1=i+1;}int e2=e1;while(e2<D[d].eind&&(long)B[e2].t%86400<68400)e2++;if(h>0&&e2>e1)for(int k:{1,-1})L.push_back({1,k,e1,e2,k>0?h:l});}
 for(size_t w=1;w<W.size();w++)for(int k:{1,-1})L.push_back({2,k,W[w-1].eind,W[w].eind,k>0?W[w-1].h:W[w-1].l});
 auto draai=[&](vector<Blok>&X,int n,int soort,double leeftijd){vector<pair<int,double>>P[2];for(int j=n;j+n<(int)X.size();j++)for(int q=0;q<2;q++){bool ok=true;const double x=q?-X[j].l:X[j].h;for(int m=j-n;m<=j+n&&ok;m++)if(m!=j){const double y=q?-X[m].l:X[m].h;ok=m<j?y<x:y<=x;}if(ok){const int van=X[j+n].eind;P[q].push_back({van,q?-x:x});int tot=van;while(tot<N&&B[tot].t<X[j].t+leeftijd)tot++;L.push_back({soort,q?-1:1,van,tot,q?-x:x});}}return array<vector<pair<int,double>>,2>{P[0],P[1]};};
 auto PH=draai(H,5,3,5*86400);draai(V,3,4,20*86400);
 for(int q=0;q<2;q++)for(size_t j=1;j<PH[q].size();j++)for(size_t m=j;m-->0&&j-m<6;){const int van=PH[q][j].first;const double x=PH[q][j].second,y=PH[q][m].second;if(B[van-1].t-B[PH[q][m].first-1].t>10*86400)break;const double mx=q?min(x,y):max(x,y);if(fabs(x-y)>.1*dr[iD[van-1]])continue;bool vrij=true;for(int i=PH[q][m].first;i<van&&vrij;i++)vrij=q?B[i].l>=mx:B[i].h<=mx;if(!vrij)continue;int tot=van;while(tot<N&&B[tot].t<B[van-1].t+5*86400)tot++;L.push_back({5,q?-1:1,van,tot,mx});break;}
 static double U[1620][24][4];
 auto tel=[&](int nr,int j,double r){auto&u=U[nr][j-2004];u[0]++;u[1]+=r;u[2]+=r*r;u[3]+=r>0;};
 for(auto&n:L){int i=n.van;const int k=n.kant;if(i>=N)continue;if(k>0?B[i].o>n.p:B[i].o<n.p)continue; // al voorbij bij de opening: geen sweep
  while(i<n.tot&&!(k>0?B[i].h>n.p:B[i].l<n.p))i++;
  if(i>=n.tot||i<200)continue;
  double top=k>0?B[i].h:B[i].l;double klein=k>0?1e18:-1;for(int m=i-4;m<i;m++)klein=k>0?min(klein,B[m].l):max(klein,B[m].h);
  int in[3]={-1,-1,-1};double ex[3];int terug=-1;
  for(int m=i;m<min(N,i+4);m++){top=k>0?max(top,B[m].h):min(top,B[m].l);if(k>0?B[m].c<n.p:B[m].c>n.p){terug=m;break;}}
  if(terug<0)continue;
  if(terug==i){in[0]=i;ex[0]=top;}in[1]=terug;ex[1]=top;
  for(int m=terug;m<min(N,terug+9);m++){top=k>0?max(top,B[m].h):min(top,B[m].l);if(k>0?B[m].c<klein:B[m].c>klein){in[2]=m;ex[2]=top;break;}}
  for(int c=0;c<3;c++){const int s=in[c];if(s<0||s+1>=N||(limiet&&c!=2))continue;const int d=-k;double p=B[s].c,af=max(.5*atr[s],fabs(ex[c]-p)+.25*atr[s]);const long u=(long)B[s].t%86400+(long)stap;const bool zone=(u>=36000&&u<46800)||(u>=55800&&u<64800);const int tr=trend[iD[s]];
   const int j=jaar(B[s].t);
   int xs=los_fijn?int(lower_bound(F.begin(),F.end(),B[s].t+stap,[](const K&k,double t){return k.t<t;})-F.begin()):s+1;if(los_fijn&&(xs==0||xs>=NF||F[xs].t>B[s].t+stap+86400))continue; // geen fijne koersen op dit moment
   double in0=B[s].t;bool meteen=false; // meteen: op de kaars van instap al door de stop
   if(limiet){const double L=limiet==1?klein:limiet==2?(ex[c]+B[s].c)/2:n.p,stop=ex[c]-d*.25*atr[s];int x=xs;const double eind=B[s].t+7*stap;while(x<NF&&F[x].t<eind&&(d>0?F[x].l>L:F[x].h<L))x++;if(x>=NF||F[x].t>=eind||d*(F[x].o-stop)<=0)continue;p=d>0?min(L,F[x].o):max(L,F[x].o);af=max(.5*atr[s],fabs(ex[c]-p)+.25*atr[s]);meteen=d*((d>0?F[x].l:F[x].h)-p)<=-af;in0=F[x].t;xs=x+1;if(xs>=NF)continue;}
   const double kost=p*(sp+(limiet?1:2)*sl)/af;
   for(int q=0;q<15;q++){const double doel=DOEL[q/3],be=BE[q%3];double st=-1,r=0,top=0,bt=0;bool uit=false;int x=xs;if(meteen){r=-1;uit=true;x=xs-1;}for(;!uit&&x<NF;x++){
     if(F[x].t>=in0+houd||(weekend&&F[x].t-F[x-1].t>86400)){r=d*(F[x-1].c-p)/af;uit=true;x--;break;}
     const double o=d*(F[x].o-p)/af,g=(d>0?F[x].h-p:p-F[x].l)/af,z=(d>0?F[x].l-p:p-F[x].h)/af;
     if(o<=st){r=o;uit=true;break;}if(z<=st){r=st;uit=true;break;}if(doel>0&&g>=doel){r=max(doel,o);uit=true;break;}
     top=max(top,g);if(be>0&&g>=be){st=max(st,0.);if(bt==0)bt=F[x].t+fst;}
     if(half>0&&top>=half)st=max(st,top/2); // helft van de beste winst vast
     if(volg>0&&top>=1&&x-s>=volg){double w=1e18;for(int m=x-volg+1;m<=x;m++)w=min(w,(d>0?B[m].l-p:p-B[m].h)/af);st=max(st,w);}} // stop op het uiterste punt van de laatste kaarsen
    if(!uit)continue;
    const long nachten=(long)F[x].t/86400-(long)in0/86400;r-=kost+nachten*nacht*p/af;
    for(int f=0;f<3;f++){if(f==1&&tr!=d)continue;if(f==2&&tr!=-d)continue;for(int w=0;w<2;w++){if(w&&!zone)continue;const int nr=((((n.soort*3+c)*15+q)*3+f)*2+w);tel(nr,j,r);if(nr==los){printf(betijd?"T;%ld;%ld;%d;%.6g;%.6g;%.4f;%.0f":"T;%ld;%ld;%d;%.6g;%.6g;%.4f",(long)(limiet?in0:B[s].t+stap),(long)(F[x].t+fst),d,p,af,r,bt);if(meer)printf(";%.0f;%.0f",B[i].t,B[s].t);puts("");}}}}}}
 if(los<0)for(int nr=0;nr<1620;nr++)for(int j=0;j<24;j++)if(U[nr][j][0]>0)printf("%d;%d;%.0f;%.5f;%.5f;%.0f\n",nr,j+2004,U[nr][j][0],U[nr][j][1],U[nr][j][2],U[nr][j][3]);}
