using System;
class Test {
 static void Check(bool ok){if(!ok)throw new Exception("Test mislukt");}
 const int W=421,H=600;
 static byte[] Frame(int offset){
  byte[] f=new byte[W*H*3];
  for(int y=0;y<H;y++){
   int line=100000+y-offset;
   Random rand=new Random(line);
   if(line%23<10 || line%143<35)continue;
   for(int x=20;x<270;x++){
    byte v=(byte)(rand.Next(5)==0?210:25);
    for(int k=0;k<3;k++)f[3*(y*W+x)+k]=v;
   }
  }
  return f;
 }
 static void Scroll(){
  Pages p=new Pages(W,H);
  int offset=0,pages=0;
  for(int i=0;i<61;i++){
   if(i>0)offset+=new int[]{75,108,122,87,101}[i%5];
   byte[] output=p.Push(Frame(offset));
   if(p.Unknown!=0)throw new Exception("Unknown "+i);
   if(output!=null){
    Check(System.Linq.Enumerable.SequenceEqual(output,Frame(pages*H)));
    pages++;
   }
   Check(p.Pending==offset%H);
   Check(pages==1+offset/H);
  }
  Console.WriteLine("61 views -> "+pages+" PNG, pixel comparison OK");
  byte[] change=Frame(offset);
  Array.Clear(change,W*3*40,30*W*3);
  Check(p.Push(change)==null && p.Still==1);
  Check(p.Push(Frame(offset))==null);
  Check(p.Push(Frame(offset))==null && p.Still==3);
  Check(p.Push(Frame(offset+2400))==null && p.Unknown==1);
  Pages q=new Pages(W,H);
  Check(q.Push(Frame(0))!=null);
  for(int i=1;i<=8;i++){
   byte[] view=Frame(i*75-H);
   if(i*75<H)Buffer.BlockCopy(Frame(0),0,view,i*75*W*3,(H-i*75)*W*3);
   else view=Frame(0);
   Check(q.Push(view)==null);Check(q.Unknown==0);
  }
  Check(q.Unknown==0 && q.Pending==0);
 }
 static void Main(){
  Check(Rules.Channel("Discord | # forex-discussion | MasteringTheMarkets"));
  Check(!Rules.Channel("Discord | general-chat"));
  Check(!Rules.Channel("forex-discussion"));
  for(int n=0;n<16;n++)Check(Rules.Allowed((n&1)>0,(n&2)>0,(n&4)>0,(n&8)>0)==(n==7));
  Check(!Rules.Limit(29,2,299));Check(Rules.Limit(30,0,30));
  Check(Rules.Limit(2,3,5));Check(Rules.Limit(20,1,300));
  Console.WriteLine("23 controles OK");Scroll();
 }
}
