// Draait de echte code van TVW-Plus.mq5 (omgezet door proef.cjs) op de kwartiercandles en kosten van de testmotor.
// sim starten <map> <jaar> [naam=waarde ...]   de starts van een jaar: fase 1, 2 dagen wachten, fase 2, samen hoogstens 90 dagen
// sim lijn <map> <van> <tot> <stap>            filterstand per serverdag met de geschiedenis die de robot live opvraagt (dagnummers)
// sim keus <map> <van> <tot>                   keuze van het Azie-deel per werkdag, ook met de geschiedenis van dat moment
// sim tikcandles <tikmap> <map>                 uur-, kwartier- en 5-minutencandles van goud uit echte tikken (tH.bin, tM.bin, tK.bin)
// naam = saldo, starts, eerste, laatste, elke (alleen elke zoveelste start), filter=<bestand>|robot|goed, slip (deel van de prijs), handel=1 (alle trades), praat=1 (logboek), samen=1 (goud en bitcoin lopen in elk kwartier gelijk op),
//        fijn=<stapjes> (goud volgt echte 5-minutencandles met zoveel stapjes per stuk, bitcoin ertussendoor), omkeer=1 (top en bodem van elke candle andersom), sluitslip (deel van de prijs), comuit (deel van de commissie bij het sluiten),
//        tik=<tikmap> (goud volgt echte tikken met bied en laat, jjjj-mm.bin met per tik UTC in ms en bied en laat in duizendsten), tikcandles=1 (candles uit die tikken, zonder de tikken zelf),
//        herstart=<gemiddeld aantal uren>, weiger=<kans per order>, modus, login, algo, marge, klok (seconden), demo, wachtend, verberg, btcweg=<dagen vanaf de start zonder bitcoin>, meld=1 (berichten naar de telefoon), leeg=<tikken zonder saldo na de start>, traag=<tikken voor MT5 een nieuwe trade laat zien>, dubbel=1 (de robot op twee grafieken), stort=<bedrag dat er na 20 dagen bij komt>, zaad,
//        tweede=<dagen> (ronde 130: staat fase 1 na zoveel dagen of later onder de start, of is de rekening kwijt, dan een nieuwe challenge voor de rest van de tijd), hoogstens=<aantal challenges na elkaar, standaard 2; de laatste loopt altijd door>, volg=1 (hetzelfde, maar de dag na het bericht van de robot zelf), nieuwena=<dagen> (de instelling NieuweNa van de robot), apart=1 (fase 2 op een nieuwe rekening met hetzelfde beginsaldo), echt=<nummer> firma=FTMO (de challenge-stand van de robot, samen met apart=1), telvanaf=<tijd>, keus=<uitvoer van sim keus> (Azie-keuze uit een bestand), mee=1 (daarbij altijd mee met het signaal, ronde 134), hefg=<hefboom goud> hefb=<hefboom bitcoin> (marge, geeft een regel M: hoogste gebruik, geweigerde orders, starts met weigering, starts boven 80%; ronde 135), breed=<keer> breedb=<keer> (met fijn: spread van goud rond middernacht en in het eerste kwartier na een pauze, en van bitcoin rond middernacht, ronde 133), dertig=1 (streng: 30 dagen zonder nieuwe trade of 30 nachten 8% onder de start = kwijt), door=<dagen> (zo lang nog door nadat de challenge gehaald of kwijt is: hij mag dan niets meer doen)
//        plan=<letters> (ronde 137: tactiek per challenge na elkaar, de laatste letter blijft gelden: P = 1.3 Plus, S = de snelle versie, dus zonder rem en filter, M = S in fase 1 en P in fase 2, N = zonder Azie met goud 0,875 en bitcoin 0,90, ronde 140), sprint=<dagen> (ronde 140: rem uit in fase 1 vanaf zoveel dagen na de eerste trade, niet bij de laatste challenge), groot=<keer het risico van S en M>, uitvorm=<keer het risico als het filter uit staat, standaard 0.5>, rem1= en rem2=<1/0.7/0.4/0.25/0.1> (andere rem in fase 1 of fase 2: vanaf 99,5 / 98 / 96 / 94% van de start en daaronder), rem2tot=<rem2 alleen bij de eerste zoveel challenges>, keuring=<fase 2 begint zoveel dagen na het halen van fase 1, standaard 3>
//        gew2=<goud/azie/bitcoin> vrij2=1 (ronde 138: ander gewicht of geen filter in fase 2), hellend=<x> top=<y> (ronde 138, funded: risico keer 1 + x keer de winst boven de start, hoogstens keer y), gewf=<goud/azie/bitcoin> (ronde 139, funded: risico per trade in %, nu 0.42/0.48/0.30), dagruim=<procent> (funded: open risico plus het verlies van vandaag hoogstens zoveel procent van de start), reminfase2=1 (de instelling RemInFase2 van de robot)
//        goudnu=<prijs> btcnu=<prijs> (ronde 137: het kleinste lot weegt bij elke start evenveel als bij deze prijs, koersen en kosten blijven in procenten gelijk), toeslag=<deel van winst en verlies dat FTMO rekent op een rekening die niet in dollars is, 0.007>
//        kleinlot=<deel> (ronde 143, funded: het kleinste lot mag vanaf dit deel van het gewenste risico, nu 0.5; kleinvan=<procent>: alleen bij een saldo vanaf zoveel procent van de start, daaronder 0.5; rem1= geldt ook op funded)
//        daarna=<dagen> (ronde 142: na het slagen zoveel dagen later een funded rekening met Funded houden, tot dagen= na de start. Regels H: jaar;start;dagen tot geslaagd;aantal challenges;dagen funded;uitbetaald %;stand aan het eind %;kwijt)
//        funded=<nummer> (ronde 136: een funded rekening zonder doel, met dagen=365 starts=61 elke=2) nieuws=<bestand met servertijden> agenda=<kans dat de robot de nieuwsagenda kan lezen, 0 = nooit> buffer=<procent boven de start dat bij het uitbetalen blijft staan, 3>. Geeft regels F: jaar;start;kwijt;dagen;uitbetaald in % van de start;stand aan het eind in %;goud binnen 2 minuten van groot nieuws;goud open tijdens een pauze boven 2 uur;bitcoin open in het weekend
//        prive=<nummer> (de tactiek Eigen account van de robot, ronde 144 en 145; tot ronde 144 was dat funded=5001 firma=FTMO modus=2 eigen=1) stortmaand=<bedrag dat er elke maand bij komt, onder nul = opnemen> startsaldo=<StartSaldo> eigen=<K, 1> vloer=<1 hoogste saldo, 2 inleg, 3 inleg en terug= x het hoogste saldo, zoals de robot> top=<hoogste saldo van voor de start> eigenmax=<hoogstens zoveel keer de gewichten, 3> gewf= (gewichten) dagpad=1. Regels E: jaar;start;dag;eindstand;diepste val vanaf de hoogste stand %;vanaf het hoogste saldo %;laagste onder de inleg %;slechtste dag %;kwijt;trades;hoogste saldo;alles wat er in ging, regels N: stand per maand
//        eplaf= eidee= ecap= (ronde 145, eigen account: plafond op het open risico 4.5, grens per idee 2 en per trade 0.9, in % van de basis) elaag=<uren> (stop van de trend op het laagste punt van zoveel uur, 24)
//        spreadg= spreadb= comg= comb= (spread en commissie in bp) renteg= renteb= (keer de nachtrente)
#include "mt5.hpp"
#include <map>
#include <cfenv>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/stat.h>
struct Robot{
#include "robot.inc"
};
long zomer(long utc){static long uur=-1,was=0;if(utc/3600==uur)return was;uur=utc/3600;return was=[&]{time_t x=utc;tm g;gmtime_r(&x,&g);const int j=g.tm_year;auto zondag=[&](int m,int n,int uur){tm a{};a.tm_year=j;a.tm_mon=m;a.tm_mday=1;time_t e=timegm(&a);gmtime_r(&e,&a);return e+((7-a.tm_wday)%7+7*(n-1))*86400L+uur*3600L;};return(long)(utc>=zondag(2,2,7)&&utc<zondag(10,1,6));}();}
struct Slot{long t;long i[2];};std::vector<Slot>slots;std::map<long,int>stand;std::map<long,std::pair<int,double>>keus;std::map<string,string>o;
struct Tik{long t;int b,a;};struct Maand{const Tik*p=nullptr;size_t n=0;long id=-1;
 void open(const string&map,long utc){time_t x=utc;tm g;gmtime_r(&x,&g);const long m=g.tm_year*12L+g.tm_mon;if(m==id)return;if(p)munmap((void*)p,n*sizeof(Tik));p=nullptr;n=0;id=m;char b[32];snprintf(b,32,"/%04d-%02d.bin",g.tm_year+1900,g.tm_mon+1);const int f=::open((map+b).c_str(),O_RDONLY);if(f<0)return;struct stat q;fstat(f,&q);n=q.st_size/sizeof(Tik);if(n)p=(const Tik*)mmap(nullptr,n*sizeof(Tik),PROT_READ,MAP_SHARED,f,0);close(f);}}maand;
