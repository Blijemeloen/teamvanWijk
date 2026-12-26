#property strict
#property version "1.41"
#property description "TVW-Plus van Team van Wijk: Challenge halen (demo of FTMO-challenge) en Funded houden (na het slagen), dezelfde twee tactieken als in het kantoor. En Eigen account, nu alleen op een demo."
#property description "Zet hem op een M15-grafiek van goud (XAUUSD). Zonder rekeningnummer kijkt hij alleen mee."
#include <Trade/Trade.mqh>

input long DemoRekening=0; // Nummer van je demorekening. Alleen daar handelt hij. 0 = alleen meekijken.
input long ChallengeRekening=0; // Nummer van je echte FTMO-challenge of verificatie. Tactiek Challenge halen: hij doet een fase en stopt dan. 0 = uit.
input long FundedRekening=0; // Na het slagen: nummer van je funded rekening bij FTMO, of van een demo om te oefenen. Tactiek Funded houden. 0 = uit.
input long EigenRekening=0; // Tactiek Eigen account: goud- en bitcointrend, stopt bij 10% verlies van je inleg. Nog niet met echt geld: nummer van een demo (niet van FTMO). 0 = uit.
input int BeginFase=1; // 1 = fase 1 (+10%), op een demo daarna vanzelf fase 2 (+5%). 2 = alleen fase 2 (verificatie).
input double StartSaldo=0; // Saldo aan het begin van die fase, of je inleg bij EigenRekening. 0 = het saldo vlak voor de eerste trade van deze robot.
input datetime TelVanaf=0; // Opnieuw beginnen op dezelfde demo: trades van voor dit moment (servertijd) tellen niet mee. 0 = alles telt.
input string GoudNaam=""; // Leeg = de grafiek waar hij op staat, of zelf zoeken naar XAUUSD
input string BitcoinNaam=""; // Leeg = zelf zoeken naar BTCUSD
input bool Meldingen=true; // Berichten naar de MT5-app op je telefoon, als meldingen in MT5 aan staan
input int NieuweNa=60; // Staat fase 1 zoveel dagen na de eerste trade nog onder de start, dan elke ochtend: tijd voor een nieuwe challenge. 0 = uit (bij je derde).
input bool RemInFase2=false; // false = Challenge halen, het snelst. true = rustiger (1.3 Plus): kies dat als je maar een challenge kunt kopen.
input ulong Magic=27120000;
// De drie onderdelen van 1.3 Plus: 0 goudtrend, 1 Azie (goud), 2 bitcointrend. Dit is de geteste tactiek, daarom geen instellingen.
const string NAAM[3]={"goudtrend","Azie","bitcointrend"};
const int UREN[3]={48,0,96},EENHEDEN[3]={4,1,3};
const double GEWICHT[3]={0.875,1.0,0.625}; // risico per trade in % van het saldo, voor rem en filter, daarna hoogstens 0,90
const double KLEINER=0.48,UITBUFFER=1.03; // tactiek 1.0 op de funded rekening: dezelfde drie, 0,42 / 0,48 / 0,30%
const double PRIVE[3]={0.875,0,0.9}; const string KWART="TVW-Plus kwartier"; // eigen account (ronde 144): zonder Azie, keer de inzetfactor van Basis(). KWART: het laatste kwartier met de controle op het open risico, zodat een herstart die niet overslaat
//+++ ZUIVER: rekenwerk zonder MT5. Tijden zijn servertijd (New York + 7 uur) in seconden, dagen en uren van het Azie-deel zijn UTC.
struct Kaars{long t;double o,h,l,c,s;}; // s = spread in prijs
struct Markt{Kaars H[],M[];}; // gesloten uur- en kwartiercandles
struct Dag{long d;int uur[24];double bereik,o,c,h,l,piekUur;bool ny;int piek;};
struct Keus{long d,t,klaar;int kant,doe;double ver,mee,tegen;}; // kant = richting van het signaal, doe = wat er gehandeld wordt, ver = stopafstand
struct Proef{int deel,d,n;long t;double in,sl,doel,u,r,top,vorig;}; // r = afstand tot de eerste stop, top en vorig = winst in r
struct Opdracht{bool aan;int d;double px,sl,doel;};
int Teken(const double x){return x>0?1:x<0?-1:0;}
int Weekdag(const long t){return (int)((t/86400+4)%7);} bool Werkdag(const long dag){return (dag+3)%7<5;}
long Dagen(int y,const int m,const int d){
  if(m<=2)y--;
  const long era=y/400,yoe=y-era*400,doy=(153*(m+(m>2?-3:9))+2)/5+d-1;
  return era*146097+yoe*365+yoe/4-yoe/100+doy-719468;}
int Jaar(const long t){int y=(int)(1970+t/31556952);if(Dagen(y+1,1,1)*86400<=t)y++;if(Dagen(y,1,1)*86400>t)y--;return y;}
long NdeZondag(const int y,const int m,const int n){const long e=Dagen(y,m,1)*86400;return e+((7-Weekdag(e))%7+7*(n-1))*86400;}
long LaatsteZondag(const int y,const int m){const long e=Dagen(y,m+1,1)*86400-86400;return e-Weekdag(e)*86400;}
int UurNewYork(const long utc){const int y=Jaar(utc);return utc>=NdeZondag(y,3,2)+7*3600&&utc<NdeZondag(y,11,1)+6*3600?-4:-5;}
int UurLonden(const long utc){const int y=Jaar(utc);return utc>=LaatsteZondag(y,3)+3600&&utc<LaatsteZondag(y,10)+3600?1:0;}
long Utc(const long server){return server-(UurNewYork(server-7200)+7)*3600;} long Server(const long utc){return utc+(UurNewYork(utc)+7)*3600;}
// Dagen waarop goud dicht is of eerder stopt, nagekeken in de koersen van 2018 tot en met 2026. nde = zoveelste weekdag w van de maand, vrij = feestdag in het weekend telt op vrijdag of maandag.
long Nde(const int y,const int m,const int w,const int n){const long e=Dagen(y,m,1);return e+(w-Weekdag(e*86400)+7)%7+7*(n-1);}
long Vrij(const int y,const int m,const int d){const long e=Dagen(y,m,d);const int w=Weekdag(e*86400);return w==6?e-1:w==0?e+1:e;}
long GoedeVrijdag(const int y){const int a=y%19,b=y/100,c=y%100,d=(19*a+b-b/4-(b-(b+8)/25+1)/3+15)%30,e=(32+2*(b%4)+2*(c/4)-d-c%4)%7,m=(a+11*d+22*e)/451,p=d+e-7*m+114;return Dagen(y,p/31,p%31+1)-2;}
bool GoudVrij(const long d){const int y=Jaar(d*86400);return !Werkdag(d)||d==GoedeVrijdag(y)||d==Vrij(y,12,25)||d==Dagen(y,1,1)||(d==Dagen(y,1,2)&&Vrij(y,1,1)==d);}
// Tot deze minuut van de serverdag mag goud op een funded rekening open staan: 0 = dichte dag, 19:00 = korte dag, 23:30 = morgen dicht, 1440 = gewone dag.
int GoudTot(const long d){const int y=Jaar(d*86400);if(GoudVrij(d))return 0;
  const bool kort=d==Nde(y,1,1,3)||d==Nde(y,2,1,3)||d==Nde(y,6,1,1)-7||d==Vrij(y,6,19)||d==Vrij(y,7,4)||d==Nde(y,9,1,1)||d==Nde(y,11,4,4)||d==Nde(y,11,4,4)+1||d==Dagen(y,12,24);
  return kort?1140:GoudVrij(d+1)?1410:1440;}
// Dollarnieuws waarbij FTMO op funded niets in goud toestaat, ook geen geraakte stop: rente, banen en loon, bbp, notulen en inflatie.
bool GrootNieuws(const string code){
  const string L[8]={"nonfarm-payrolls","unemployment-rate","average-hourly-earnings","consumer-price-index","gross-domestic-product","fed-interest-rate","fomc-minutes","fomc-statement"};
  bool ja=false;for(int i=0;i<8;i++)ja=ja||StringFind(code,L[i])>=0;return ja;}
// Terugval als de agenda niet te lezen is: de tijden waarop dat nieuws op zulke dagen kan komen, 8:30 en 14:00 in New York. Mist 6 van de 444 keer uit 2018 tot en met 2026.
bool Nieuwstijd(const long nu){
  const long d=nu/86400,s=nu%86400;const int y=Jaar(nu),w=Weekdag(nu);int m=12;while(Dagen(y,m,1)>d)m--;const int g=(int)(d-Dagen(y,m,1))+1;if(!Werkdag(d))return false;
  if(s>=55500&&s<55980)return g>=(m==2||m>10?19:25)||(g>9&&g<16)||(g<10&&w==5)||(m==7&&g<4);
  return s>=75300&&s<75780&&(w==3||m>10||(m==1&&g<9));}
