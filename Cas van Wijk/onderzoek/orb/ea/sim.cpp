// Draait de echte code van TVW-ORB.mq5 (omgezet met naar_cpp.py) op echte ticks. sim <M5.bar> <tickmap> <werkmap> <van jjjj-mm> <tot en met jjjj-mm> [naam=waarde ...]
// naam = een input van de EA, of: herstart=<uren tussen twee herstarts>, seconde=1 (klok elke seconde in plaats van elke minuut), modus=2 (geen demo), marge=0 (netting), algo=0, nieuws=1, tester=1 (Strategietester: TimeGMT is de servertijd), top=<bewaarde hoogste stand>, saldo=, slip=<deel van de prijs>, digits=3 (prijzen in duizendsten, zoals de ticks), balken=<uit.bar met de M15-candles>
#include "mt5.hpp"
#include "ea.inc"
#include <iostream>
long serverVerschil(long utc){return (UurNewYork(utc)+7)*3600;}
struct Tik{long t;int b,a;};struct Bar{double t,o,h,l,c,v,s;};
template<class T>std::vector<T>laad(const string&f){FILE*x=fopen(f.c_str(),"rb");std::vector<T>v;if(!x){fprintf(stderr,"mist %s\n",f.c_str());exit(1);}fseek(x,0,SEEK_END);v.resize(ftell(x)/sizeof(T));rewind(x);if(fread(v.data(),sizeof(T),v.size(),x)!=v.size())exit(1);fclose(x);return v;}
int main(int c,char**v){
 string van=v[4],tot=v[5];sim.map=v[3];double herstart=0;long stap=60000;string balken;
 for(int i=6;i<c;i++){string s=v[i];size_t p=s.find('=');string n=s.substr(0,p),w=s.substr(p+1);double x=atof(w.c_str());
  #define IN(N) if(n==#N)N=(decltype(N))x;else
  IN(AlleenMeekijken)IN(DemoRekening)IN(Azie)IN(Londen)IN(NewYork)IN(Beurs)IN(Doel)IN(DoelWaarde)IN(TweedeInstap)IN(SluitEindeSessie)IN(MaxVertragingSec)IN(RisicoPct)IN(CommissiePerLot)IN(MaxLots)IN(DagverliesPct)IN(MaxTerugvalPct)IN(MaxOpenPositions)IN(MaxSpreadPctVanStop)IN(NieuwsVoorMin)IN(NieuwsNaMin)IN(SluitVoorWeekendMin)IN(ConsistentiePct)IN(ChallengeStartSaldo)IN(ChallengeDoelPct)IN(KennisVanBrein)IN(TesterUren)
  if(n=="AzieTijd")AzieTijd=w;else if(n=="herstart")herstart=x;else if(n=="seconde")stap=1000;else if(n=="modus")sim.modus=(int)x;else if(n=="marge")sim.marge=(int)x;else if(n=="algo")sim.algo=(int)x;else if(n=="nieuws")sim.nieuws=(int)x;else if(n=="tester")sim.tester=(int)x;else if(n=="top")sim.G["TVW-ORB top 5001"]=x;else if(n=="saldo")sim.balans=x;else if(n=="slip")sim.slip=x;else if(n=="digits")sim.digits=(int)x;else if(n=="balken")balken=w;else{fprintf(stderr,"onbekend %s\n",n.c_str());return 1;}}
 // geschiedenis: M15 uit M5 tot de eerste tick
 auto maand=[](int j,int m){char b[16];snprintf(b,16,"%d-%02d",j,m);return string(b);};int j=atoi(van.c_str()),m=atoi(van.c_str()+5);long begin=0;MqlRates k{};bool heeft=false;
 auto dicht=[&](){if(heeft)sim.M.push_back(k);heeft=false;};auto kaars=[&](long utc,double o,double h,double l,double cl,long vol){long t=utc-utc%900+serverVerschil(utc);if(!heeft||k.time!=t){dicht();k={t,o,h,l,cl,vol,0,0};heeft=true;}else{k.high=std::max(k.high,h);k.low=std::min(k.low,l);k.close=cl;k.tick_volume+=vol;}};
 long minuut=0,start=0;int code=-1;
 for(;maand(j,m)<=tot;m==12?(m=1,j++):m++){auto T=laad<Tik>(string(v[2])+"/"+maand(j,m)+".bin");if(!begin){begin=T[0].t;for(auto&b:laad<Bar>(v[1]))if(b.t<begin-begin%900000&&b.t>begin-120LL*86400000)kaars((long)(b.t/1000),b.o,b.h,b.l,b.c,(long)b.v);}
  for(auto&t:T){sim.ms=t.t;long s=t.t/1000;if(sim.digits==3)sim.q={s+serverVerschil(s),t.b/1000.,t.a/1000.};else{long b=lround(t.b/10.),a=std::max(b+1,lround(t.a/10.));sim.q={s+serverVerschil(s),b/100.,a/100.};}kaars(s,sim.q.bid,sim.q.bid,sim.q.bid,sim.q.bid,1);
   if(code<0){code=OnInit();if(code!=INIT_SUCCEEDED){printf("OnInit geweigerd\n");return 0;}start=t.t;}
   sim.stops();OnTick();if(t.t/stap!=minuut){minuut=t.t/stap;OnTimer();if(herstart>0&&t.t-start>herstart*3600000){OnDeinit(3);start=t.t;for(auto&x:S)x=Sessie{};Balken={};nBalken=0;sym=logBestand=wereld="";sleutels={};besluiten={};gemeld={};laatsteBalk=laatsteStand=laatsteSlot=0;top=comLot=0;if(OnInit()!=INIT_SUCCEEDED)return 1;}/* een herstart weet niets meer uit het geheugen */}}}
 std::map<long,Deal>in;for(auto&d:sim.D){if(d.entry==DEAL_ENTRY_IN){in[d.id]=d;continue;}Deal&a=in[d.id];printf("%ld;%s;%d;%ld;%ld;%.5f;%.5f;%d;%.2f\n",d.id,a.comment.c_str(),a.type?-1:1,a.t-serverVerschil(a.t-7*3600),d.t-serverVerschil(d.t-7*3600),a.price,d.price,d.reason,a.lots);}
 if(!balken.empty()){FILE*f=fopen(balken.c_str(),"wb");for(auto&k:sim.M){double r[7]={(double)(k.time-serverVerschil(k.time-7*3600))*1000,k.open,k.high,k.low,k.close,(double)k.tick_volume,0};fwrite(r,8,7,f);}fclose(f);}
 fprintf(stderr,"saldo %.2f open %zu lijnen %zu\n%s",sim.balans,sim.P.size(),sim.lijnen.size(),sim.paneel.c_str());
}