double getal(const char*n,double anders=0){auto p=o.find(n);return p==o.end()?anders:atof(p->second.c_str());}
void laad(const string&map){for(int m=0;m<2;m++)for(int k=0;k<2;k++){string f=map+"/"+(m==0&&(o.count("tik")||o.count("tikcandles"))?string("t"):std::to_string(m))+(k?"M":"H")+".bin";FILE*x=fopen(f.c_str(),"rb");if(!x){fprintf(stderr,"mist %s\n",f.c_str());exit(1);}double r[6];auto&B=k?bron[m].M:bron[m].H;while(fread(r,8,6,x)==6)B.push_back({(long)r[0],r[1],r[2],r[3],r[4],1,(int)r[5],0});fclose(x);}
 if(FILE*x=fopen((map+(o.count("tikcandles")?"/tK.bin":"/0K.bin")).c_str(),"rb")){double r[6];while(fread(r,8,6,x)==6)bron[0].K.push_back({(long)r[0],r[1],r[2],r[3],r[4],1,(int)r[5],0});fclose(x);}
 std::map<long,Slot>S;for(int m=0;m<2;m++)for(size_t i=0;i<bron[m].M.size();i++){auto&s=S.try_emplace(bron[m].M[i].time,Slot{bron[m].M[i].time,{-1,-1}}).first->second;s.i[m]=(long)i;}for(auto&x:S)slots.push_back(x.second);}
