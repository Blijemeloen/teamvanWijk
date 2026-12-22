// Ronde 105: alle losse trades (Binance aggTrades, csv op stdin) -> balken van 5 minuten met koop/verkoop, grote trades en voetafdruk per prijsstap van 0,02%.
// gcc -O2 -o trades trades.c -lm ; unzip -p x.zip | ./trades > uit.csv
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NB 4096
static double B[NB],S[NB];static long lo,hi;static long long cur=-1;
static double o,h,l,c,bv,sv,b1,s1,b2,s2,cd,dx,dn;static long n,nb;static const double ST=0.0002;
static void uit(void){if(cur<0||!n)return;long k=hi-lo+1;double tot=bv+sv,mn=tot/50;int run=0,mb=0,ms=0;double pb=0,ps=0;
 for(long i=1;i<k;i++){if(B[i]>=mn&&B[i]>=3*S[i-1]){run++;if(run>mb){mb=run;pb=i;}}else run=0;}
 run=0;for(long i=0;i+1<k;i++){if(S[i]>=mn&&S[i]>=3*B[i+1]){run++;if(run>ms){ms=run;ps=i;}}else run=0;}
 double q=k/4.0,sl=0,bh=0,vl=0,vh=0,top=-1;long poc=0;for(long i=0;i<k;i++){double v=B[i]+S[i];if(v>top){top=v;poc=i;}if(i<q){sl+=S[i];vl+=v;}if(i>=k-q){bh+=B[i];vh+=v;}}
 printf("%lld,%.10g,%.10g,%.10g,%.10g,%.8g,%.8g,%ld,%ld,%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%d,%d,%.3f,%.3f,%.3f,%.4f,%.4f,%.4f,%.4f\n",cur*300000,o,h,l,c,tot,bv,n,nb,b1,s1,b2,s2,dx,dn,mb,ms,k>1?pb/(k-1):.5,k>1?ps/(k-1):.5,k>1?(double)poc/(k-1):.5,tot>0?sl/tot:0,tot>0?bh/tot:0,tot>0?vl/tot:0,tot>0?vh/tot:0);
 memset(B,0,sizeof(double)*k);memset(S,0,sizeof(double)*k);}
int main(void){static char buf[1<<22];size_t r,keep=0;long regel=0,fout=0;
 while((r=fread(buf+keep,1,sizeof buf-keep-1,stdin))>0||keep){size_t e=keep+r;if(!r){buf[e++]='\n';}size_t a=0;
  for(;;){char*nl=memchr(buf+a,'\n',e-a);if(!nl)break;char*p=buf+a;*nl=0;a=nl-buf+1;regel++;if(*p<'0'||*p>'9')continue;
   char*q=strchr(p,',');if(!q){fout++;continue;}char*z;double px=strtod(q+1,&z),qt=strtod(z+1,&z);if(*z!=','){fout++;continue;}z=strchr(z+1,',');if(z)z=strchr(z+1,',');if(!z){fout++;continue;}long long t=strtoll(z+1,&z,10);if(*z!=','||!(px>0)||!(qt>0)){fout++;continue;}int mk=(z[1]=='t'||z[1]=='T');if(t>100000000000000LL)t/=1000;
   long long k=t/300000;long bin=(long)floor(log(px)/ST);
   if(k!=cur){if(k<cur){fout++;continue;}uit();cur=k;o=h=l=c=px;bv=sv=b1=s1=b2=s2=cd=dx=dn=0;n=nb=0;lo=hi=bin;}
   if(bin<lo){long d=lo-bin;if(hi-bin+1>=NB){fout++;continue;}memmove(B+d,B,sizeof(double)*(hi-lo+1));memmove(S+d,S,sizeof(double)*(hi-lo+1));memset(B,0,sizeof(double)*d);memset(S,0,sizeof(double)*d);lo=bin;}
   if(bin>hi){if(bin-lo+1>=NB){fout++;continue;}hi=bin;}
   if(px>h)h=px;if(px<l)l=px;c=px;n++;double nt=px*qt;if(mk){sv+=qt;S[bin-lo]+=qt;cd-=qt;if(nt>=1e5)s1+=qt;if(nt>=1e6)s2+=qt;}else{bv+=qt;nb++;B[bin-lo]+=qt;cd+=qt;if(nt>=1e5)b1+=qt;if(nt>=1e6)b2+=qt;}
   if(cd>dx)dx=cd;if(cd<dn)dn=cd;}
  if(!r)break;keep=e-a;memmove(buf,buf+a,keep);}
 uit();fprintf(stderr,"regels %ld fout %ld\n",regel,fout);return 0;}