// Dagen van FTMO lopen van middernacht tot middernacht in Praag (zelfde tijd als Nederland).
long PraagDag(const long server){const long u=Utc(server);return (u+(UurLonden(u)+1)*3600)/86400;}
long PraagNacht(const long dag){return Server(dag*86400-(UurLonden(dag*86400-7200)+1)*3600);}
int Vind(const Kaars &B[],const int n,const long t){int a=0,z=n;while(a<z){const int m=(a+z)/2;if(B[m].t<t)a=m+1;else z=m;}return a;} double Midden(double &x[]){ArraySort(x);const int n=ArraySize(x);return (x[n/2]+x[(n-1)/2])/2;}
// Na uurcandle i: hoogste punt van N uur, laagste punt van 24 uur en de gemiddelde uurbeweging over 48 uur (ATR48).
void Niveaus(const Kaars &H[],const int i,const int N,double &hoog,double &laag,double &atr){
  hoog=H[i].h;laag=H[i].l;atr=0; for(int j=i;j>i-N&&j>=0;j--)hoog=MathMax(hoog,H[j].h);
  for(int j=i;j>i-24&&j>=0;j--)laag=MathMin(laag,H[j].l);
  for(int j=i;j>i-48&&j>0;j--)atr+=(MathMax(H[j].h,H[j-1].c)-MathMin(H[j].l,H[j-1].c))/48;}
// Beheer van een Azie-trade na elke uurcandle: vanaf 13:00 UTC stop op de instap (1R) of de helft van de winst (2R). true = sluiten.
bool AzieUur(Proef &p,const Kaars &b){
  const long u=Utc(b.t)+3600;const int uur=(int)(u%86400/3600);const double R=(b.c-p.in)*p.d/p.r,twee=MathMin(R,p.vorig);
  double v=-1;p.n++;p.top=MathMax(p.top,R); if(uur>=13&&R>=1)v=R>=2?0.5*R:0;
  if(p.n>1&&twee>=2)v=MathMax(v,0.5*twee);
  p.vorig=R;
  if(v>=0&&(p.in+p.d*v*p.r-p.sl)*p.d>0)p.sl=p.in+p.d*v*p.r;
  return uur>=17||uur<1||(uur==8-UurNewYork(u/86400*86400+43200)&&p.top>=2&&R<=0.5*p.top);}
int Werkdagen(const Kaars &H[],Dag &D[]){ int n=0;
  for(int i=0;i<ArraySize(H);i++){
    const long u=Utc(H[i].t),d=u/86400;if(!Werkdag(d))continue;
    if(n==0||D[n-1].d!=d){ArrayResize(D,n+1,500);D[n].d=d;for(int q=0;q<24;q++)D[n].uur[q]=-1;n++;}
    D[n-1].uur[u%86400/3600]=i;}
  for(int k=0;k<n;k++){
    const long noen=D[k].d*86400+43200;const int s=12-UurNewYork(noen);double hoog=0,laag=DBL_MAX,groot=-1;int vol=0;
    D[k].bereik=0;D[k].piek=0;D[k].piekUur=-1;D[k].ny=true;D[k].h=0;D[k].l=DBL_MAX;D[k].o=0;D[k].c=0;
    for(int q=1;q<17;q++){
      const int i=D[k].uur[q];if(i<0)continue;
      vol++;hoog=MathMax(hoog,H[i].h);laag=MathMin(laag,H[i].l);
      if(q>=6&&H[i].h-H[i].l>groot){groot=H[i].h-H[i].l;D[k].piek=Teken(H[i].c-H[i].o);D[k].piekUur=q+UurLonden(noen);}}
    if(vol==16)D[k].bereik=hoog-laag;
    for(int q=s;q<s+4;q++){ // New York 12:00-16:00
      const int i=D[k].uur[q];if(i<0){D[k].ny=false;break;}
      if(q==s)D[k].o=H[i].o;
      D[k].c=H[i].c;D[k].h=MathMax(D[k].h,H[i].h);D[k].l=MathMin(D[k].l,H[i].l);}}
  return n;}
// Signaal van het Azie-deel op werkdag j, alleen met gegevens tot 02:00 UTC. false = geen signaal.
bool Signaal(const Markt &g,const Dag &D[],const int j,Keus &k){
  double x[],y[];int n=0,sterk=0,vorige=0,br=0;bool eens=true;const int m=ArraySize(g.M);
  if(D[j].uur[0]<0||D[j].uur[1]<0)return false;
  ArrayResize(x,20);for(int q=j-1;q>=0&&n<20&&D[j].d-D[q].d<=65;q--)if(D[q].bereik>0)x[n++]=D[q].bereik;
  if(n<20)return false;
  k.d=D[j].d;k.ver=MathMax(2.5,0.15*Midden(x));k.doe=0;
  const double slot=g.H[D[j].uur[1]].c;const long t=g.H[D[j].uur[0]].t;const int a=Vind(g.M,m,t);
  for(int q=j-5;q<j;q++){ // sterke middagen in New York van de vorige vijf werkdagen
    const double v=D[q].c-D[q].o;const int d=Teken(v);if(!D[q].ny||d==0)continue;
    if(MathAbs(v)/(D[q].h-D[q].l)>=0.5&&d*(slot-(D[q].h+D[q].l)/2)>0){if(sterk>0&&d!=vorige)eens=false;vorige=d;sterk++;}}
  const int una=sterk>=2&&eens?vorige:0; if(a+8>m)return false;
  for(int q=0;q<8;q++)if(g.M[a+q].t!=t+q*900)return false;
  double hoog=0,laag=DBL_MAX;for(int q=0;q<4;q++){hoog=MathMax(hoog,g.M[a+q].h);laag=MathMin(laag,g.M[a+q].l);}
  for(int q=4;q<7&&br==0;q++){br=g.M[a+q].c>hoog?1:g.M[a+q].c<laag?-1:0;k.t=t+(q+1)*900;}
  if(br==0){k.t=t+7200;k.kant=una!=0?0:Teken(g.M[a+7].c-g.M[a+6].o);}else k.kant=una!=0?una:br;
  if(k.kant==0)return false;
  int som=0;n=0;ArrayResize(x,10);ArrayResize(y,10); // drukste uur in Londen: laatste tien dagen tegen de tien ervoor
  for(int q=j-1;q>=0&&n<20&&D[j].d-D[q].d<=80;q--)if(D[q].piekUur>=0){if(n<10){x[n]=D[q].piekUur;som+=D[q].piek;}else y[n-10]=D[q].piekUur;n++;}
  if(n==20&&som!=0&&Midden(x)-Midden(y)<=-1)k.kant=Teken(som);
  return true;}
// Proefrit op kwartiercandles: stop, doel 8R, na 13:00 UTC en 1R stop op de instap, om 17:00 UTC klaar. Uitkomst in R.
double Rit(const Kaars &M[],const int k,const int d,const double ver,long &klaar){
  const double in=M[k].o+(d>0?0.2:0),s=d>0?0:0.2;double sl=in-d*ver,R=0;
  for(int j=k;j<ArraySize(M);j++){
    const long u=Utc(M[j].t);const int uur=(int)((u+900)%86400/3600);klaar=M[j].t;
    if(d*((d>0?M[j].l:M[j].h)+s-sl)<=0)return d*(sl-in)/ver;
    if(d*((d>0?M[j].h:M[j].l)+s-in)>=8*ver)return 8;
    R=d*(M[j].c-in)/ver;
    if(uur>=13&&R>=1&&d*(in-sl)>0)sl=in;
    if(uur>=17||M[j].t-M[k].t>72000)return R;}
  klaar=LONG_MAX;return R;}
// Alle signaaldagen. De laatste 120 afgelopen proefritten beslissen: mee met het signaal, ertegenin of niets (verschil van meer dan 2R).
int Keuzes(const Markt &g,Keus &A[]){
  Dag D[];const int n=Werkdagen(g.H,D),m=ArraySize(g.M);int z=0;
  for(int j=60;j<n;j++){
    Keus k;if(!Signaal(g,D,j,k))continue;
    const int i=Vind(g.M,m,k.t);
    if(i<m&&g.M[i].t==k.t){long a=0,b=0;k.mee=Rit(g.M,i,k.kant,k.ver,a);k.tegen=Rit(g.M,i,-k.kant,k.ver,b);k.klaar=MathMax(a,b);}
    else if(k.t==g.M[m-1].t+900){k.mee=0;k.tegen=0;k.klaar=LONG_MAX;} // het signaal van dit moment
    else continue;
    double v=0;int w=0;for(int q=z-1;q>=0&&w<120;q--)if(A[q].klaar<k.t){v+=A[q].mee-A[q].tegen;w++;}
    k.doe=w<60?0:v>2?k.kant:v<-2?-k.kant:0; ArrayResize(A,z+1,500);A[z++]=k;}
  return z;}