long zoek(const std::vector<MqlRates>&B,long t){return std::lower_bound(B.begin(),B.end(),t,[](const MqlRates&b,long x){return b.time<x;})-B.begin();}
int beginFase=0,nummer=1;string plan;char soort='P'; // plan= : tactiek per challenge, zie boven
Robot*nieuw(){auto*r=new Robot();r->SNEL=soort=='P'||soort=='N'?0:getal("groot",1);if(soort=='N'){r->GEW1[0]=.875;r->GEW1[1]=0;r->GEW1[2]=.9;}if(nummer<getal("hoogstens",2))r->SPRINT=(int)getal("sprint");auto rem=[&](const char*k,double*w){if(o.count(k)&&sscanf(o[k].c_str(),"%lf/%lf/%lf/%lf/%lf",w,w+1,w+2,w+3,w+4)!=5){fprintf(stderr,"%s heeft vijf getallen nodig\n",k);exit(2);}};rem("rem1",r->REM1);if(nummer<=getal("rem2tot",99))rem("rem2",r->REM2);if(o.count("gewf"))sscanf(o["gewf"].c_str(),"%lf/%lf/%lf",r->GEWF,r->GEWF+1,r->GEWF+2);if(o.count("gew2"))sscanf(o["gew2"].c_str(),"%lf/%lf/%lf",r->GEW2,r->GEW2+1,r->GEW2+2);r->VRIJ2=getal("vrij2")>0;r->HELL=getal("hellend");r->TOP=getal("top",1);r->DAGRUIM=getal("dagruim");r->KLEINLOT=getal("kleinlot",.5);r->KLEINVAN=getal("kleinvan");r->EIGENK=getal("eigen",1);r->EIGENVLOER=(int)getal("vloer",3);if(o.count("prive")&&o.count("gewf"))sscanf(o["gewf"].c_str(),"%lf/%lf/%lf",r->EGEW,r->EGEW+1,r->EGEW+2);r->EigenRekening=(long)getal("prive");r->StartSaldo=getal("startsaldo");r->EIGENMAX=getal("eigenmax",3);r->EIGENTERUG=getal("terug",.7);r->TOPSALDO=getal("top");r->EPLAF=getal("eplaf",4.5)/100;r->EIDEE=getal("eidee",2)/100;r->ECAP=getal("ecap",.9);r->ELAAG=(int)getal("elaag",24);r->RemInFase2=getal("reminfase2")>0;r->DemoRekening=(long)getal("demo",o.count("echt")||o.count("funded")||o.count("prive")?0:5001);r->FundedRekening=(long)getal("funded");r->ChallengeRekening=(long)getal("echt");r->TelVanaf=(long)getal("telvanaf");r->BeginFase=beginFase?beginFase:(int)getal("fase",1);r->NieuweNa=(int)getal("nieuwena",60);return r;}
int fouten=0;inline void fout(const string&s){if(fouten++<20)fprintf(stderr,"FOUT %s %s\n",TimeToString(sim.nu).c_str(),s.c_str());}
// Eigen controles, los van de robot: elke trade een stop, hoogstens 4 + 1 + 3 trades, nooit meer dan 0,90% gepland risico, stops alleen strakker.
struct Wacht{size_t n=1;std::map<long,double>sl;std::map<long,double>risico;void kijk(){static const int top[3]={4,1,3};int a[3]={0,0,0};
 for(;n<sim.D.size();n++){auto&d=sim.D[n];if(d.entry!=DEAL_ENTRY_IN)continue;const double r=fabs(d.price-d.sl)*d.lots*bron[d.m].maat/(sim.saldo-d.com)*100;risico[d.id]=r;if(r>(o.count("prive")?getal("ecap",.9)*getal("eigenmax",3):.9)*1.03)fout("risico "+std::to_string(r)+"%");}
 for(auto&p:sim.P){const int k=(int)(p.magic%10);if(k>2)fout("vreemde magic");else if(++a[k]>top[k])fout("te veel trades");if(p.sl<=0)fout("trade zonder stop");auto it=sl.find(p.id);if(it!=sl.end()&&(p.type==0?p.sl<it->second-.011:p.sl>it->second+.011))fout("stop ruimer gezet");sl[p.id]=p.sl;}}};
