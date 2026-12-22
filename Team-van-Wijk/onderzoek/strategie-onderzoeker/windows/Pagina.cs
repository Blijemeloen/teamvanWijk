using System;
public sealed class Interval {
 public readonly int Every;
 public readonly int Delay;
 public int Steps {get;private set;}
 byte[] last;
 public Interval(int every,int delay){
  if(every<1||every>20||delay<150||delay>2000)throw new ArgumentOutOfRangeException();
  Every=every;Delay=delay;
 }
 public bool Due {get{return Steps%Every==0;}}
 public void Scrolled(){Steps++;}
 public bool Changed(byte[] png){
  if(last!=null && System.Linq.Enumerable.SequenceEqual(last,png))return false;
  last=png;return true;
 }
}