// Resultaatlijn: dezelfde drie onderdelen met vast risico over de hele geschiedenis. Gaf de lijn gisteren minstens het gemiddelde van 60 dagen, dan 1, anders 0.
// Te weinig geschiedenis = -1. stand en gemiddeld zijn voor het scherm.
int Resultaatlijn(const Markt &L[],const long dagNu,double &stand,double &gemiddeld){
  const double com[2]={0.000048,0.00008},rente[2]={0.0002,0.0006},risico[3]={0.007,0.008,0.005};
  Keus A[];Proef P[];Opdracht O[3];double lijn[],slot[2]={0,0},sp[2]={0,0},bal=100;int i[2]={0,0},h[2]={0,0},n=0,z=0,a=0;bool raak[2];long dag=-1;
  stand=0;gemiddeld=0; if(ArraySize(L[0].H)<5000||ArraySize(L[0].M)<20000||ArraySize(L[1].H)<2500||ArraySize(L[1].M)<9000)return -1;
  const int nA=Keuzes(L[0],A);for(int q=0;q<3;q++)O[q].aan=false;
  while(true){
    long t=LONG_MAX;for(int m=0;m<2;m++)if(i[m]<ArraySize(L[m].M))t=MathMin(t,L[m].M[i[m]].t);
    if(t==LONG_MAX||t/86400>=dagNu)break;
    if(t/86400!=dag){ // nieuwe dag: rente en de stand van de lijn
      double v=0;
      for(int k=0;k<n;k++){const int m=P[k].deel/2;bal-=P[k].u*slot[m]*(m==0&&P[k].d<0?0.00005:rente[m])*(double)(t/86400-dag+(m==0&&Weekdag(t)==4?2:0));v+=P[k].u*(slot[m]-P[k].in)*P[k].d;}
      dag=t/86400;ArrayResize(lijn,z+1,1000);lijn[z++]=MathMax(bal,bal+v);}
    for(int m=0;m<2;m++){
      raak[m]=i[m]<ArraySize(L[m].M)&&L[m].M[i[m]].t==t;if(!raak[m])continue;
      const Kaars b=L[m].M[i[m]];sp[m]=1.6*(m==0?MathMax(b.s,0.08):b.s);slot[m]=b.c;
      for(int q=2*m;q<2+m;q++){ if(!O[q].aan)continue;
        double px=q==1?b.o+(O[q].d>0?sp[m]:0):b.h+sp[m]>=O[q].px?MathMax(O[q].px,b.o+sp[m])*1.00006:0;
        if(px==0)continue;
        O[q].aan=false;const double r=O[q].d*(px-O[q].sl);if(r<=0)continue;
        ArrayResize(P,n+1,16);P[n].deel=q;P[n].d=O[q].d;P[n].n=0;P[n].t=t;P[n].in=px;P[n].sl=O[q].sl;P[n].doel=O[q].doel;P[n].u=bal*risico[q]/r;P[n].r=0;P[n].top=0;P[n].vorig=0;
        bal-=P[n].u*px*com[m];n++;}}
    for(int k=n-1;k>=0;k--){ // stops en doelen
      const int m=P[k].deel/2,d=P[k].d;if(!raak[m])continue;
      const Kaars b=L[m].M[i[m]];double x=0;
      if(d>0?b.l<=P[k].sl:b.h+sp[m]>=P[k].sl)x=d>0?MathMin(P[k].sl,b.o)*0.99994:MathMax(P[k].sl,b.o+sp[m])*1.00006;
      else if(P[k].doel>0&&P[k].t!=t&&(d>0?b.h>P[k].doel:b.l+sp[m]<P[k].doel))x=P[k].doel;
      if(x>0){bal+=P[k].u*(x-P[k].in)*d;P[k]=P[--n];}}
    double eq=bal,open=0; // plafond
    for(int k=0;k<n;k++){const int m=P[k].deel/2;const double px=slot[m]+(P[k].d<0?sp[m]:0);eq+=P[k].u*(px-P[k].in)*P[k].d;open+=P[k].u*MathMax(0,(px-P[k].sl)*P[k].d);}
    const double f=open>0?MathMax(0,eq*0.045/0.7/open):1;
    if(f<1)for(int k=0;k<n;k++){const int m=P[k].deel/2;const double px=slot[m]+(P[k].d<0?sp[m]:0);if((px-P[k].sl)*P[k].d>0)P[k].sl=px-(px-P[k].sl)*f;}
    for(int m=0;m<2;m++){ // uur vol: stops opschuiven en nieuwe instapniveaus
      if(!raak[m])continue;
      const long uur=t/3600*3600;i[m]++;if(i[m]<ArraySize(L[m].M)&&L[m].M[i[m]].t<uur+3600)continue;
      while(h[m]<ArraySize(L[m].H)&&L[m].H[h[m]].t<uur)h[m]++;
      if(h[m]>=ArraySize(L[m].H)||L[m].H[h[m]].t!=uur)continue;
      const Kaars b=L[m].H[h[m]];const int q=2*m;int aantal=0;double hoog=0,laag=0,atr=0,top=0;Niveaus(L[m].H,h[m],UREN[q],hoog,laag,atr);
      for(int k=n-1;k>=0;k--){
        if(P[k].deel/2!=m)continue;
        if(P[k].deel==q){P[k].sl=MathMax(P[k].sl,laag);aantal++;top=MathMax(top,P[k].in);continue;}
        if(P[k].r==0)P[k].r=MathAbs(P[k].in-P[k].sl);
        if(AzieUur(P[k],b)){bal+=P[k].u*(b.c+(P[k].d<0?sp[m]:0)-P[k].in)*P[k].d;P[k]=P[--n];}}
      O[q].aan=h[m]>=UREN[q]+5&&aantal<EENHEDEN[q];O[q].d=1;O[q].px=aantal>0?top+atr:hoog;O[q].sl=O[q].px-3*atr;O[q].doel=0;
      if(m==1)continue;
      const long u=Utc(b.t),d=u/86400;O[1].aan=false;while(a<nA&&A[a].d<d)a++;
      if(u%86400/3600==1&&a<nA&&A[a].d==d&&A[a].doe!=0){O[1].aan=true;O[1].d=A[a].doe;O[1].sl=b.c-A[a].doe*A[a].ver;O[1].doel=b.c+A[a].doe*8*A[a].ver;}}}
  if(z<61)return -1;
  for(int q=z-60;q<z;q++)gemiddeld+=lijn[q]/60;
  stand=lijn[z-1];return stand>=gemiddeld?1:0;}
//--- EINDE ZUIVER
const int LOOPT=0,WACHT=1,GEHAALD=2,KWIJT=3,VULT=4; // VULT = doel van de challenge binnen, nog geen 4 handelsdagen
struct Trade{long id;ulong ticket;int deel,d;long van,tot;double in,eerst,sl,doel,lots,uit,vast,net,week;bool open;}; // vast = geboekt resultaat, net = met de rente van een open trade erbij, week = zoveel dollar slechter dan de stop gesloten (EMPTY_VALUE = niet op de stop)
struct Live{string naam;Kaars H[];long uur;double hoog,laag,atr;};
Live K[2];Trade T[];
int fase=1,stadium=0,dagen=0,eigen=0,dicht=0,keusDoe=0,vorm=-1,boekingen=-1,fout[3]={0,0,0},mis=0;
double start=0,piek=0,vandaag=0,keusVer=0,filter=0.5;
long begin=0,leesDag=-1,wachtTot=0,filterDag=-1,filterMin=-1,wachtNu=0,keusDag=-1,kwartier=0,agendaTot=0,agendaPas=0,uitDag=-1,laatsteStand=0,postTijd=0,pauze[2]={0,0},gedaan[3]={0,0,0},handelsdag=-1,Vorig[],Cijfers[];
bool verloren=false,heel=false,compleet=false,vreemd=false; string waarom="?",vorigeStand="",filterTekst="",post=""; CTrade trade;
bool Proefdraaien(){return MQLInfoInteger(MQL_TESTER)!=0;} // Strategietester: niets is echt
bool Echt(){return ChallengeRekening>0;} bool Funded(){return FundedRekening>0;} // de stand voor een echte challenge bij FTMO, en die voor na het slagen: tactiek 1.0
bool Prive(){return EigenRekening>0;} bool ZonderDoel(){return Funded()||Prive();}
string Getal(const double x,const int n=2){return DoubleToString(x,n);}
void Meld(const string tekst){Print("TVW-Plus: ",tekst);if(Meldingen&&!Proefdraaien())post+=(post==""?"":" | ")+tekst;}
// Berichten gebundeld naar de telefoon: MT5 staat er hoogstens 10 per minuut toe, van hoogstens 255 tekens.
void Verstuur(const long nu){
  if(post==""||nu-postTijd<10)return;
  if(TerminalInfoInteger(TERMINAL_NOTIFICATIONS_ENABLED))SendNotification("TVW-Plus: "+StringSubstr(post,0,240));
  post=StringLen(post)>240?StringSubstr(post,240):"";postTijd=nu;}