struct Uitslag{int res,fase;long t;int n;double laag,dag;double gat=0;int diep=0;}; // gat = langste aantal dagen zonder nieuwe trade, diep = langste aantal nachten achter elkaar 8% of meer onder de start
long vulling=0;long adviezen=0; // zo vaak zei de robot in alle starts samen: tijd voor een nieuwe challenge
double margeTop=0,margeLaag=1e9;long margeDwang=0,margeKrap=0,margeStarts=0,margeDruk=0;bool margeNee=false,margeVol=false; // marge over alle starts, ronde 135
double fUit=0,fEind=0;long fNieuws=0,fPauze=0,fWeekend=0;double eTop=0,eSaldo=0,eVal=0,eValS=0,eDag=0,eIn=0;std::vector<double>eMaand; // funded: uitbetaald, stand aan het eind en overtredingen van de laatste start
Uitslag draai(long t0,long eind,int tweede=0){fUit=fEind=0;fNieuws=fPauze=fWeekend=0;eTop=eSaldo=eVal=eValS=eDag=0;eMaand.clear();eIn=getal("saldo",10000);const bool eigen=o.count("prive")>0;const double maandgeld=getal("stortmaand");double eInleg=eIn;const bool dagpad=getal("dagpad")>0;int eM=-1;long fLaatst=t0;const bool funded=o.count("funded")>0;agendaWerkt=getal("agenda",1);
 const double acc=getal("saldo",10000),spreadM[2]={getal("spreadg",sim.spreadBp[0])*1e-4,getal("spreadb",sim.spreadBp[1])*1e-4};sim=Sim();sim.comBp[0]=getal("comg",sim.comBp[0]);sim.comBp[1]=getal("comb",sim.comBp[1]);for(int d=0;d<2;d++){sim.rente[0][d]*=getal("renteg",1);sim.rente[1][d]*=getal("renteb",1);}sim.slip=getal("slip",.00006);sim.sluitSlip=getal("sluitslip");sim.comUit=getal("comuit");sim.toeslag=getal("toeslag");sim.hef[0]=getal("hefg");sim.hef[1]=getal("hefb");sim.saldo=acc;sim.nu=t0;sim.D.push_back({0,0,DEAL_ENTRY_IN,DEAL_TYPE_BALANCE,t0-3600,0,0,0,acc,0,0,0,'x'});
 sim.weiger=getal("weiger");sim.modus=(int)getal("modus");sim.login=(long)getal("login",5001);sim.algo=(int)getal("algo",1);sim.marge=(int)getal("marge",ACCOUNT_MARGIN_MODE_RETAIL_HEDGING);sim.klok=(long)getal("klok");sim.wachtend=(int)getal("wachtend");sim.tester=(int)getal("tester");sim.meld=(int)getal("meld");sim.leeg=(int)getal("leeg");sim.traag=(int)getal("traag");post.clear();wereld.clear();sim.praat=getal("praat")>0;if(o.count("firma"))sim.firma=o["firma"];sim.kans.seed((unsigned)getal("zaad",1));
 const double herstart=getal("herstart")*3600,btcweg=getal("btcweg");const bool samen=getal("samen")>0,omkeer=getal("omkeer")>0,eigenFilter=o["filter"]=="robot";const long verberg=(long)getal("verberg");const int fijn=o.count("tik")?1:(int)getal("fijn");const string tikmap=o.count("tik")?o["tik"]:"";std::mt19937 kans((unsigned)getal("zaad",1)+7);std::exponential_distribution<>duur(herstart>0?1/herstart:1);
 Robot*R=nieuw(),*R2=nullptr;if(R->OnInit()!=INIT_SUCCEEDED){printf("OnInit geweigerd\n");delete R;return{-2,0,t0,0,0,0};}if(getal("dubbel")>0){R2=nieuw();R2->OnInit();}
 long dag=t0/86400,opnieuw=herstart>0?t0+(long)duur(kans):LONG_MAX;Wacht w;Uitslag u{0,1,eind,0,0,0};long praag=-1,acht=-1,eerste=0,klaar=0;size_t was=0;bool net=true;const long door=(long)getal("door")*86400;const long na=(long)getal("nieuwena",60);const bool volg=tweede!=0&&getal("volg")>0;double nacht=acc,stort=getal("stort");bool gekeurd=false;long opende=t0;int diep=0;const double breedG=getal("breed",1),breedB=breedG>1?getal("breedb",3):1;const bool apart=getal("apart")>0&&beginFase==0,dertig=getal("dertig")>0;
 // Eigen account: storten telt bij de inleg en het hoogste saldo, opnemen verkleint ze in verhouding. Hier los van de robot bijgehouden.
 auto boek=[&](double x){if(!eigen)return;const double f=x<0?1+x/sim.saldo:1,bij=std::max(0.,x),v=sim.saldo+sim.open();eIn+=x;eInleg=eInleg*f+bij;eSaldo=eSaldo*f+bij;eTop=eTop*(v+x)/v;if(x>0)eTop=std::max(eTop,v+x);};
 auto tik=[&](int m,double bid,double ask,long t,bool gat){
  sim.nu=t;sim.q[m]={t,bid,ask};sim.stops(m,gat);sim.dwang();
  if(stort!=0&&t-t0>20*86400){boek(stort);sim.saldo+=stort;sim.D.push_back({0,0,DEAL_ENTRY_IN,DEAL_TYPE_BALANCE,t+sim.klok,0,0,0,stort,0,0,0,'x'});nacht+=stort;stort=0;}
  if(t>=opnieuw){R->OnDeinit(3);delete R;R=nieuw();R->OnInit();opnieuw=t+(long)duur(kans)+1;net=true;} // een herstart weet niets meer uit het geheugen
  if(!eigenFilter){const long sd=(t+sim.klok)/86400;auto p=stand.find(sd);const int s=R->SNEL>0||o["filter"]=="goed"||p==stand.end()?1:p->second;R->vorm=s;R->filter=s==1?1:getal("uitvorm",.5);R->filterDag=sd;}
  const long d=R->Utc(t)/86400;auto k=keus.find(d);if(k!=keus.end()){R->keusDag=d;R->keusDoe=k->second.first;R->keusVer=k->second.second;}
  const size_t voor=sim.D.size();size_t gezien=voor;if(verberg&&sim.D.size()>1)sim.verberg=(kans()%3==0)?(int)std::min<long>(verberg,(long)sim.D.size()-1):0;
  if(m==0)R->OnTick();else R->OnTimer();
  if(R2){sim.grafiek=2;R2->vorm=R->vorm;R2->filter=R->filter;R2->filterDag=R->filterDag;R2->keusDag=R->keusDag;R2->keusDoe=R->keusDoe;R2->keusVer=R->keusVer;R2->OnTick();sim.grafiek=1;if(R2->waarom=="")fout("twee robots handelen tegelijk");}
  sim.leeg=std::max(0,sim.leeg-1);sim.laat=std::max(0,sim.laat-1);
  sim.verberg=0;if(k==keus.end()&&R->keusDag==d)keus[d]={R->keusDoe,R->keusVer};
  for(;gezien<sim.D.size();gezien++)if(sim.D[gezien].entry==DEAL_ENTRY_IN&&sim.D[gezien].type<2){u.gat=std::max(u.gat,(t-opende)/86400.);opende=t;}
  if(sim.D.size()!=voor||t%900<2)w.kijk();
  // Eigen controle op het advies: elke ochtend om 8 uur in Praag wel of geen bericht, uitgerekend uit de trades en het saldo van MT5 zelf. Niet als de robot net herstart is of nog op MT5 wacht.
  if(!eerste)for(auto&d:sim.D)if(d.entry==DEAL_ENTRY_IN&&d.type<2){eerste=d.t;break;}
  if(R->laatsteStand==t+sim.klok){const long a=R->PraagDag(t-8*3600);if(a!=acht&&!net){
    const bool hoort=!funded&&!eigen&&na>0&&R->fase==1&&R->stadium==R->LOOPT&&eerste&&R->PraagDag(t)-R->PraagDag(eerste)>=na&&sim.saldo+sim.open()<R->start,zegt=R->post.find("NIEUWE CHALLENGE")!=string::npos;
    if(hoort!=zegt)fout(hoort?"advies ontbreekt":"advies op het verkeerde moment");
    if(zegt){adviezen++;if(volg)u.res=2;}}
   acht=a;net=false;}
  if(R->start<=0)return;
  const double v=sim.saldo+sim.open();if(eigen){eTop=std::max(eTop,v);eSaldo=std::max(eSaldo,sim.saldo);eVal=std::min(eVal,(v/eTop-1)*100);eValS=std::min(eValS,(v/eSaldo-1)*100);eDag=std::min(eDag,(v/nacht-1)*100);}u.laag=std::min(u.laag,(v/R->start-1)*100);const long pd=R->PraagDag(t);if(pd!=praag){praag=pd;nacht=sim.saldo;if(R->stadium==R->LOOPT){diep=v<=R->start*.92?diep+1:0;u.diep=std::max(u.diep,diep);}}u.dag=std::min(u.dag,(v-nacht)/R->start*100);};
 auto niveau=[&](int deel){const int m=deel/2;int n=0;double h=0;for(auto&t:R->T.v)if(t.deel==deel&&t.open){n++;h=std::max(h,t.in);}return n>0?h+R->K[m].atr:R->K[m].hoog;};
 for(size_t k=std::lower_bound(slots.begin(),slots.end(),t0,[](const Slot&s,long t){return s.t<t;})-slots.begin();k<slots.size()&&slots[k].t<eind;k++){
  const Slot&s=slots[k];
  if(eigen&&s.t/86400!=dag){const double v=sim.saldo+sim.open();time_t x=s.t;tm g;gmtime_r(&x,&g);if(g.tm_mon!=eM){if(eM>=0){eMaand.push_back(v);if(maandgeld!=0&&sim.saldo+maandgeld>0){boek(maandgeld);sim.saldo+=maandgeld;nacht+=maandgeld;sim.D.push_back({0,0,DEAL_ENTRY_IN,DEAL_TYPE_BALANCE,s.t+sim.klok,0,0,0,maandgeld,0,0,0,'x'});}}eM=g.tm_mon;if(R->start>0&&R->compleet&&R->boekingen==(int)sim.D.size()&&!R->T.v.empty()&&fabs(R->start-eInleg)>.01)fout("inleg "+std::to_string(R->start)+" in plaats van "+std::to_string(eInleg));}if(dagpad)printf("D;%ld;%.2f\n",s.t/86400,v);}
  if(funded){
   if(R->start>0&&fabs(R->start-acc)>.01)fout("start verschoven naar "+std::to_string(R->start));
   if(s.t/86400!=dag&&(s.t/86400+4)%7==6&&s.t-fLaatst>=14*86400-3600&&R->start>0){const double x=std::min(sim.saldo,sim.saldo+sim.open())-R->start*(1+getal("buffer",3)/100);if(x>=.005*R->start){sim.saldo-=x;nacht-=x;fUit+=x;fLaatst=s.t;sim.D.push_back({0,0,DEAL_ENTRY_IN,DEAL_TYPE_BALANCE,s.t+sim.klok,0,0,0,-x,0,0,0,'x'});}}
   const long i=s.i[0],wd=(s.t/86400+4)%7;for(auto&p:sim.P){if(p.m==1)fWeekend+=wd==0||wd==6;else if(i>0&&bron[0].M[i].time-bron[0].M[i-1].time>8100&&bron[0].M[i].time/86400!=20420)fPauze++; // 20420 = 28 november 2025, storing van de beurs, niet te voorzien
   }}
  if(s.t/86400!=dag){for(auto&p:sim.P){double n=0;for(long d=dag;d<s.t/86400;d++)n+=p.m==1?1:std::vector<double>{1,1,3,1,1,0,0}[(d+3)%7];p.swap-=p.lots*bron[p.m].maat*(p.type==0?sim.q[p.m].bid:sim.q[p.m].ask)*sim.rente[p.m][p.type]*n;}dag=s.t/86400;
   if(tweede>0&&s.t-t0>=tweede*86400L&&R->fase==1&&R->start>0&&sim.saldo+sim.open()<R->start){u.res=2;u.t=s.t;break;}}
  auto stap=[&](int m,int q){const long i=s.i[m];if(i<0||(m==1&&s.t-t0<btcweg*86400))return;const auto&b=bron[m].M[i];const double sp=spreadM[m]*b.close;
   if(q==0){sim.im[m]=i;const long uur=b.time/3600*3600,h=zoek(bron[m].H,uur+1)-1;sim.ih[m]=h;tik(m,b.open,b.open+sp,b.time+1+m,true);}
   if(q==1){const double nv=niveau(2*m);if(nv>b.open+sp&&nv<=b.high+sp)tik(m,nv-sp,nv,b.time+200+m,false);tik(m,b.high,b.high+sp,b.time+300+m,false);}
   if(q==2)tik(m,b.low,b.low+sp,b.time+600+m,false);
   if(q==3)tik(m,b.close,b.close+sp,b.time+898+m,false);};
  // Fijn verloop: elke candle loopt open, bodem, top, slot als hij steeg en open, top, bodem, slot als hij daalde.
  auto pad=[&](const MqlRates&b,double*x){const bool op=(b.close>=b.open)!=omkeer;x[0]=b.open;x[1]=op?b.low:b.high;x[2]=op?b.high:b.low;x[3]=b.close;};
  auto loop=[&](int m,double van,double naar,double sp,long t,long duurt){for(int i=1;i<=fijn;i++){const double p=van+(naar-van)*i/fijn,vorig=van+(naar-van)*(i-1)/fijn,nv=niveau(2*m);const long u=t+duurt*i/(fijn+1);if(nv>vorig+sp&&nv<=p+sp)tik(m,nv-sp,nv,u,false);tik(m,p,p+sp,u,false);}};
  if(!tikmap.empty()){double c[4];const bool B=s.i[1]>=0&&s.t-t0>=btcweg*86400;const double sb=B?spreadM[1]*bron[1].M[s.i[1]].close:0;int bk=0;const long uit=(zomer(s.t-7200-3600)?3:2)*3600L,van=(s.t-uit)*1000;
   auto btc=[&](){loop(1,c[bk],c[bk+1],sb,s.t+300*bk+250,48);bk++;};if(B){sim.im[1]=s.i[1];sim.ih[1]=zoek(bron[1].H,s.t/3600*3600+1)-1;pad(bron[1].M[s.i[1]],c);tik(1,c[0],c[0]+sb,s.t+1,true);}
   maand.open(tikmap,van/1000);bool eerste=true;const Tik*z=maand.p+maand.n;for(const Tik*x=std::lower_bound(maand.p,z,van,[](const Tik&k,long v){return k.t<v;});x<z&&x->t<van+900000;x++){const long t=x->t/1000+uit;while(B&&bk<3&&t>=s.t+300*bk+250)btc();
    if(eerste){eerste=false;sim.im[0]=s.i[0];sim.ih[0]=zoek(bron[0].H,s.t/3600*3600+1)-1;}tik(0,x->b*.001,x->a*.001,t,true);}
   while(B&&bk<3)btc();
  }else if(fijn){double g[4],c[4];const bool B=s.i[1]>=0&&s.t-t0>=btcweg*86400;const auto&K=bron[0].K;size_t j=zoek(K,s.t);
   auto zet=[&](int m){const long i=s.i[m];sim.im[m]=i;sim.ih[m]=zoek(bron[m].H,s.t/3600*3600+1)-1;};
   const double sb=B?spreadM[1]*bron[1].M[s.i[1]].close*(s.t%86400==0||s.t%86400==85500?breedB:1):0,sg0=s.i[0]>=0?spreadM[0]*bron[0].M[s.i[0]].close:0;const bool pauze=s.i[0]>0&&bron[0].M[s.i[0]-1].time<s.t-900;if(s.i[0]>=0)zet(0);if(B){zet(1);pad(bron[1].M[s.i[1]],c);tik(1,c[0],c[0]+sb,s.t+1,true);}
   for(int k=0;k<3;k++){const long t=s.t+300*k;const double sg=sg0*(pauze||(k==2&&s.t%86400==85500)?breedG:1);if(s.i[0]>=0&&j<K.size()&&K[j].time==t){pad(K[j++],g);tik(0,g[0],g[0]+sg,t+2,true);for(int q=0;q<3;q++)loop(0,g[q],g[q+1],sg,t+3+80*q,80);}if(B)loop(1,c[k],c[k+1],sb,t+250,48);}
  }else if(samen)for(int q=0;q<4;q++)for(int m=0;m<2;m++)stap(m,q);else for(int m=0;m<2;m++)for(int q=0;q<4;q++)stap(m,q);
  u.fase=R->fase;if(volg&&u.res==2){u.t=s.t;break;}
  // Eigen controle op de challenge-stand: gehaald = 4 dagen (Praag) met een nieuwe trade, saldo boven het doel en niets meer open. Kleine trades voor een handelsdag tellen we apart.
  if(o.count("echt")&&!gekeurd&&R->compleet&&R->stadium==R->GEHAALD){gekeurd=true;std::map<long,int>pd;for(auto&d:sim.D)if(d.entry==DEAL_ENTRY_IN&&d.type<2)pd[R->PraagDag(d.t)]++;
   if(pd.size()<4)fout("gehaald met "+std::to_string(pd.size())+" handelsdagen");
   if(sim.saldo<=acc*(R->fase==2?1.05:1.10))fout("gehaald met saldo "+std::to_string(sim.saldo));
   if(!sim.P.empty())fout("gehaald met open trades");
   if(R->fase!=R->BeginFase)fout("andere fase dan ingevuld");
   for(auto&d:sim.D)vulling+=d.entry==DEAL_ENTRY_IN&&d.type<2&&d.m==0&&d.lots<.011&&fabs(d.price-d.sl)<.00024*acc;} // stop op 0,02% van de start: 2 dollar bij 10.000
  if(apart&&(!o.count("echt")||R->compleet)&&(R->stadium==R->WACHT||(R->stadium==R->GEHAALD&&R->fase==1))){u.res=3;u.t=R->stadium==R->WACHT?R->wachtTot:R->PraagNacht(R->PraagDag(s.t)+(long)getal("keuring",3));break;} // fase 1 gehaald: verder op een nieuwe rekening
  if(R->stadium==R->LOOPT){u.gat=std::max(u.gat,(s.t-opende)/86400.);if(dertig&&(u.gat>30||u.diep>30)){u.res=-1;u.t=s.t;break;}}if(!klaar&&(R->stadium==R->GEHAALD||R->stadium==R->KWIJT)){u.res=R->stadium==R->GEHAALD?1:-1;u.t=klaar=s.t;was=sim.D.size();}
  if(klaar&&s.t-klaar>=door){if(sim.D.size()!=was)fout("handelt nog na het einde van de challenge");break;}
 }
 for(auto&d:sim.D)u.n+=d.entry==DEAL_ENTRY_IN&&d.type<2;
 if(sim.praat){for(auto&l:sim.log)printf("L;%s\n",l.c_str());printf("P;%s\n",sim.paneel.c_str());}
 if(getal("handel")>0){std::map<long,Deal>in;for(auto&d:sim.D){if(d.type>1)continue;if(d.entry==DEAL_ENTRY_IN){in[d.id]=d;continue;}auto&a=in[d.id];printf("T;%ld;%ld;%d;%d;%ld;%.3f;%.3f;%.2f;%ld;%.3f;%c;%.2f;%.3f\n",t0,d.id,(int)(a.magic%10),a.type?-1:1,a.t,a.price,a.sl,a.lots,d.t,d.price,d.reden,d.profit+d.swap+a.com,w.risico[d.id]);}
  for(auto&p:sim.P){auto&a=in[p.id];printf("T;%ld;%ld;%d;%d;%ld;%.3f;%.3f;%.2f;0;0;o;0;%.3f\n",t0,p.id,(int)(a.magic%10),a.type?-1:1,a.t,a.price,a.sl,a.lots,w.risico[p.id]);}}
 if(sim.hef[0]>0){margeTop=std::max(margeTop,sim.drukst);margeLaag=std::min(margeLaag,sim.niveau);margeDwang+=sim.gedwongen;margeKrap+=sim.krap;margeNee|=sim.krap>0;if(sim.drukst>.8)margeVol=true;}
 if(funded||eigen){fEind=(sim.saldo+sim.open())/acc*100-100;for(auto&d:sim.D)if(d.type<2&&d.m==0){auto p=std::lower_bound(nieuws.begin(),nieuws.end(),d.t-sim.klok-120);fNieuws+=p!=nieuws.end()&&*p<=d.t-sim.klok+120;}}
 delete R;delete R2;return u;}
