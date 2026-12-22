using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Collections.Generic;

// Rows are BGR24 without padding. Positive distance means old text moved down.
public sealed class Pages {
 const int N=96;
 readonly int h,width,row;
 byte[] previous,features;
 readonly List<byte[]> seen=new List<byte[]>();
 public int Pending,Still,Unknown;
 public Pages(int w,int height){width=w;h=height;row=w*3;}
 public static byte[] Read(Bitmap image){
  int stride=image.Width*3;
  byte[] pixels=new byte[stride*image.Height];
  BitmapData bits=image.LockBits(new Rectangle(0,0,image.Width,image.Height),ImageLockMode.ReadOnly,PixelFormat.Format24bppRgb);
  try{
   for(int y=0;y<image.Height;y++)Marshal.Copy(IntPtr.Add(bits.Scan0,y*bits.Stride),pixels,y*stride,stride);
  }finally{image.UnlockBits(bits);}
  return pixels;
 }
 public Bitmap Render(byte[] pixels){
  Bitmap image=new Bitmap(width,h,PixelFormat.Format24bppRgb);
  BitmapData bits=image.LockBits(new Rectangle(0,0,width,h),ImageLockMode.WriteOnly,PixelFormat.Format24bppRgb);
  try{
   for(int y=0;y<h;y++)Marshal.Copy(pixels,y*row,IntPtr.Add(bits.Scan0,y*bits.Stride),row);
  }finally{image.UnlockBits(bits);}
  return image;
 }
 byte[] Features(byte[] pixels){
  byte[] f=new byte[h*N];
  for(int y=0;y<h;y++)for(int x=0;x<N;x++){
   int pos=(y*width+2+x*(width-5)/N)*3;
   f[y*N+x]=(byte)((pixels[pos]+2*pixels[pos+1]+pixels[pos+2])/4);
  }
  return f;
 }
 int Shift(byte[] a,byte[] b){
  int best=-1;double top=0,second=0;
  // Ignore blank rows and reward agreement on distinctive rows.
  for(int d=0;d<=h*2/3;d++){
   int useful=0,match=0;
   for(int y=0;y<h-d;y+=2){
    int i=y*N,j=i+d*N,delta=0,contrast=0;
    for(int x=0;x<N;x++){
     if(Math.Abs(a[i+x]-b[j+x])>14)delta++;
     if(Math.Abs(a[i+x]-a[i])>18 || Math.Abs(b[j+x]-b[j])>18)contrast++;
    }
    if(contrast<3)continue;
    useful++;
    if(delta<=contrast/6)match++;
   }
   if(useful<8)continue;
   double score=(double)match/useful;
   if(score>top){second=top;top=score;best=d;}
   else if(score>second)second=score;
  }
  if(top<.60 || top-second<.025)return -1;
  return best;
 }
 bool Duplicate(byte[] f){
  foreach(byte[] old in seen){
   int diff=0;
   for(int i=0;i<f.Length;i++)if(Math.Abs(f[i]-old[i])>16)diff++;
   if(diff<=f.Length/1000)return true;
  }
  seen.Add(f);return false;
 }
 public byte[] Push(byte[] pixels){
  if(pixels.Length!=row*h)throw new ArgumentException();
  byte[] current=Features(pixels);
  if(previous==null){previous=pixels;features=current;seen.Add(current);return pixels;}
  int d=System.Linq.Enumerable.SequenceEqual(features,current)?0:Shift(features,current);
  if(d<0){Unknown++;return null;}
  Unknown=0;
  if(d==0){Still++;return null;}
  Still=0;
  byte[] page=null;
  if(Pending+d>=h){
   // The step can overshoot a page. Carry excess rows to the next page.
   int extra=Pending+d-h;
   page=new byte[row*h];
   Buffer.BlockCopy(pixels,extra*row,page,0,(h-Pending)*row);
   Buffer.BlockCopy(previous,0,page,(h-Pending)*row,Pending*row);
   if(Duplicate(Features(page)))page=null;
   Pending=extra;
  }else Pending+=d;
  previous=pixels;features=current;
  return page;
 }
}