// Staat de robot op twee grafieken, dan handelt er een. Die zet elke seconde de tijd en het nummer van zijn grafiek neer. Na 10 seconden stilte mag de ander.
bool Alleen(){
  const string s="TVW-Plus "+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN));const long t=(long)TimeLocal(),ik=1+ChartID()%998;const double x=GlobalVariableCheck(s)?GlobalVariableGet(s):0;
  if((long)MathRound((x-MathFloor(x))*1000)!=ik&&MathAbs(t-x)<10)return false;
  if(MathFloor(x)==t)return true;
  if(x==0)GlobalVariableTemp(s);
  return GlobalVariableSetOnCondition(s,(double)t+ik*0.001,x);}
// Waarom de robot niet mag handelen. Leeg = hij mag.
string Waarom(){
  if(AccountInfoInteger(ACCOUNT_MARGIN_MODE)!=ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)return "Deze rekening kan geen losse trades naast elkaar hebben (geen hedging).";
  if(Proefdraaien())return "";
  if(Echt()){
    if(StringFind(AccountInfoString(ACCOUNT_COMPANY)+" "+AccountInfoString(ACCOUNT_SERVER),"FTMO")<0)return "Dit is geen rekening van FTMO. Alleen daar mag de challenge-stand handelen.";
    if(ChallengeRekening!=AccountInfoInteger(ACCOUNT_LOGIN))return "Je bent ingelogd op een andere rekening dan bij ChallengeRekening staat.";
  }else if(Funded()){
    if(StringFind(AccountInfoString(ACCOUNT_COMPANY)+" "+AccountInfoString(ACCOUNT_SERVER),"FTMO")<0&&AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO)return "Dit is geen rekening van FTMO en geen demo. Daar mag de funded-stand niet handelen.";
    if(FundedRekening!=AccountInfoInteger(ACCOUNT_LOGIN))return "Je bent ingelogd op een andere rekening dan bij FundedRekening staat.";
  }else if(Prive()){
    if(AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO)return "Dit is geen demorekening. De tactiek Eigen account handelt nog niet met echt geld.";
    if(StringFind(AccountInfoString(ACCOUNT_COMPANY)+" "+AccountInfoString(ACCOUNT_SERVER),"FTMO")>=0)return "Dit is een rekening van FTMO. Daar neemt de tactiek Eigen account te veel risico.";
    if(EigenRekening!=AccountInfoInteger(ACCOUNT_LOGIN))return "Je bent ingelogd op een andere rekening dan bij EigenRekening staat.";
  }else if(DemoRekening==0)return "Alleen meekijken: vul bij DemoRekening het nummer van je demo in om te handelen.";
  else if(AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO)return "Dit is geen demorekening. Deze robot handelt nooit met echt geld.";
  else if(DemoRekening!=AccountInfoInteger(ACCOUNT_LOGIN))return "Je bent ingelogd op een andere rekening dan bij DemoRekening staat.";
  if(!TerminalInfoInteger(TERMINAL_CONNECTED))return "MT5 heeft geen verbinding met de broker.";
  if(!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED)||!MQLInfoInteger(MQL_TRADE_ALLOWED)||!AccountInfoInteger(ACCOUNT_TRADE_ALLOWED)||!AccountInfoInteger(ACCOUNT_TRADE_EXPERT))return "Algo Trading staat uit in MT5.";
  const long anders=(long)MathRound((double)((long)TimeTradeServer()-Server((long)TimeGMT()))/900.0);
  return anders!=0?"De servertijd van deze broker wijkt "+Getal((double)anders/4)+" uur af van New York + 7. Daar is de tactiek niet op getest.":Alleen()?"":"TVW-Plus staat al op een andere grafiek. Alleen die ene handelt.";}
bool Vers(const int m,MqlTick &q){return SymbolInfoTick(K[m].naam,q)&&q.bid>0&&q.ask>=q.bid&&(long)TimeTradeServer()-(long)q.time<120;}
int Haal(const string naam,const ENUM_TIMEFRAMES tf,const int aantal,Kaars &B[]){MqlRates r[];const int n=CopyRates(naam,tf,1,aantal,r);const double punt=SymbolInfoDouble(naam,SYMBOL_POINT); ArrayResize(B,MathMax(0,n));
  for(int i=0;i<n;i++){B[i].t=(long)r[i].time;B[i].o=r[i].open;B[i].h=r[i].high;B[i].l=r[i].low;B[i].c=r[i].close;B[i].s=r[i].spread*punt;}
  return n;}
// Agenda van MT5: elk uur het grote dollarnieuws van de komende week. Lukt het lezen een paar dagen niet, dan gelden vaste tijden.
void Agenda(const long nu){if(!Funded()||nu<agendaPas)return;
  MqlCalendarValue w[];MqlCalendarEvent e;const int n=CalendarValueHistory(w,(datetime)(nu-600),(datetime)(nu+7*86400),"US");agendaPas=nu+(n>=5?3600:60);if(n<5)return;
  int z=0;ArrayResize(Cijfers,0,32);for(int i=0;i<n;i++)if(!CalendarEventById(w[i].event_id,e)||GrootNieuws(e.event_code)){ArrayResize(Cijfers,z+1,32);Cijfers[z++]=(long)w[i].time;}
  agendaTot=nu+5*86400;}
// Funded: moet deze markt nu dicht zijn? Leeg = nee. Weekend en feestdagen, en goud van 5 minuten voor tot 3 minuten na groot dollarnieuws.
string MoetDicht(const int m,const long nu){
  const long d=nu/86400,s=nu%86400;const int w=Weekdag(nu);if(!Funded())return "";
  if(m==1)return w==0||w==6||(w==5&&s>=84600)?"weekend":"";
  if(s>=60*GoudTot(d))return w==0||w>=5?"weekend":"feestdag";
  if(nu>=agendaTot)return Nieuwstijd(nu)?"kans op dollarnieuws":"";
  for(int i=0;i<ArraySize(Cijfers);i++)if(nu>=Cijfers[i]-300&&nu<Cijfers[i]+180)return "dollarnieuws";
  return "";}
// Elk nieuw uur per markt de gesloten uurcandles en de niveaus.
bool Koersen(){
  for(int m=0;m<2;m++){
    const long uur=(long)iTime(K[m].naam,PERIOD_H1,0);if(uur<=0)return false;
    if(uur==K[m].uur)continue;
    const int n=Haal(K[m].naam,PERIOD_H1,150,K[m].H);if(n<102||K[m].H[n-1].t>=uur)return false;
    Niveaus(K[m].H,n-1,UREN[2*m],K[m].hoog,K[m].laag,K[m].atr);K[m].uur=uur;for(int q=2*m;q<2+m;q++)fout[q]=0;}
  return true;}