// Candles uit tikken (biedprijs), in servertijd.
int tikcandles(const string&map,const string&uit){std::vector<MqlRates>B[3];const long duur[3]={3600,900,300};
 auto erbij=[](std::vector<MqlRates>&V,const MqlRates&x,long duur){const long c=x.time/duur*duur;if(V.empty()||V.back().time!=c){V.push_back(x);V.back().time=c;}else{auto&b=V.back();b.high=std::max(b.high,x.high);b.low=std::min(b.low,x.low);b.close=x.close;}};
 for(int m=121*12;m<130*12;m++){tm a{};a.tm_year=m/12;a.tm_mon=m%12;a.tm_mday=1;maand.open(map,timegm(&a));for(size_t i=0;i<maand.n;i++){const Tik&x=maand.p[i];const long u=x.t/1000;const double p=x.b*.001;erbij(B[2],{u+(zomer(u)?3:2)*3600L,p,p,p,p,1,(int)((x.a-x.b)/10),0},duur[2]);}}
 for(int k=0;k<2;k++)for(auto&x:B[2])erbij(B[k],x,duur[k]);
 for(int k=0;k<3;k++){FILE*f=fopen((uit+"/t"+"HMK"[k]+".bin").c_str(),"wb");for(auto&b:B[k]){const double r[6]={(double)b.time,b.open,b.high,b.low,b.close,(double)b.spread};fwrite(r,8,6,f);}fclose(f);printf("%c %zu candles, %s tot %s\n","HMK"[k],B[k].size(),TimeToString(B[k][0].time).c_str(),TimeToString(B[k].back().time).c_str());}return 0;}
