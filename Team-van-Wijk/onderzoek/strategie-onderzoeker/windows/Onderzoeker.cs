using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Windows.Forms;
using System.Diagnostics;
using System.Text;
using System.Runtime.InteropServices;

public static class Rules {
 public static bool Channel(string title) {
  string t=title.ToLowerInvariant();
  return t.Contains("discord") && t.Contains("forex-discussion");
 }
 public static bool Allowed(bool same,bool inside,bool clear,bool keys) {
  return same && inside && clear && !keys;
 }
 public static bool Limit(int saved,int repeats,int attempts) {
  return saved>=30 || repeats>=3 || attempts>=300;
 }
}
class Selection:Form {
 Point anchor;
 bool drag;
 public Rectangle Box;
 public Selection() {
  FormBorderStyle=FormBorderStyle.None; StartPosition=FormStartPosition.Manual;
  Bounds=SystemInformation.VirtualScreen; TopMost=true; BackColor=Color.Black;
  Opacity=.35; Cursor=Cursors.Cross; DoubleBuffered=true; KeyPreview=true;
  KeyDown+=(s,e)=>{if(e.KeyCode==Keys.Escape)Close();};
  MouseDown+=(s,e)=>{if(e.Button==MouseButtons.Left){anchor=e.Location;drag=true;Capture=true;}};
  MouseMove+=(s,e)=>{if(drag){Box=Rectangle.FromLTRB(Math.Min(anchor.X,e.X),Math.Min(anchor.Y,e.Y),
   Math.Max(anchor.X,e.X),Math.Max(anchor.Y,e.Y));Invalidate();}};
  MouseUp+=(s,e)=>{if(drag){Box.Offset(Left,Top);DialogResult=DialogResult.OK;}};
 }
 protected override void OnPaint(PaintEventArgs e) {
  using(Pen p=new Pen(Color.White,6))e.Graphics.DrawRectangle(p,Box);
 }
}
class App:Form {
 [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(Point p);
 [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr h,uint flags);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h,StringBuilder t,int size);
 [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h,out Edges r);
 [DllImport("user32.dll")] static extern void mouse_event(uint flags,uint x,uint y,int wheel,UIntPtr extra);
 [StructLayout(LayoutKind.Sequential)] struct Edges { public int l,t,r,b; }
 readonly Timer timer=new Timer();
 readonly Label info=new Label(),count=new Label();
 readonly PictureBox preview=new PictureBox();
 readonly Button select=new Button(),test=new Button(),auto=new Button(),stop=new Button(),folder=new Button();
 Rectangle box,original;
 IntPtr target;
 string title,dir;
 bool single,waiting;
 int saved,repeats,tries;
 DateTime until,next;
 Interval plan;
 readonly NumericUpDown every=new NumericUpDown(),delay=new NumericUpDown();
 static string TitleOf(IntPtr h){
  StringBuilder t=new StringBuilder(1024);GetWindowText(h,t,t.Capacity);return t.ToString();
 }
 static Rectangle Area(IntPtr h){
  Edges r;if(!GetWindowRect(h,out r))return Rectangle.Empty;
  return Rectangle.FromLTRB(r.l,r.t,r.r,r.b);
 }
 static IntPtr Root(Point p){return GetAncestor(WindowFromPoint(p),2);}
 bool Clear(){
  if(Bounds.IntersectsWith(box)||!original.Contains(box)||Area(target)!=original)return false;
  for(int i=0;i<=6;i++)for(int j=0;j<=6;j++)
   if(Root(new Point(box.X+i*(box.Width-1)/6,box.Y+j*(box.Height-1)/6))!=target)return false;
  return true;
 }
 bool Safe(){
  Point p=Cursor.Position;
  return Rules.Allowed(GetForegroundWindow()==target && TitleOf(target)==title && Rules.Channel(title),
   box.Contains(p)&&Root(p)==target, Clear(),ModifierKeys!=Keys.None||Control.MouseButtons!=MouseButtons.None);
 }
 void Add(Control c,string text,int y,int h){
  c.Text=text;c.SetBounds(12,y,326,h);Controls.Add(c);
 }
 public App(){
  Text="Team van Wijk  |  Onderzoeker 2.2";TopMost=true;
  Font=new Font("Segoe UI",10);StartPosition=FormStartPosition.Manual;Location=new Point(8,35);
  FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;MinimizeBox=false;
  ClientSize=new Size(350,568);BackColor=Color.FromArgb(16,31,47);ForeColor=Color.White;
  Add(new Label(),"Open forex-discussion in Discord. Sleep een kader om alleen de berichten. Laat dit paneel buiten het kader. Zet meldingen uit.",12,68);
  Add(select,"1   Kies berichtgebied",83,36);
  Add(test,"2   Test en bewaar 1 PNG",124,36);
  Add(auto,"3   Start automatisch omhoog scrollen",165,38);
  Add(stop,"STOP   of beweeg buiten het kader",208,37);
  Add(new Label(),"Tikken per foto",252,25);Controls[Controls.Count-1].Width=118;Add(every,"",252,26);every.SetBounds(130,250,51,26);
  every.Minimum=1;every.Maximum=20;every.Value=8;
  Add(new Label(),"ms/tik",252,25);Controls[Controls.Count-1].SetBounds(192,252,65,25);
  Add(delay,"",250,26);delay.SetBounds(257,250,81,26);
  delay.Minimum=150;delay.Maximum=2000;delay.Increment=50;delay.Value=250;

  Add(info,"Kies een gebied. Gebruik alleen met toestemming.",281,59);
  Add(count,"0 PNG-bestanden",341,24);
  Add(preview,"",368,140);preview.SizeMode=PictureBoxSizeMode.Zoom;
  Add(folder,"Open map met beelden",519,37);
  foreach(Button b in new[]{select,test,auto,stop,folder}){
   b.FlatStyle=FlatStyle.Flat;b.BackColor=Color.FromArgb(36,67,92);
  }
  stop.BackColor=Color.Maroon;auto.BackColor=Color.Teal;
  test.Enabled=auto.Enabled=stop.Enabled=folder.Enabled=false;
  select.Click+=delegate{
   using(Selection s=new Selection()){
    if(s.ShowDialog(this)!=DialogResult.OK)return;
    box=s.Box;
   }
   test.Enabled=auto.Enabled=box.Width>=200&&box.Height>=240&&!Bounds.IntersectsWith(box)
    &&Screen.FromRectangle(box).Bounds.Contains(box);
   info.Text=test.Enabled?"Kader gekozen. Klik op Test en klik daarna in de berichten.":"Kies op één scherm minimaal 200 bij 240 pixels buiten dit paneel.";
  };
  test.Click+=delegate{Begin(true);};auto.Click+=delegate{Begin(false);};
  stop.Click+=delegate{End("Gestopt.");};
  folder.Click+=delegate{try{Process.Start("explorer.exe","\""+dir+"\"");}catch(Exception e){info.Text=e.Message;}};
  timer.Interval=50;timer.Tick+=delegate{try{Step();}catch(Exception e){End("Fout: "+e.Message);}};
  FormClosing+=delegate{timer.Stop();};
 }
 void Begin(bool one){
  single=one;waiting=true;until=DateTime.UtcNow.AddSeconds(12);
  saved=repeats=tries=0;plan=new Interval((int)every.Value,(int)delay.Value);every.Enabled=delay.Enabled=false;count.Text="0 PNG in deze reeks";
  select.Enabled=test.Enabled=auto.Enabled=folder.Enabled=false;stop.Enabled=true;
  info.Text="Klik binnen 12 seconden op een lege plek in het kader in Discord. Laat de muis daar staan.";
  timer.Start();
 }
 void End(string text){
  timer.Stop();plan=null;every.Enabled=delay.Enabled=true;info.Text=text;select.Enabled=test.Enabled=auto.Enabled=true;
  stop.Enabled=false;folder.Enabled=Directory.Exists(dir);
 }
 void Step(){
  DateTime now=DateTime.UtcNow;
  if(waiting){
   if(now>=until){End("Geen actief Discord-venster met forex-discussion in de titel gevonden. Klik na Start in het kader.");return;}
   target=GetForegroundWindow();title=TitleOf(target);
   if(!Rules.Channel(title)||!box.Contains(Cursor.Position))return;
   original=Area(target);
   if(!Safe())return;
   waiting=false;next=now.AddMilliseconds(600);
   dir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"TeamVanWijk","Beelden",DateTime.Now.ToString("yyyyMMdd-HHmmss-fff"));
   Directory.CreateDirectory(dir); info.Text="Actief. Laat de muis in het berichtgebied.";return;
  }
  if(!Safe()){End("Gestopt. Controleer muispositie, venster, titel en vrije zichtlijn naar het kader.");return;}
  if(now<next)return;
  if(plan.Due){
   using(Bitmap image=new Bitmap(box.Width,box.Height,PixelFormat.Format24bppRgb)){
    using(Graphics g=Graphics.FromImage(image))g.CopyFromScreen(box.Location,Point.Empty,box.Size);
    if(!Safe()){End("Venster veranderd. Gestopt.");return;}
    tries++;
    byte[] data;
    using(MemoryStream ms=new MemoryStream()){image.Save(ms,ImageFormat.Png);data=ms.ToArray();}
    if(plan.Changed(data)){
     string path=Path.Combine(dir,"Beeld-"+(saved+1).ToString("000")+".png");
     File.WriteAllBytes(path,data);
     if(new FileInfo(path).Length!=data.Length)throw new IOException("Opslag mislukt.");
     saved++;repeats=0;
     Image old=preview.Image;preview.Image=new Bitmap(image);if(old!=null)old.Dispose();
    }else repeats++;
   }
   count.Text=saved+" PNG in deze reeks";
   if(single){End("Test opgeslagen. Controleer het beeld via Open map. Start maakt een nieuwe map.");return;}
   if(Rules.Limit(saved,repeats,tries)){End(repeats>=3?"Beeld verandert niet. Controleer de muispositie.":"Reeks klaar. Controleer de beelden.");return;}
  }
  if(!Safe()){End("Gestopt voor scrollen.");return;}
  info.Text="Actief. Beweeg buiten het kader om te stoppen.";
  mouse_event(0x0800,0,0,120,UIntPtr.Zero);
  plan.Scrolled();
  count.Text=saved+" PNG  |  Tik "+((plan.Steps-1)%plan.Every+1)+" van "+plan.Every;
  next=DateTime.UtcNow.AddMilliseconds(plan.Delay);
 }
 [STAThread] static void Main(){
  SetProcessDPIAware();Application.EnableVisualStyles();Application.Run(new App());
 }
}