double Netto(const ulong q){return HistoryDealGetInteger(q,DEAL_TYPE)==DEAL_TYPE_CREDIT?0:HistoryDealGetDouble(q,DEAL_PROFIT)+HistoryDealGetDouble(q,DEAL_SWAP)+HistoryDealGetDouble(q,DEAL_COMMISSION)+HistoryDealGetDouble(q,DEAL_FEE);}
int Welke(const long id){for(int i=ArraySize(T)-1;i>=0;i--)if(T[i].id==id)return i;return -1;}
double Doel(){return ZonderDoel()?DBL_MAX:start*(fase==2?1.05:1.10);} // funded en eigen account hebben geen winstdoel
// Alles komt uit de rekening zelf: eigen trades, fase, startsaldo, handelsdagen en dagresultaat. Daarom is er na een herstart niets kwijt.
bool Geschiedenis(const int n,const long nu){
  const double saldo=AccountInfoDouble(ACCOUNT_BALANCE);double loopt=saldo,lots=0;long dag=-1;handelsdag=-1;
  for(int i=0;i<n;i++)loopt-=Netto(HistoryDealGetTicket(i)); // saldo voor de eerste boeking: 0 als MT5 de hele geschiedenis heeft
  const bool klopt=MathAbs(loopt)<1;heel=klopt||nu-begin>600; // na een uitbetaling kan het saldo al lager zijn terwijl de boeking nog niet binnen is
  fase=BeginFase;start=piek=StartSaldo;stadium=LOOPT;dagen=0;vandaag=0;verloren=false;ArrayResize(T,0,400);
  for(int i=0;i<n;i++){
    const ulong q=HistoryDealGetTicket(i);if(q==0)return false;
    const long t=HistoryDealGetInteger(q,DEAL_TIME),id=HistoryDealGetInteger(q,DEAL_POSITION_ID),nummer=HistoryDealGetInteger(q,DEAL_MAGIC)-(long)Magic,soort=HistoryDealGetInteger(q,DEAL_TYPE),pd=PraagDag(t);
    const bool in=HistoryDealGetInteger(q,DEAL_ENTRY)==DEAL_ENTRY_IN,handel=soort==DEAL_TYPE_BUY||soort==DEAL_TYPE_SELL;const double geld=Netto(q),vol=HistoryDealGetDouble(q,DEAL_VOLUME);
    int k=handel&&!in?Welke(id):-1;
    if(handel&&in&&nummer>=0&&nummer<3&&t>=(long)TelVanaf){
      if(stadium==WACHT&&t>=wachtTot){fase=2;start=loopt;stadium=LOOPT;dagen=0;}
      if(start<=0)start=loopt;
      if(pd!=handelsdag){handelsdag=pd;dagen++;}
      k=Nieuw(id,(int)nummer,soort==DEAL_TYPE_BUY?1:-1,t,HistoryDealGetDouble(q,DEAL_SL));T[k].in=HistoryDealGetDouble(q,DEAL_PRICE);}
    if(soort==DEAL_TYPE_BALANCE&&(Echt()||Funded())&&start<=0)start=geld; // challenge: FTMO rekent vanaf het beginsaldo, ook als je eerst zelf handelde
    if(soort==DEAL_TYPE_BALANCE&&Prive()&&ArraySize(T)>0){ // storten telt bij de inleg en het hoogste saldo, opnemen verkleint ze in verhouding: de inzetfactor blijft dan gelijk
      const double deel=geld<0&&loopt>0?MathMax(0,1+geld/loopt):1,bij=MathMax(0,geld);start=start*deel+bij;piek=piek*deel+bij;if(bij>0){stadium=LOOPT;verloren=false;}
    }else if(soort==DEAL_TYPE_BALANCE&&stadium==LOOPT&&ArraySize(T)>0){if(Funded())uitDag=pd;else start+=geld;} // funded: uitbetalen verandert de grens niet. Anders storten of opnemen tijdens een fase: start, doel en grens schuiven mee
    loopt+=geld;if(ArraySize(T)>0)piek=MathMax(piek,MathMax(loopt,start));
    if(handel&&t>=(long)TelVanaf){if(pd!=dag){dag=pd;vandaag=0;}vandaag+=geld;}
    if(k<0)continue;
    T[k].vast+=geld;if(in){T[k].lots+=vol;lots+=vol;}else{T[k].uit+=vol;lots-=vol;T[k].tot=t;const double sl=HistoryDealGetDouble(q,DEAL_SL);if(sl>0&&HistoryDealGetInteger(q,DEAL_REASON)==DEAL_REASON_SL)T[k].week=(sl-HistoryDealGetDouble(q,DEAL_PRICE))*T[k].d;}
    if(stadium!=LOOPT&&stadium!=VULT)continue;
    if(nummer==9||(loopt<=start*0.9&&(klopt||!ZonderDoel()))||(!Prive()&&vandaag<=-start*0.05))verloren=true;
    if(lots>1e-9)continue;
    if(verloren)stadium=KWIJT;
    else if(Echt())stadium=loopt<Doel()+0.01?LOOPT:dagen<4?VULT:GEHAALD; // een fase, dan klaar
    else if(loopt>=Doel()-0.005){stadium=fase==2?GEHAALD:WACHT;wachtTot=PraagNacht(PraagDag(t+(long)(MathMax(0,4-dagen)*1.4*86400))+3);} // 2 hele dagen, en langer bij minder dan 4 handelsdagen
  }
  if(stadium==WACHT&&nu>=wachtTot){fase=2;start=saldo;stadium=LOOPT;dagen=0;}
  if(start<=0)start=saldo;
  if(PraagDag(nu)!=dag)vandaag=0;
  return start>0; // nog geen saldo binnen: wachten
}
int Nieuw(const long id,const int deel,const int d,const long van,const double stop){
  const int k=ArraySize(T);ArrayResize(T,k+1,400);T[k].id=id;T[k].ticket=0;T[k].deel=deel;T[k].d=d;T[k].van=van;T[k].tot=0;T[k].in=0;T[k].eerst=stop;
  T[k].sl=0;T[k].doel=0;T[k].lots=0;T[k].uit=0;T[k].vast=0;T[k].net=0;T[k].week=EMPTY_VALUE;T[k].open=false;return k;}
// De geschiedenis alleen opnieuw als er een boeking of een nieuwe dag bij komt, de open trades elke keer.
bool Lees(const long nu){
  if(!HistorySelect(0,(datetime)(nu+86400)))return false;
  const int n=HistoryDealsTotal();
  if(n!=boekingen||PraagDag(nu)!=leesDag||stadium==WACHT||!compleet){boekingen=-1;if(!Geschiedenis(n,nu))return false;boekingen=n;leesDag=PraagDag(nu);}
  eigen=0;compleet=heel;vreemd=OrdersTotal()>0;for(int i=0;i<ArraySize(T);i++){T[i].open=false;T[i].net=T[i].vast;}
  for(int i=0;i<PositionsTotal();i++){
    const ulong q=PositionGetTicket(i);if(q==0)return false;
    const long nummer=PositionGetInteger(POSITION_MAGIC)-(long)Magic,van=PositionGetInteger(POSITION_TIME),id=PositionGetInteger(POSITION_IDENTIFIER);int k=Welke(id);
    if(nummer<0||nummer>2||(k<0&&van<(long)TelVanaf)){vreemd=true;continue;}
    if(k<0){k=Nieuw(id,(int)nummer,PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY?1:-1,van,PositionGetDouble(POSITION_SL));compleet=false;} // net geopend, nog niet in de geschiedenis
    T[k].ticket=q;T[k].open=true;T[k].in=PositionGetDouble(POSITION_PRICE_OPEN);T[k].sl=PositionGetDouble(POSITION_SL);T[k].doel=PositionGetDouble(POSITION_TP);T[k].lots=PositionGetDouble(POSITION_VOLUME);
    T[k].net+=PositionGetDouble(POSITION_SWAP);eigen++;}
  for(int i=0;i<ArraySize(T);i++)if(!T[i].open&&T[i].uit<T[i].lots-1e-9)compleet=false; // net gesloten, nog niet in de geschiedenis
  if(stadium==LOOPT&&eigen==0&&compleet&&AccountInfoDouble(ACCOUNT_BALANCE)<=start*0.9)stadium=KWIJT;
  return true;}
// Eigen account: de inzet volgt de ruimte boven de vloer, het hoogste van 90% van je inleg en 70% van het hoogste saldo. 10% ruimte = gewoon risico, meer ruimte = hoogstens 3 keer zoveel, op de vloer = niets.
double Vloer(){return MathMax(0.9*start,0.7*MathMax(piek,AccountInfoDouble(ACCOUNT_BALANCE)));}
double Basis(){
  const double s=AccountInfoDouble(ACCOUNT_BALANCE),b=MathMin(s,AccountInfoDouble(ACCOUNT_EQUITY));if(!Prive())return s;
  return b>0?s*MathMax(0,MathMin(3,(b-Vloer())/(0.1*b))):0;}
double Rem(){if(Prive()||(fase==2&&!RemInFase2&&!Funded()))return 1;const double b=AccountInfoDouble(ACCOUNT_BALANCE)/start*100;return b<94?0.1:b<96?0.25:b<98?0.4:b<99.5?0.7:1;}
double Waarde(const int m,const int d,const double lots,const double van,const double naar){
  double w=0;return OrderCalcProfit(d>0?ORDER_TYPE_BUY:ORDER_TYPE_SELL,K[m].naam,lots,van,naar,w)?w:EMPTY_VALUE;}
// Resultaat van het lopende idee (zelfde markt en richting, hoogstens een uur ertussen) als alles wat open staat nu op zijn stop sluit.
double Idee(const int m,const int d,const long nu){
  double som=0;long tot=0;bool open=false;
  for(int i=0;i<ArraySize(T);i++){ if(T[i].deel/2!=m||T[i].d!=d)continue;
    if(!open&&tot+3600<=T[i].van)som=0;
    som+=T[i].net;
    if(T[i].open){const double w=T[i].sl>0?Waarde(m,d,T[i].lots,T[i].in,T[i].sl):EMPTY_VALUE;if(w==EMPTY_VALUE)return -start;som+=w;open=true;}else tot=MathMax(tot,T[i].tot);}
  return open||tot+3600>nu?som:0;}
void Klaarzetten(const int nummer,const int m){ const string s=K[m].naam;const double punt=SymbolInfoDouble(s,SYMBOL_POINT);
  trade.SetExpertMagicNumber(Magic+nummer);trade.SetTypeFillingBySymbol(s);trade.SetDeviationInPoints(punt>0?(ulong)MathRound(0.0005*SymbolInfoDouble(s,SYMBOL_BID)/punt):0);}