// apart=1: fase 2 op een nieuwe rekening met hetzelfde beginsaldo, zoals FTMO het doet.
Uitslag challenge(long t,long eind,int tweede){Uitslag u=draai(t,eind,tweede);if(u.res!=3)return u;if(u.t>=eind){u.res=0;u.t=eind;return u;}
 soort=soort=='M'?'P':soort;beginFase=2;Uitslag w=draai(u.t,eind,0);beginFase=0;w.fase=2;w.n+=u.n;w.laag=std::min(u.laag,w.laag);w.dag=std::min(u.dag,w.dag);w.gat=std::max(u.gat,w.gat);w.diep=std::max(u.diep,w.diep);return w;}
// Boekhouding van de tactiek Eigen account op een verzonnen rekening: storten, opnemen, verliesgrens en opnieuw storten. Regel: naam;inleg;hoogste saldo;stand;inzetfactor
int boekhouding(){Robot R{};R.EigenRekening=5001;for(int m=0;m<2;m++)R.K[m].naam=bron[m].naam;sim=Sim();sim.saldo=0;sim.nu=1767571200;long id=1;
 auto geld=[&](double x){sim.nu+=86400;sim.saldo+=x;sim.D.push_back({0,0,DEAL_ENTRY_IN,DEAL_TYPE_BALANCE,sim.nu,0,0,0,x,0,0,0,'x'});};
 auto trade=[&](double x,int nr=0){sim.nu+=86400;sim.D.push_back({id,0,DEAL_ENTRY_IN,DEAL_TYPE_BUY,sim.nu,4000,3990,.01,0,0,0,R.Magic,'i'});sim.nu+=60;sim.saldo+=x;sim.D.push_back({id++,0,DEAL_ENTRY_OUT,DEAL_TYPE_SELL,sim.nu,4000,0,.01,x,0,0,R.Magic+nr,'r'});};
 auto toon=[&](const char*naam){R.Lees(sim.nu);printf("%s;%.2f;%.2f;%d;%.4f\n",naam,R.start,R.piek,R.stadium,R.Basis()/sim.saldo);};
 geld(4000);geld(6000);toon("gestort");trade(-500);toon("verlies");geld(10000);toon("bijgestort");trade(10000);toon("winst");geld(-14750);toon("half opgenomen");trade(-5700,9);toon("verliesgrens");geld(100);toon("te weinig bijgestort");geld(5000);toon("genoeg bijgestort");return 0;}