bool Gelukt(const bool verstuurd,const string wat){
  const uint code=trade.ResultRetcode();if(verstuurd&&(code==TRADE_RETCODE_DONE||code==TRADE_RETCODE_DONE_PARTIAL||code==TRADE_RETCODE_PLACED)){mis=0;return true;}
  mis++;Print("TVW-Plus: ",wat," niet gelukt: ",code," ",trade.ResultRetcodeDescription());return false;}
int Straks(){return mis>10?60:5;} // blijft het misgaan, dan hoogstens een poging per minuut: FTMO wil niet te veel opdrachten
void Sluit(const int i,const int nummer,const string reden){
  const int m=T[i].deel/2;const long nu=(long)TimeTradeServer();MqlTick q;if(nu<pauze[m]||!Vers(m,q))return;
  Klaarzetten(nummer,m);
  if(Gelukt(trade.PositionClose(T[i].ticket),NAAM[T[i].deel]+" sluiten"))Print("TVW-Plus: ",NAAM[T[i].deel]," gesloten, ",reden);else pauze[m]=nu+Straks();}
// Stop alleen strakker zetten. Staat de koers er al voorbij, dan gaat de trade dicht.
void Schuif(const int i,double sl,const string reden){
  const int m=T[i].deel/2,d=T[i].d;const string s=K[m].naam;const long nu=(long)TimeTradeServer();MqlTick q;
  const double tick=SymbolInfoDouble(s,SYMBOL_TRADE_TICK_SIZE);if(tick<=0||nu<pauze[m])return;
  sl=NormalizeDouble(MathRound(sl/tick)*tick,(int)SymbolInfoInteger(s,SYMBOL_DIGITS));
  if((T[i].sl>0&&(sl-T[i].sl)*d<tick/2)||!Vers(m,q))return;
  const double ver=((d>0?q.bid:q.ask)-sl)*d;
  if(ver<=0){Sluit(i,T[i].deel,"de koers staat al voorbij de nieuwe stop");return;}
  if(ver<=SymbolInfoInteger(s,SYMBOL_TRADE_STOPS_LEVEL)*SymbolInfoDouble(s,SYMBOL_POINT))return;
  Klaarzetten(T[i].deel,m);
  if(Gelukt(trade.PositionModify(T[i].ticket,sl,T[i].doel),"stop van "+NAAM[T[i].deel]+" verzetten")){Print("TVW-Plus: stop van ",NAAM[T[i].deel]," naar ",sl," (",reden,")");T[i].sl=sl;}else pauze[m]=nu+Straks();}
// Alles wat nog tot de stops open staat, samen hoogstens 4,5% van het vermogen. Daarboven gaan alle stops evenveel strakker.
void Plafond(){
  double open=0,px[];ArrayResize(px,ArraySize(T));
  for(int i=0;i<ArraySize(T);i++){
    MqlTick q;px[i]=0;if(!T[i].open||T[i].sl<=0||!SymbolInfoTick(K[T[i].deel/2].naam,q))continue;
    const double p=T[i].d>0?q.bid:q.ask;if((p-T[i].sl)*T[i].d<=0)continue;
    const double w=Waarde(T[i].deel/2,T[i].d,T[i].lots,T[i].sl,p);if(w==EMPTY_VALUE)return;
    px[i]=p;open+=w;}
  const double top=0.045*(Prive()?Basis():AccountInfoDouble(ACCOUNT_EQUITY))*(Funded()?Rem():1);
  if(open>top)for(int i=0;i<ArraySize(T);i++)if(px[i]>0)Schuif(i,px[i]-(px[i]-T[i].sl)*top/open,"plafond op het open risico");}
// Na elk vol uur: trend naar het laagste punt van 24 uur, Azie volgens AzieUur. Trades van dit uur blijven nog staan.
void Beheer(){
  for(int i=0;i<ArraySize(T);i++){
    const int m=T[i].deel/2,n=ArraySize(K[m].H);if(!T[i].open||T[i].van>=K[m].uur)continue;
    if(T[i].deel!=1){Schuif(i,K[m].laag,"laagste punt van 24 uur");continue;}
    Proef p;p.deel=1;p.d=T[i].d;p.n=0;p.t=T[i].van;p.in=T[i].in;p.sl=T[i].eerst;p.doel=0;p.u=0;p.top=0;p.vorig=0;p.r=MathAbs(T[i].in-T[i].eerst);bool uit=p.r<=0||T[i].eerst<=0;
    for(int j=0;j<n&&!uit;j++)if(K[m].H[j].t+3600>T[i].van)uit=AzieUur(p,K[m].H[j]);
    if(uit)Sluit(i,1,"einde van de Azie-trade");else if(p.sl!=T[i].eerst)Schuif(i,p.sl,"winst vastzetten");
  }}
void Open(const int deel,const int d,const MqlTick &q,double stop,double doel,const string wat,const long nu){
  const int m=deel/2;const string s=K[m].naam;const double prijs=d>0?q.ask:q.bid,ver=(prijs-stop)*d,saldo=Basis();
  const double tick=SymbolInfoDouble(s,SYMBOL_TRADE_TICK_SIZE),stap=SymbolInfoDouble(s,SYMBOL_VOLUME_STEP);const int cijfers=(int)SymbolInfoInteger(s,SYMBOL_DIGITS);
  if(MoetDicht(m,nu)!=""||nu<pauze[m]||fout[deel]>=3||tick<=0||stap<=0||ver<=0||q.ask-q.bid>0.15*ver)return; // spread hoogstens 15% van de stopafstand
  stop=NormalizeDouble(MathRound(stop/tick)*tick,cijfers);doel=NormalizeDouble(MathRound(doel/tick)*tick,cijfers);
  // Risico: gewicht x rem x filter, hoogstens 0,90%, en per idee samen hoogstens 2% van het startsaldo. Blijft er minder dan een kwart over, dan geen trade.
  const double per=-Waarde(m,d,stap,prijs,stop),ruimte=(Prive()?saldo:start)*0.02+Idee(m,d,nu),wens=MathMin(0.9,(Prive()?PRIVE[deel]:GEWICHT[deel])*Rem()*filter*(Funded()?KLEINER:1))/100*saldo;
  if(per<=0||ruimte<wens*0.25)return;
  const double wil=MathMin(wens,ruimte),top=MathMin(0.009*saldo,ruimte);double n=MathMin(MathFloor(wil/per+0.5),MathFloor(top/per+1e-9));
  if(n<1&&per<=top&&wil>=(ZonderDoel()?0.5:0.25)*per)n=1;
  const double lots=NormalizeDouble(MathMin(n*stap,SymbolInfoDouble(s,SYMBOL_VOLUME_MAX)),8);if(n<1||lots<SymbolInfoDouble(s,SYMBOL_VOLUME_MIN)-1e-9)return;
  const string tekst=wat+": "+(d>0?"koop ":"verkoop ")+Getal(lots)+" "+s+" op "+Getal(prijs,cijfers)+", stop "+Getal(stop,cijfers)+", risico "+Getal(lots/stap*per/AccountInfoDouble(ACCOUNT_BALANCE)*100)+"%";
  if(waarom!=""){Print("TVW-Plus (alleen meekijken): ",tekst);gedaan[deel]=K[m].uur;return;}
  double marge=0;if(Prive()&&OrderCalcMargin(d>0?ORDER_TYPE_BUY:ORDER_TYPE_SELL,s,lots,prijs,marge)&&marge>AccountInfoDouble(ACCOUNT_MARGIN_FREE)){ // past niet bij de hefboom van deze broker: niet versturen
    mis++;fout[deel]++;pauze[m]=nu+Straks();Print("TVW-Plus: te weinig vrije marge voor ",tekst);return;}
  Klaarzetten(deel,m);
  if(Gelukt(d>0?trade.Buy(lots,s,prijs,stop,doel,"TVW+ "+wat):trade.Sell(lots,s,prijs,stop,doel,"TVW+ "+wat),tekst)){gedaan[deel]=K[m].uur;pauze[m]=nu+2;Meld(tekst);Lees(nu);}else{fout[deel]++;pauze[m]=nu+Straks();}}
// Goudtrend en bitcointrend: koop als de koers het hoogste punt van N uur raakt, en bij elke ATR48 boven de hoogste instap een eenheid erbij.
// Zoals getest: het niveau ligt een uur vast, hoogstens een koop per uur, en geen koop in het uur waarin de laatste trade dichtging.
void Trend(const int deel,const long nu){
  const int m=deel/2;int n=0,open=0;double hoogste=0;MqlTick q;if(gedaan[deel]>=K[m].uur||nu-K[m].uur>=3600||!Vers(m,q))return;
  for(int i=0;i<ArraySize(T);i++){ if(T[i].deel!=deel)continue;
    if(T[i].van>=K[m].uur)return;
    if(T[i].open||T[i].tot>=K[m].uur){n++;hoogste=MathMax(hoogste,T[i].in);if(T[i].open)open++;}}
  const double niveau=n>0?hoogste+K[m].atr:K[m].hoog;
  if(n>=EENHEDEN[deel]||(n>0&&open==0)||q.ask<niveau)return;
  Open(deel,1,q,niveau-3*K[m].atr,0,NAAM[deel]+" "+IntegerToString(n+1)+" van "+IntegerToString(EENHEDEN[deel]),nu);}
// Challenge: het doel is binnen maar FTMO wil 4 dagen met een nieuwe trade. Op elke volgende dag een minuut lang de kleinste trade in goud, met een stop op 0,02% van de start.
void Vul(const long nu){
  const string s=K[0].naam;MqlTick q;const long uur=Utc(nu)%86400/3600;
  for(int i=0;i<ArraySize(T);i++)if(T[i].open&&nu-T[i].van>=60)Sluit(i,8,"handelsdag gemaakt");
  if(waarom!=""||eigen>0||PraagDag(nu)==handelsdag||uur<8||uur>=16||nu<pauze[0]||!Vers(0,q))return;
  const double lots=SymbolInfoDouble(s,SYMBOL_VOLUME_MIN),per=-Waarde(0,1,lots,q.ask,q.ask-1),ver=per>0?0.0002*start/per:0;if(q.ask-q.bid>0.5*ver)return;
  Klaarzetten(1,0);
  if(Gelukt(trade.Buy(lots,s,q.ask,NormalizeDouble(q.ask-ver,(int)SymbolInfoInteger(s,SYMBOL_DIGITS)),0,"TVW+ handelsdag"),"kleine trade voor een handelsdag")){pauze[0]=nu+2;Meld("kleine trade voor handelsdag "+IntegerToString(dagen+1)+" van 4");Lees(nu);}else pauze[0]=nu+60;}
// Lange geschiedenis: 7000 uur- en 28000 kwartiercandles van goud, 3000 en 12000 van bitcoin.
void Lang(Markt &L[],const int markten){ ArrayResize(L,2);
  for(int m=0;m<markten;m++){Haal(K[m].naam,PERIOD_H1,m==0?7000:3000,L[m].H);Haal(K[m].naam,PERIOD_M15,m==0?28000:12000,L[m].M);}}
// Azie: op werkdagen tussen 02:00 en 02:15 UTC een trade in goud, mee met het signaal van de nacht of ertegenin.
void Azie(const long nu){
  const long u=Utc(nu),d=u/86400,minuut=u%86400/60;MqlTick q;
  if(!Werkdag(d)||minuut<120||minuut>=135||K[0].uur!=Server(d*86400+7200)||gedaan[1]>=K[0].uur||!Vers(0,q))return;
  if(keusDag!=d){
    Markt L[];Keus A[];if(nu<pauze[0])return;
    Lang(L,1);const int m=ArraySize(L[0].M);
    if(ArraySize(L[0].H)<1500||m==0||L[0].M[m-1].t!=K[0].uur-900){pauze[0]=nu+5;return;} // MT5 haalt de geschiedenis nog op
    const int n=Keuzes(L[0],A);keusDag=d;keusDoe=n>0&&A[n-1].d==d?A[n-1].doe:0;keusVer=n>0?A[n-1].ver:0;
    Print("TVW-Plus: Azie vandaag ",keusDoe>0?"kopen":keusDoe<0?"verkopen":"niets",", ",n," signaaldagen bekeken");}
  for(int i=0;i<ArraySize(T);i++)if(T[i].deel==1&&(T[i].open||T[i].van>=K[0].uur))return;
  if(keusDoe!=0)Open(1,keusDoe,q,q.bid-keusDoe*keusVer,q.bid+8*keusDoe*keusVer,"Azie",nu);}
void Filter(const long nu){
  Markt L[];double stand=0,gemiddeld=0;Lang(L,2);vorm=Resultaatlijn(L,nu/86400,stand,gemiddeld);filter=vorm==1?1:0.5;filterDag=nu/86400;filterMin=nu/60;
  const string tekst="filter x"+Getal(filter,1)+(vorm<0?", nog te weinig geschiedenis van goud en bitcoin (hij probeert het elke minuut opnieuw)":", resultaatlijn "+Getal(stand)+" tegen gemiddeld "+Getal(gemiddeld));
  if(tekst!=filterTekst){filterTekst=tekst;Print("TVW-Plus: ",tekst);}}
string Stand(){const double saldo=AccountInfoDouble(ACCOUNT_BALANCE);
  if(Prive())return stadium==KWIJT?"De grens van 10% van je inleg ("+Getal(start)+") is geraakt. De robot opent niets meer, tot je geld bijstort.":"Eigen account, inleg "+Getal(start)+", grens "+Getal(start*0.9);
  if(Funded())return stadium==KWIJT?"De funded rekening is verloren (begonnen met "+Getal(start)+"). De robot opent niets meer.":"Funded houden, begonnen met "+Getal(start)+", grens "+Getal(start*0.9);
  if(Echt()&&stadium==VULT)return "Doel van fase "+IntegerToString(fase)+" binnen, saldo "+Getal(saldo)+". Nu nog "+IntegerToString(4-dagen)+" handelsdagen: elke dag een heel kleine trade.";
  if(Echt()&&stadium==GEHAALD)return "FASE "+IntegerToString(fase)+" GEHAALD, saldo "+Getal(saldo)+". De robot opent hier niets meer. "+(fase==1?"Krijg je de rekening voor fase 2, zet hem daar neer met BeginFase 2.":"Krijg je de funded rekening, zet hem daar neer met FundedRekening.");
  return stadium==GEHAALD?"Gehaald! Het doel van fase 2 is binnen. De robot opent niets meer.":
    stadium==KWIJT?"De challenge is verloren (begonnen met "+Getal(start)+"). De robot opent niets meer."+(Echt()?"":" Opnieuw beginnen kan met TelVanaf."):
    stadium==WACHT?"Fase 1 gehaald met saldo "+Getal(saldo)+". Fase 2 begint "+TimeToString((datetime)wachtTot)+" (servertijd).":
    "Fase "+IntegerToString(fase)+", start "+Getal(start)+", doel "+Getal(Doel())+", grens "+Getal(start*0.9);}
void Ronde(){const long nu=(long)TimeTradeServer();Verstuur(nu);Agenda(nu);
  if(!Koersen()||!Lees(nu)){if(nu!=wachtNu){wachtNu=nu;Comment("TVW-Plus 1.41: wacht op MT5. De koersen of de handelsgeschiedenis zijn nog niet binnen.");}return;}
  if(nu/86400!=filterDag||(vorm<0&&nu/60!=filterMin))Filter(nu);
  const string nee=Waarom(),stand=nu==laatsteStand?vorigeStand:Stand();const double vermogen=AccountInfoDouble(ACCOUNT_EQUITY),saldo=AccountInfoDouble(ACCOUNT_BALANCE);
  if(nee!=waarom){waarom=nee;Print("TVW-Plus: ",nee==""?(Echt()?"handelt op deze challenge":Funded()?"handelt op deze funded rekening":"handelt op deze demo"):nee);}
  if(compleet){
    if(stand!=vorigeStand){vorigeStand=stand;Meld(stand);}
    for(int i=0;i<ArraySize(Vorig);i++){const int k=Welke(Vorig[i]);if(k>=0&&!T[k].open)Meld(NAAM[T[k].deel]+" dicht: "+Getal(T[k].net)+", saldo "+Getal(saldo)+(T[k].week==EMPTY_VALUE?"":", stop "+Getal(T[k].week)+" slechter dan ingesteld"));}
    ArrayResize(Vorig,0,16);for(int i=0;i<ArraySize(T);i++)if(T[i].open){const int z=ArraySize(Vorig);ArrayResize(Vorig,z+1,16);Vorig[z]=T[i].id;}}
  if(eigen==0)dicht=0;
  else if(dicht==0){
    dicht=verloren||vermogen<=start*0.9||(!Prive()&&vandaag+vermogen-saldo<=-start*0.05)?9:stadium==LOOPT&&vermogen>=Doel()+0.001*start?8:0; // 0,1% boven het doel, zodat de kosten van het sluiten eraf kunnen
    if(dicht>0)Meld((dicht==9?"verliesgrens":"doel van fase "+IntegerToString(fase))+" geraakt bij vermogen "+Getal(vermogen)+", alles gaat dicht");}
  if(waarom==""){
    if(dicht>0)for(int i=0;i<ArraySize(T);i++)if(T[i].open)Sluit(i,dicht,dicht==9?"verliesgrens":"doel gehaald");
    if(dicht==0&&Funded())for(int i=0;i<ArraySize(T);i++)if(T[i].open&&MoetDicht(T[i].deel/2,nu)!="")Sluit(i,T[i].deel,MoetDicht(T[i].deel/2,nu));
    if(dicht==0){if(nu/900!=kwartier){kwartier=nu/900;if(Prive())GlobalVariableSet(KWART,(double)kwartier);Plafond();}Beheer();}}
  if(dicht==0&&stadium==LOOPT&&compleet&&!vreemd&&(vorm>=0||nu-begin>600)){Trend(0,nu);if(!Prive())Azie(nu);Trend(2,nu);}
  if(dicht==0&&stadium==VULT&&compleet&&!vreemd)Vul(nu);
  Paneel(nu);}