int main(int c,char**v){
 const string wat=v[1];if(wat=="tikcandles")return tikcandles(v[2],v[3]);if(wat=="boekhouding")return boekhouding();
 feenableexcept(FE_DIVBYZERO|FE_INVALID); // delen door nul zet een robot in MT5 stil, hier stopt het programma
 for(int i=wat=="starten"?4:c;i<c;i++){string s=v[i];auto p=s.find('=');o[s.substr(0,p)]=s.substr(p+1);}laad(v[2]);
 if(wat=="lijn"||wat=="keus"){Robot R{};sim.saldo=1;R.K[0].naam=bron[0].naam;R.K[1].naam=bron[1].naam;const long van=atol(v[3]),tot=atol(v[4]),stap=c>5?atol(v[5]):1;
  for(long d=van;d<tot;d+=stap){if(wat=="lijn"){const long t=d*86400;sim.nu=t+1;for(int m=0;m<2;m++){sim.ih[m]=zoek(bron[m].H,t);sim.im[m]=zoek(bron[m].M,t);}Arr<Robot::Markt>L;double a=0,b=0;R.Lang(L,2);const int s=R.Resultaatlijn(L,d,a,b);printf("%ld %d %.6f %.6f\n",d,s,a,b);}
   else{if(!R.Werkdag(d))continue;const long t=R.Server(d*86400+7200);sim.nu=t+1;sim.ih[0]=zoek(bron[0].H,t);sim.im[0]=zoek(bron[0].M,t);Arr<Robot::Markt>L;Arr<Robot::Keus>A;R.Lang(L,1);const int n=ArraySize(L[0].H)<1500||ArraySize(L[0].M)==0?0:R.Keuzes(L[0],A);const bool er=n>0&&A[n-1].d==d;printf("%ld %d %d %.4f %d\n",d,er?A[n-1].doe:0,er?A[n-1].kant:0,er?A[n-1].ver:0,n);}}
  return 0;}
 if(o["filter"]!="robot"&&o["filter"]!="goed"){FILE*x=fopen(o["filter"].c_str(),"r");if(!x){fprintf(stderr,"geen filterbestand\n");return 1;}long d;int s;while(fscanf(x,"%ld %d",&d,&s)==2)stand[d]=s;fclose(x);}
 if(o.count("keus")){FILE*x=fopen(o["keus"].c_str(),"r");if(!x){fprintf(stderr,"geen keusbestand\n");return 1;}long d;int e,k,n;double w;while(fscanf(x,"%ld %d %d %lf %d",&d,&e,&k,&w,&n)==5)keus[d]={getal("mee")>0?k:e,w};fclose(x);}
 if(o.count("nieuws")){FILE*x=fopen(o["nieuws"].c_str(),"r");if(!x){fprintf(stderr,"geen nieuwsbestand\n");return 1;}long t;while(fscanf(x,"%ld",&t)==1)nieuws.push_back(t);fclose(x);}
 const bool funded=o.count("funded")||o.count("prive");const int jaar=atoi(v[3]),Q=(int)getal("starts",183);auto dagnr=[](int j,int m,int d){tm a{};a.tm_year=j-1900;a.tm_mon=m-1;a.tm_mday=d;return(long)(timegm(&a)/86400);};const long D=(long)getal("dagen",90),a=dagnr(jaar,1,1),b=std::min(dagnr(jaar,12,31),dagnr(2026,12,1)-(funded&&jaar==2026?180:D));int n=0,ok=0,weg=0,elke=(int)getal("elke",1);double laag=0,dag=0;long trades=0;int dubbel=0,eersteKwijt=0;
 const double maat[2]={bron[0].maat,bron[1].maat},prijsNu[2]={getal("goudnu"),getal("btcnu")};
 for(int q=(int)getal("eerste",0);q<=(int)getal("laatste",Q-1);q+=elke){const long d=a+lround((double)(b-a)*q/(Q-1));const bool nog=getal("tweede")>0||getal("volg")>0;const int regel=getal("volg")>0?-1:(int)getal("tweede"),hoogstens=(int)getal("hoogstens",2);margeNee=margeVol=false;
  for(int m=0;m<2;m++)if(prijsNu[m]>0){const long i=zoek(bron[m].M,d*86400)-1;if(i>=0)bron[m].maat=maat[m]*prijsNu[m]/bron[m].M[i].close;}
  auto kies=[&](int k){nummer=k;soort=plan==""?'P':plan[std::min((size_t)k,plan.size())-1];};plan=o.count("plan")?o["plan"]:"";kies(1);int welke=1;
  Uitslag u=challenge(d*86400,(funded?std::min(d+D,dagnr(2026,12,1)):d+D)*86400,regel);
  for(int k=2;nog&&k<=hoogstens&&(u.res==2||u.res==-1);k++){const long t=u.t/86400*86400+(u.res==2&&getal("volg")==0?0:86400);dubbel++;eersteKwijt+=u.res==-1;if(t>=(d+D)*86400){u.res=0;break;}
   kies(k);welke=k;const Uitslag w=challenge(t,(d+D)*86400,k<hoogstens?regel:0),v=u;u=w;u.gat=std::max(v.gat,w.gat);u.diep=std::max(v.diep,w.diep);u.n+=v.n;u.laag=std::min(v.laag,w.laag);u.dag=std::min(v.dag,w.dag);}
  if(u.res==1&&o.count("daarna")){const auto oud=o;const long t=(u.t/86400+(long)getal("daarna",7))*86400,e=std::min(d+D,dagnr(2026,12,1))*86400;Uitslag w{0,0,t};fUit=fEind=0;for(auto x:{"echt","tweede","sprint"})o.erase(x);o["funded"]="5001";o["modus"]="2";o["hefg"]="50";o["hefb"]="3.33";o["hoogstens"]="1";kies(1);
   if(t<e)w=draai(t,e);
   o=oud;printf("H;%d;%d;%.1f;%d;%.1f;%.2f;%.2f;%d\n",jaar,q,(u.t-d*86400)/86400.,welke,std::max(0L,e-t)/86400.,fUit/getal("saldo",10000)*100,fEind,w.res==-1);}
  margeStarts+=margeNee;margeDruk+=margeVol;n++;ok+=u.res==1;weg+=u.res==-1;laag=std::min(laag,u.laag);dag=std::min(dag,u.dag);trades+=u.n;printf("S;%d;%d;%ld;%d;%d;%.2f;%d;%.2f;%.2f;%.1f;%d;%d\n",jaar,q,d,u.res,u.fase,(u.t-d*86400)/86400.,u.n,u.laag,u.dag,u.gat,u.diep,welke);if(o.count("prive")){printf("E;%d;%d;%ld;%.4f;%.2f;%.2f;%.2f;%.2f;%d;%d;%.4f;%.4f\nN;%d;%d",jaar,q,d,fEind/100+1,eVal,eValS,u.laag,eDag,u.res==-1,u.n,eSaldo/getal("saldo",10000),eIn/getal("saldo",10000),jaar,q);for(double x:eMaand)printf(";%.4f",x/getal("saldo",10000));printf("\n");}else if(funded)printf("F;%d;%d;%d;%.1f;%.2f;%.2f;%ld;%ld;%ld\n",jaar,q,u.res==-1,(u.t-d*86400)/86400.,fUit/getal("saldo",10000)*100,fEind,fNieuws,fPauze,fWeekend);}
 if(getal("hefg")>0)printf("M;%d;%.0f;%ld;%ld;%ld;%.0f;%ld\n",jaar,margeTop*100,margeKrap,margeStarts,margeDruk,margeLaag*100,margeDwang);
 printf("J;%d;%d;%d;%d;%.1f;%.2f;%.2f;%d;%d;%d;%ld;%ld\n",jaar,n,ok,weg,(double)trades/n,laag,dag,fouten,dubbel,eersteKwijt,adviezen,vulling);return fouten>0;}