void Paneel(const long nu){if(nu==laatsteStand)return;
  const bool ochtend=laatsteStand>0&&PraagDag(nu-8*3600)!=PraagDag(laatsteStand-8*3600);laatsteStand=nu;
  if(!ochtend&&Proefdraaien()&&!MQLInfoInteger(MQL_VISUAL_MODE))return;
  const double saldo=AccountInfoDouble(ACCOUNT_BALANCE),vermogen=AccountInfoDouble(ACCOUNT_EQUITY);
  const string kort="vermogen "+Getal(vermogen)+" ("+Getal((vermogen/start-1)*100)+"%), vandaag "+Getal((vandaag+vermogen-saldo)/start*100)+"%, open trades "+IntegerToString(eigen)+(Prive()?", hoogste saldo "+Getal(piek)+", vloer "+Getal(Vloer())+", inzet x"+Getal(saldo>0?Basis()/saldo:0):", handelsdagen "+IntegerToString(dagen));
  // Advies uit ronde 130: een nieuwe challenge haalt het doel dan vaker dan deze. De robot zelf handelt gewoon door.
  const long loopt=ArraySize(T)>0?PraagDag(nu)-PraagDag(T[0].van):0;
  const string nieuw=!ZonderDoel()&&NieuweNa>0&&loopt>=NieuweNa&&fase==1&&stadium==LOOPT&&vermogen<start?"TIJD VOOR EEN NIEUWE CHALLENGE: fase 1 loopt "+IntegerToString(loopt)+" dagen en staat onder de start":"";
  MqlTick g,b;const bool goud=SymbolInfoTick(K[0].naam,g),btc=SymbolInfoTick(K[1].naam,b);
  // Funded: wat er nu dicht moet blijven, en op zaterdagochtend of er iets uit te betalen valt (vanaf 14 dagen na de eerste trade of de vorige keer).
  const string g0=MoetDicht(0,nu),let=(g0==""?"goud mag":"goud dicht ("+g0+")")+(nu<agendaTot?", nieuwsagenda gelezen":", nieuwsagenda niet gelezen: goud gaat op vaste tijden dicht");
  const double over=saldo-start*UITBUFFER;const bool uit=Funded()&&Weekdag(nu)==6&&ArraySize(T)>0&&eigen==0&&PraagDag(nu)-(uitDag>=0?uitDag:PraagDag(T[0].van))>=14&&over>=0.005*start;
  if(ochtend)Meld("goedemorgen. "+(uit?"UITBETALEN KAN: "+Getal(over)+" boven je buffer, alles staat dicht tot maandag. ":"")+(Funded()&&nu>=agendaTot?"Let op: "+let+". ":"")+waarom+(waarom==""?"":" ")+(nieuw==""?vorigeStand:nieuw)+", "+kort+(btc&&nu-(long)b.time<3600?"":". Let op: al een uur geen koers van bitcoin")); // elke ochtend om 8 uur een teken van leven
  Comment(Funded()?"TVW-Plus 1.41 (Funded houden)\n":Prive()?"TVW-Plus 1.41 (Eigen account)\n":"TVW-Plus 1.41 (Challenge halen)\n",waarom==""?(Echt()?"Handelt op challenge ":Funded()?"Handelt op funded rekening ":"Handelt op demo ")+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)):waarom,"\n",vorigeStand,nieuw==""?"":"\n"+nieuw,"\nNu: ",kort,"\nRisico: rem ",Prive()?"uit, de inzet volgt de vloer":fase==2&&!RemInFase2&&!Funded()?"uit in fase 2":"x"+Getal(Rem()),", ",filterTekst,Funded()?"\n"+let:"",
    "\nGoud: laatste koers ",goud?TimeToString(g.time):"geen",", hoogste punt van 48 uur ",Getal(K[0].hoog),", uurbeweging ",Getal(K[0].atr),
    "\nBitcoin: laatste koers ",btc?TimeToString(b.time):"geen",", hoogste punt van 96 uur ",Getal(K[1].hoog),", uurbeweging ",Getal(K[1].atr),"\nStops goud: ",Stops(0,g.bid),"\nStops bitcoin: ",Stops(1,b.bid),
    vreemd?"\nEr staat een trade of order van iets anders op deze rekening. Zolang die er is opent de robot niets nieuws.":"",compleet?"":"\nMT5 haalt de handelsgeschiedenis nog op.");}
// Ronde 147: de winst hangt af van hoe netjes de broker stops sluit. Hier het gemiddelde naast wat de test rekent (0,006% van de koers). Vanaf 10 stops en 0,02% staat er TE VEEL bij.
string Stops(const int m,const double koers){double som=0;int n=0;for(int i=0;i<ArraySize(T);i++)if(T[i].deel/2==m&&T[i].week!=EMPTY_VALUE){som+=T[i].week;n++;}
  return n==0?"nog geen":IntegerToString(n)+" keer, gemiddeld "+Getal(som/n)+" slechter (test "+Getal(koers*0.00006)+")"+(n>=10&&som/n>koers*0.0002?" TE VEEL":"");}
bool Kies(const string naam){return naam!=""&&SymbolSelect(naam,true)&&SymbolInfoInteger(naam,SYMBOL_TRADE_MODE)!=SYMBOL_TRADE_MODE_DISABLED;}
string Zoek(const string zelf,const string basis){ // sommige brokers zetten iets achter de naam, zoals XAUUSD+ of XAUUSD.r
  if(zelf!="")return Kies(zelf)?zelf:"";
  if(StringFind(_Symbol,basis)==0||Kies(basis))return StringFind(_Symbol,basis)==0?_Symbol:basis;
  for(int i=0;i<SymbolsTotal(false);i++){
    const string s=SymbolName(i,false);const ushort na=StringLen(s)>StringLen(basis)?StringGetCharacter(s,StringLen(basis)):'0';
    if(StringFind(s,basis)==0&&(na<'0'||na>'9')&&(na<'A'||na>'Z')&&Kies(s))return s;}
  return "";}
int OnInit(){
  if(BeginFase<1||BeginFase>2||StartSaldo<0||DemoRekening<0||FundedRekening<0||EigenRekening<0){Print("TVW-Plus: kies fase 1 of 2 en geen negatieve bedragen");return INIT_PARAMETERS_INCORRECT;}
  if(ChallengeRekening<0||(Echt()&&(DemoRekening>0||TelVanaf>0))){Print("TVW-Plus: bij ChallengeRekening blijven DemoRekening en TelVanaf leeg (0)");return INIT_PARAMETERS_INCORRECT;}
  if(Prive()&&(Echt()||Funded()||DemoRekening>0)){Print("TVW-Plus: bij EigenRekening blijven DemoRekening, ChallengeRekening en FundedRekening leeg (0)");return INIT_PARAMETERS_INCORRECT;}
  if(Funded()&&(Echt()||DemoRekening>0||TelVanaf>0)){Print("TVW-Plus: bij FundedRekening blijven DemoRekening, ChallengeRekening en TelVanaf leeg (0)");return INIT_PARAMETERS_INCORRECT;}
  K[0].naam=Zoek(GoudNaam,"XAUUSD");K[1].naam=Zoek(BitcoinNaam,"BTCUSD");K[0].uur=0;K[1].uur=0;
  if(K[0].naam==""||K[1].naam==""){Print("TVW-Plus: ",K[0].naam==""?"goud":"bitcoin"," niet gevonden bij deze broker. Vul de naam zelf in.");return INIT_PARAMETERS_INCORRECT;}
  begin=(long)TimeTradeServer();kwartier=Prive()&&GlobalVariableCheck(KWART)?(long)GlobalVariableGet(KWART):begin/900;if(!EventSetTimer(1))return INIT_FAILED;
  Print("TVW-Plus 1.41: goud = ",K[0].naam,", bitcoin = ",K[1].naam);return INIT_SUCCEEDED;}
void OnDeinit(const int reden){EventKillTimer();Comment("");} void OnTick(){Ronde();} void OnTimer(){Ronde();}
