// Yunnan | camera, atmospheric scattering, lake light, flight rig, titles
#include <cairo.h>
#include <cairo-ft.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <algorithm>
#include <atomic>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
constexpr int W=1920,H=1080;
constexpr float PI=3.14159265359f;
using byte4=unsigned int;
struct RGB{
 float r,g,b;
 RGB operator+(RGB x)const{return {r+x.r,g+x.g,b+x.b};}
 RGB operator-(RGB x)const{return {r-x.r,g-x.g,b-x.b};}
 RGB operator*(float x)const{return {r*x,g*x,b*x};}
};
inline float sat(float a){return min(1.f,max(0.f,a));}
inline float ss(float a,float b,float v){float u=sat((v-a)/(b-a));return u*u*(3-2*u);}
template<class T> inline T mix(T a,T b,float k){return a+(b-a)*k;}
inline float sq(float x){return x*x;}
inline float frac(float x){return x-floorf(x);}
inline float hash1(unsigned x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return (x&65535u)*(1.f/65536);}
inline float hash2(int x,int y){return hash1(x*0x7ac9f15du+y*0x3954097du);}
float lattice[256][256];
inline float noise(float u,float v){
 int i=floorf(u),j=floorf(v);float fx=u-i,fy=v-j;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
 const float *a=lattice[j&255], *b=lattice[(j+1)&255];
 return mix(mix(a[i&255],a[(i+1)&255],fx),mix(b[i&255],b[(i+1)&255],fx),fy);
}
inline float fb(float u,float v){
 return noise(u,v)*.54f+noise(-v*2.08f,u*2.08f)*.26f+noise(u*4.26f,v*4.26f)*.14f+noise(-v*8.64f,u*8.64f)*.06f;
}
inline byte4 pack(RGB c){
 auto ch=[](float x){return (unsigned)clamp(x+.5f,0.f,255.f);};
 return 0xff000000u|(ch(c.r)<<16)|(ch(c.g)<<8)|ch(c.b);
}
inline RGB unpack(byte4 i){return {(float)((i>>16)&255),(float)((i>>8)&255),(float)(i&255)};}
struct Picture{
 int w,h;vector<RGB> p;
 Picture(string id){
  string name="plates/"+id.substr(0,id[0]=='V'?3:1)+".png";
  auto im=cairo_image_surface_create_from_png(name.c_str());
  if(cairo_surface_status(im)){cerr<<"Plate missing: "<<name;exit(1);}
  w=cairo_image_surface_get_width(im);h=cairo_image_surface_get_height(im);
  auto *data=(byte4*)cairo_image_surface_get_data(im);
  if(id.size()>1){int n=id.back()-'0';data+=int(round(n*h/3.0))*w;h/=3;}
  p.resize(w*h);
  for(long i=0;i<w*h;i++)p[i]=unpack(data[i]);
  cairo_surface_destroy(im);
 }
 inline RGB sample(float u,float v)const{
  float x=clamp(u*(w-1),2.f,w-3.01f), y=clamp(v*(h-1),2.f,h-3.01f);
  int i=x,j=y;float x1=x-i,y1=y-j;const RGB *k=&p[j*w+i];
  return mix(mix(k[0],k[1],x1),mix(k[w],k[w+1],x1),y1);
 }
};
struct Shot {int start,end,kind,dark;string id,zh,en,fx;float crest;shared_ptr<Picture> image;};
vector<Shot> shots;
FT_Library engine;
FT_Face zhface,enface;
cairo_font_face_t *song,*din;
void setup(){
 for(int y=0;y<256;y++)for(int x=0;x<256;x++)lattice[y][x]=hash2(x,y);
 ifstream file("shots.tsv");map<string,shared_ptr<Picture>> source;string row;
 while(getline(file,row)){
  if(row.empty())continue;
  stringstream line(row);Shot s;string frame,crest;
  getline(line,frame,'\t');getline(line,s.id,'\t');getline(line,crest,'\t');getline(line,s.zh,'\t');getline(line,s.en,'\t');getline(line,s.fx,'\t');
  string d,k;getline(line,d,'\t');getline(line,k,'\t');s.dark=stoi(d);s.kind=stoi(k);
  s.start=stoi(frame);s.crest=stof(crest);s.end=5400;
  if(!shots.empty())shots.back().end=s.start;
  auto &item=source[s.id];if(!item)item=make_shared<Picture>(s.id);
  s.image=item;shots.push_back(s);
 }
 if(shots.size()!=148)exit(2);
 if(FT_Init_FreeType(&engine)||FT_New_Face(engine,"/System/Library/Fonts/Supplemental/Songti.ttc",4,&zhface)||
 FT_New_Face(engine,"/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",0,&enface)){cerr<<"Missing typeface\n";exit(3);}
 song=cairo_ft_font_face_create_for_ft_face(zhface,FT_LOAD_NO_HINTING);
 din=cairo_ft_font_face_create_for_ft_face(enface,FT_LOAD_NO_HINTING);
}
void lineText(cairo_t *cr,const string& text,cairo_font_face_t *face,double size,double space,double cx,double cy,bool dark){
 cairo_set_font_face(cr,face);cairo_set_font_size(cr,size);
 double x=0,lo=1e6,hi=-1e6,y0=1e6,y1=-1e6;vector<pair<double,string>> chars;
 for(size_t i=0;i<text.size();){
  unsigned char b=text[i];int len=b<128?1:b<224?2:3;string c=text.substr(i,len);i+=len;
  cairo_text_extents_t e;cairo_text_extents(cr,c.c_str(),&e);
  if(c!=" "){
   lo=min(lo,x+e.x_bearing);hi=max(hi,x+e.x_bearing+e.width);y0=min(y0,e.y_bearing);y1=max(y1,e.y_bearing+e.height);
   chars.emplace_back(x+(c=="·"&&face==song?size*.24-e.x_bearing-e.width*.5:0.),c);
  }
  x+=c==" "?(face==song?size*.215:size*.205):c=="·"&&face==song?size*.48:e.x_advance+space;
 }
 const double base=cy-(y0+y1)/2;
 for(int k=3;k>=0;k--){
  for(auto &c:chars){
   cairo_move_to(cr,cx+c.first-(hi+lo)/2,base+(k?2.4:0.));cairo_text_path(cr,c.second.c_str());
  }
  if(k){double bg=dark?.98:.01;cairo_set_source_rgba(cr,bg,bg,bg,(dark?.069:.088)*(4-k)/2.0);cairo_set_line_join(cr,CAIRO_LINE_JOIN_ROUND);cairo_set_line_width(cr,k*3.25);cairo_stroke(cr);}
  else{double f=dark?.065:.997;cairo_set_source_rgb(cr,f,f,dark?.055:.987);if(face==song){cairo_set_line_width(cr,size*.0135);cairo_stroke_preserve(cr);}cairo_fill(cr);}
 }
}
mutex typelock;
void captions(cairo_t *cr,int j){
 lock_guard<mutex> lock(typelock);
 auto &s=shots[j];bool hero=s.kind==2, ch=s.kind==1;double x=s.id=="B"?1440:960;
 bool dark=s.dark;
 lineText(cr,s.zh,song,hero?147:ch?97:82,hero?13:ch?7:5,x,hero?282:ch?276:286,dark);
 lineText(cr,s.en,din,hero?43:ch?43:40,hero?3.9:ch?1.6:.85,x,hero?391:385,dark);
}
void ellipse(cairo_t *cr,float x,float y,float a,float b,float rotation,RGB c,float alpha){
 cairo_save(cr);cairo_translate(cr,x,y);cairo_rotate(cr,rotation);cairo_scale(cr,a,b);cairo_arc(cr,0,0,1,0,PI*2);
 cairo_set_source_rgba(cr,c.r,c.g,c.b,alpha);cairo_fill(cr);cairo_restore(cr);
}
void flare(cairo_t *cr,float x,float y,float r,float a,RGB color={1,.84f,.52f}){
 auto g=cairo_pattern_create_radial(x,y,0,x,y,r);
 for(int k=0;k<=6;k++)cairo_pattern_add_color_stop_rgba(g,k/6.,color.r,color.g,color.b,a*pow(1-k/6.,3));
 cairo_set_source(cr,g);cairo_rectangle(cr,x-r,y-r,2*r,2*r);cairo_fill(cr);cairo_pattern_destroy(g);
}
// An articulated gull in local body axes. Near and far wings have a wrist delay.
void bird(cairo_t *cr,float x,float y,float span,float phase,float bank,float pitch,bool day,float alpha){
 cairo_save(cr);cairo_translate(cr,x,y);cairo_rotate(cr,pitch);cairo_scale(cr,span*.5f,span*.5f);
 auto shade=[&](float l){if(day)cairo_set_source_rgba(cr,l,l*.985,.91*l,alpha);else cairo_set_source_rgba(cr,.054,.061,.094,alpha);};
 auto wing=[&](int side){
  float shoulder=sin(phase)*.91f+.085f,hand=sin(phase-.73)*1.01f+.06f;
  auto proj=[&](float a){return sin(a)*cos(bank)+side*cos(a)*sin(bank);};
  float yw=-.47f*proj(shoulder),yt=yw-.58f*proj(hand);
  float xw=-.15f+side*.13f*cos(shoulder),xt=.33f+side*.27f*cos(hand)+.14f*cos(phase);
  shade((side==1?.91f:.75f)+.08f*cos(phase));
  cairo_move_to(cr,-.11,-.012);
  cairo_curve_to(cr,-.14,yw*.56,xw-.08,yw*.83,xw,yw);
  cairo_curve_to(cr,xw+.12,yw+(yt-yw)*.22,xt-.25,yt+.055,xt,yt);
  cairo_curve_to(cr,xt-.14,yt+.075,xw+.24,yw+.08,xw+.23,yw+.104);
  cairo_line_to(cr,.115,.066);cairo_close_path(cr);cairo_fill(cr);
  if(day){
   shade(.42);cairo_move_to(cr,xt,yt);cairo_line_to(cr,xt-.13,yt+(yw-yt)*.18+.035);cairo_line_to(cr,xt-.07,yt+(yw-yt)*.165+.052);cairo_fill(cr);
  }
 };
 wing(-1);
 shade(.99);
 cairo_move_to(cr,-.362,-.03);cairo_line_to(cr,-.26,-.059);
 cairo_curve_to(cr,-.255,-.134,-.177,-.131,-.149,-.086);
 cairo_curve_to(cr,.01,-.121,.15,-.037,.21,-.016);cairo_line_to(cr,.367,-.066);cairo_line_to(cr,.343,.071);cairo_line_to(cr,.207,.038);
 cairo_curve_to(cr,.044,.084,-.05,.108,-.195,.014);cairo_close_path(cr);cairo_fill(cr);wing(1);
 cairo_restore(cr);
}
void flight(cairo_t *cr,int j,float t){
 bool hero=j==0||j==38;
 if(!hero&&j!=2&&j!=37)return;
 int count=hero?13:j==2?7:6;
 for(int i=0;i<count;i++){
  float q=hash1(617+i*31),r=hash1(874+i*17),z=hash1(217+i*11);
  float bank=.56f+.32f*sin(t*2.6f+i*1.27f);
  float phase=2*PI*((1.58f+.64f*q)*t+r);
  float size=hero?(25+z*z*40):j==2?(8+q*7):(14+18*q);
  float x,y;
  if(hero){
   float f=j==38?t-3.f:t;
   phase=2*PI*((1.58f+.64f*q)*f+r);
   bank=.55+.3*sin(f*2.6+i*1.27);
   x=935-f*(f<0?414:466)+(i-6)*49+48*q+f*(z-.5)*52;
   y=534-75*f+(q-.5)*117+29*sin(f*1.76+z*3.5)+4*cos(phase);
   if(i==0||i==11)y+=34;
   bird(cr,x,y,size,phase,bank,.16+.08*sin(2*f+z),true,.96);
  }else if(j==2){
   x=982-228*t-i*52+47*z;y=662+34*(q-.5f)+20*cos(t*1.7f+r*2);
   bird(cr,x,y,size,phase,.39f,-.025f,false,.83);
  }else{
   x=311+522*t+i*60+24*z;y=541+(q-.5)*82+33*cos(t*2.7+z*1.6);
   cairo_save(cr);cairo_translate(cr,x,y);cairo_scale(cr,-1,1);bird(cr,0,0,size,.83f*phase,.22,.02,false,.76);cairo_restore(cr);
  }
 }
}
void air(cairo_t *cr,int j,float t,float p){
 flight(cr,j,t);
 if(j==10||j==24||j==7||j==32){
  for(int i=0;i<(j==10?8:17);i++){
   float a=hash1(i+713),b=hash1(41*i+601),z=hash1(i*6847+42),s=t*4+i;
   float x=a*2020-45+110*t+sin(s)*24,y=frac(b+t*(.21f+.23f*z))*940;
   if(y<438&&x>538&&x<1382)continue;
   RGB col=j==10?RGB{1,.49f,.57f}:j==24?RGB{.64f,.44f,1}:RGB{1,.80f,.1f};
   float len=3+z*z*(j==10?30:10);
   ellipse(cr,x,y,len,len*(.13+.42*abs(sin(s))),s*.8f,col,.67);
  }
 }
 if(j==19||j==28||j==34||j==21||j==13||j==35||j==3){
  for(int i=0;i<(j==34?182:j==19?122:46);i++){
   float a=hash1(i*1023+47),b=hash1(i*5+62),z=hash1(i*9357+95),s=t*4+i;
   bool fire=j==19||j==28,snow=j==34;
   float x=a*2130-73+(snow?-280:48)*t+19*sin(s),y=frac(b+t*(fire?-.55:snow?.36:-.16)*(.35+z))*1090;
   float r=.64+z*z*z*(snow?5.2:3.2);
   if(fire&&y>620)continue;
   RGB col=fire?RGB{1,.53f,.09f}:RGB{1,.998,.94};
   float al=(.4+.35*abs(sin(s)))*(snow||fire?1:.43);
   if(fire)flare(cr,x,y,r*4,al*.52,col);
   ellipse(cr,x,y,r*(snow?1.36:1),r*(fire?.29:.77),fire?-1.2:-.91,col,al);
  }
 }
 if(j==36||j==22){
  float x=j==36?1175:1010,y=j==36?600:695;
  float a=sin(p*PI);
  flare(cr,x,y,128,a*.64);
  ellipse(cr,x,y,2+85*a,1.38,-.87,{1,1,.95f},.63*a);
 }
}
struct Camera{
 float scale,panX,panY,top,crest,squeeze;
 Camera(int idx,int j, float p, float t){
  crest=shots[idx].crest; top=.468f;
  float v=p+.058f*sin(2*PI*p);
  float u=(idx%4==1||idx%4==2)?1-v:v;
  float k=shots[idx].kind==1?.101f:.063f;
  scale=1.042f+k*u;
  panX=(.025+.006*(idx%3))*(v-.5f)*(idx%2?1:-1);panY=.013*(.5f-u);
  squeeze=1.f;
  if(crest<.30)squeeze=1.09;
  if(crest<.21)squeeze=1.22;
  if(crest>.451f){scale+=.134;top=.47f;}
  if(shots[idx].id=="V412"){squeeze=1.23;top=.45;scale=1.019+.04*p;panX=0;}
  if(shots[idx].id=="V290"){squeeze=1.40;top=.443;}
  if(shots[idx].id=="V181"){panX=0;}
  if(shots[idx].id=="V410"){scale=1.18+.045*p;top=.469;}
  if(j==0||j==38){
   float f=j==38?t-3.f:t;scale=1.055+.014*f;panX=.0019*f;panY=-.006*f;top=.459;
  }
  if(j==1){scale=1.043+.048*p;panX=-.008+.027*p;panY=.013*sin(p*PI*1.4);top=.50;}
  if(j==2){scale=1.029+.052*p;panX=.003*p;panY=.012*p;top=.454;squeeze=1.112;}
  if(j==6){scale=1.025+.063*p;panX=0;panY=0;squeeze=1.29;}
  if(j==16||j==30)squeeze=1.16;
  if(j==35){scale=1.12+.043*p;top=.444;panY=0;}
  if(j==37){scale=1.096-.067*p;top=.461;panX=0;panY=-.015*p;}
  if(j==34)top=.447;
 }
 float u(float x)const{return (x-.50f)/scale+.50f+panX;}
 float v(float y)const{
  float d=(y-top)/scale+panY;
  if(d>=0)return crest+d*squeeze;
  if(crest>.452)return crest+d;
  // Reserve headroom in the blank sky. Keep the subject's own scale around the horizon.
  float k=crest-.011f;
  return .011f+k*powf(sat((top+d)/(top)),min(2.08f,top/k));
 }
};
#include "cycles.h"
inline RGB lake(RGB c,float x,float y,float t){
 float u=82*x+18*y,v=171*y;
 float a=noise(u+t*1.7f,v+t*3.8f),b=noise(u*1.97f-2.2f*t,v*2.3f-3.5f*t);
 float n=.61f*a+.39f*b;
 float lit=ss(.753f,1.021f,x+.038f*noise(9*x,24*y+t*.8));
 float flash=ss(.92-.38*lit,1.0,n)*lit;
 float lightness=ss(92,200,c.r);
 c=c*(.86+.225*n+.25*b-.09-lightness*(.44-.6*a));
 return c+RGB{255,181,86}*(flash*1.05f)+RGB{12,16,17}*((n-.47)*1.15f);
}
inline RGB steam(RGB c,float x,float y,float t,int j){
 if(y>.82f)return c;
 float h=fb(x*5.5f+18,y*4.2f+t*.62f);
 float w=fb(17*x+h*3.1f-.9f*t,y*6+t*2.85f);
 float a=(ss(.47f,.9f,w)*.23f+ss(.66f,.9f,h)*.084f)*ss(.8f,.42f,y)*ss(-.13f,.47f,y);
 return mix(c,RGB{249,235,215},a*(j==13?.72f:1.f));
}
inline RGB rays(RGB c,float x,float y,float t){
 float u=x*29+2.14f*y,v=y*21-3.5f*x;
 float q=sin(u+sin(v+.84*t)+1.69*t)+.83f*sin(1.73*v+1.34f*cos(u*1.07f-2.66*t))+.45f*sin(v*3.17f+u*2+t*2.78f);
 float r=ss(.36f,.96f,y)*(.24f*ss(.34f,.01f,abs(q))+.105f*ss(1.1,.25,abs(q)));
 return c*(.94f+.085f*noise(u*.41f,v*.4f+t*1.93f))+RGB{204,238,226}*r;
}
inline RGB haze(RGB c,float x,float y,float time,float p){
 float l=ss(.51f,.96f,y);
 float f=fb(5*x+time*.18f,y*11.4f-time*.32f);
 float a=fb(12*x+1.73*f+time*.33f,36*y+f*2.7f);
 float strength=l*ss(.20f,.8f,.39f*f+.61f*a);
 RGB mist=mix(RGB{244,143,110},RGB{206,186,218},ss(.12,.45,x)*ss(.97,.61,x));
 return mix(c,mist,.39f*strength)+RGB{21,10,0}*(p*ss(.3,.57,y)*ss(.84,.44,y));
}
// Local animation presets. Keep the lakeshore continuous across the loop.
int preset(const Shot&s,int ix){
 static const map<string,int> special={{"B",1},{"C",2},{"E0",3},{"E2",6},{"F0",7},{"G0",10},{"H0",13},{"I0",16},{"I2",18},{"J0",19},{"J1",20},{"J2",21},{"K0",22},{"K2",24},{"L2",27},{"M2",30},{"O0",34},{"O1",35},{"O2",36},{"D",37}};
 if(s.id=="P")return ix?38:0;
 auto q=special.find(s.id);if(q!=special.end())return q->second;
 if(s.fx=="flower")return 10;
 if(s.fx=="sparks")return 28;
 if(s.fx=="wind")return 3;
 if(s.fx=="spring")return 13;
 return 42;
}
int shotIndex(int f){for(int i=0;i<(int)shots.size();i++)if(f<shots[i].end)return i;return 147;}
void render(int f,byte4 *pixels){
 int idx=shotIndex(f);auto &s=shots[idx];auto &im=*s.image;int j=preset(s,idx);
 float t=(f-s.start)/30.f,p=(f-s.start)/float(s.end-s.start-1);
 Camera cam(idx,j,p,t);
 bool hero=j==0||j==38;
 float st=j==38?t-3.f:t;
 vector<float> xs(W);
 for(int i=0;i<W;i++)xs[i]=cam.u((i+.5)/W);
 bool fog=s.fx=="mist"&&j!=37, heat=s.fx=="steam"||j==13, wind=s.fx=="wind"||s.fx=="flower"||s.fx=="leaf";
 bool glint=s.fx=="macro"||s.fx=="wood"||s.fx=="leaf"||s.fx=="dew"||s.fx=="flower"||s.fx=="sparks";
 bool lamp=s.fx=="light", water=s.fx=="water",wave=s.fx=="wave",falls=s.fx=="drops";
 bool pen=(s.id=="E2"||s.id=="V042"||s.id=="V260"||s.id=="V311"||s.id=="V392")&&f-s.start<8;


 for(int h=0;h<H;h++){
  float y=(h+.5f)/H, v=cam.v(y);
  for(int w=0;w<W;w++){
   float x=(w+.5f)/W,u=xs[w];float vv=v;
   if(wind&&y>.4f){
    float a=noise(12*x+1.4f*t,y*5-t);u+=.0065f*(a-.5f)*ss(.41,.57,y);vv+=.0018f*(a-.5f);
   }
   RGB c=im.sample(u,vv);
   if(fog&&y>.33f){
    float fl=noise(x*8.0f+t*.51f,y*18.4f+t*.34f), a=noise(x*4+t*.36f+fl*.74f,y*8+t*.16f);
    float l=.24f*ss(.23f,.84f,.45f*fl+.55f*a)*ss(.34f,.59f,y)*ss(1.13,.62,y);
    c=mix(c,RGB{243,230,214},l);
   }
   if(lamp&&y>.41f)c=mix(c,c*(.93f+.11f*p)+RGB{54,32,10}*(ss(160,251,c.r)*noise(83*x+t*2,y*22-t*3)),ss(.41,.50,y));
   if(water&&y>.52f){
    float n=noise(x*48-3.4*t,y*314+t*9);
    c=c+RGB{61,48,30}*(ss(.48f,.99f,n)*ss(130,232,c.r));
   }
   if(wave&&j!=20&&y<.466f+1.12f*sq(x-.50f)){
    float n=.53f*noise(62*x+t*1.9,y*224+t*5.4f)+.47f*noise(152*x+3.8*t,y*407-t*8.f);
    float a=ss(.67f,.94f,n)*ss(.71f,.96f,x)*ss(.466f+1.12f*sq(x-.50f),.387f+.9f*sq(x-.50f),y);
    c=c*(.94f+.128f*n)+RGB{237,216,150}*(.60f*a);
   }
   if(falls&&y>.485f){
    float a=noise(113*x,25*y-13*t);
    c=c*(1+.37f*(a-.5f)*ss(100,240,c.r));
   }
   if(hero){
    if(y<.78f&&(c.g>c.r*1.04f&&c.b>c.r||x>.72f&&y<.409f+sq(x-.50f)*1.09f)){
     c=lake(c,x,y,st);
    }
    c=c*1.004f;
   }
   if(j==1){
    // the gull's quick translucent blink and shifting reflection
    float a=(u-.2414f)/.0223f,b=(v-.376f)/.0398f;
    if(sq(a)+sq(b)<1.23){
     float ph=ss(.317,.355,t)*ss(.408,.354,t);
     float lid=ss(1.0f,.81f,sq(a)+sq(b))*ss(a-.17f,a+.085f,ph*2.57f-1.37f+b*.22f);
     c=mix(c,RGB{131,138,139},lid*.30f);
     float d=sq(a+.20f+.13f*p)+sq(b+.40f-.056f*p);
     c=c+RGB{201,213,228}*(ss(.016f,.003f,d)*(1-ph));
    }
    c=c*(.994f+.024f*sin(t*3.35f));
   }
   if(j==2&&y>.86f&&x<.81f)c=c+RGB{22,14,0}*((noise(x*25-4*t,530*y+t*5)-.5f)*ss(.87,.95,y));
   if(j==3&&y<.48f)c=mix(c,RGB{248,233,219},.16f*fb(u*6.3f+t*.64f,v*14.1f)*ss(.48f,.34f,y));
   if(heat)c=steam(c,x,y,t,j);
   if(pen){
    float du=.00122f,dv=.00233f;
    RGB l=im.sample(u-du,v)-im.sample(u+du,v),k=im.sample(u,v-dv)-im.sample(u,v+dv);
    float edge=min(1.f,(abs(l.r)+abs(l.g)+abs(k.r)+abs(k.g))*.003f);
    c=mix(c,RGB{5,26,52}+RGB{17,36,51}*y+RGB{170,190,213}*edge,ss(8.f,5.f,float(f-s.start)));
   }
   if(j==6||j==16)c=c*(.81f+.15f*ss(0,.86f,y)+.16f*ss(110,238,c.r)*(.39f+p));
   if(j==13||j==18||j==21)c=rays(c,x,y,t);
   if(j==20&&v<.52)c=lake(c,x*.68f,y,t);
   if(glint){
    float l=ss(152,254,max(c.r,c.g)),d=x+.115f*y-.21f-p*.63f;
    c=c+RGB{25,23,19}*(l*ss(.162f,.005f,abs(d)));
   }
   if(j==19)c=c*(.92f+.23f*noise(x*41+t*1.5f,y*23+t*6.f));
   if(j==32)c=mix(c,RGB{219,222,184},ss(.463f,.338f,y)*.57f);
   if(j==27)c=mix(c,RGB{255,215,163},ss(.448f,.348f,y)*.30f);
   if(j==37&&y>.435f)c=haze(c,x,y,t,p);
   if(!hero&&j!=1&&y<.47f){
    float a=ss(.47f,.27f,y)*(.86f+.14f*ss(0,.22f,y));
    if(s.dark)c=mix(c,RGB{254,238,212},a*.110f);
    else c=c*(1.f-a*(.085f+.36f*ss(60,220,c.g)));
   }
   float vign=1-.095f*(sq(x-.5f)+sq(y-.45f));
   float grain=1.85f*(hash2(w+f*11,h+f*197)-.5f);
   c=c*vign+RGB{grain,grain,grain};
   pixels[h*W+w]=pack(c);
  }
 }
 auto surface=cairo_image_surface_create_for_data((unsigned char*)pixels,CAIRO_FORMAT_RGB24,W,H,4*W);
 auto cr=cairo_create(surface);
 if(hero)riders(cr,cam,st);
 air(cr,j,t,p);
 if(s.fx=="wings"){
  for(int i=0;i<24;i++){
   float u=hash1(9+811*i),z=hash1(16+41*i),q=hash1(90+26*i);
   float phase=t*19+u*44;
   float x=u*2100-100+121*t+24*sin(13*q+6*t),y=825-245*t+257*z+33*sin(8*t+53*q);
   float a=(5+12*z)*(.22f+.78f*abs(cos(phase)));
   for(int l:{-1,1})ellipse(cr,x+l*a*.64f,y,a,.52f*(5+11*z),l*.66f+sin(phase)*.33f,{1,.973f,.76f},.9f);
  }
 }
 if(s.fx=="wood"||s.id=="V120"||s.id=="V160"||s.id=="V261"){
  float u=sin(PI*p);flare(cr,570+776*p,660-55*u,103,u*.42);
 }
 if(s.id=="V360"||s.id=="V071"||s.id=="V370"||s.id=="V031"||s.id=="V110"||s.id=="V400"||s.id=="M2"){
  for(int i=0;i<5;i++)bird(cr,1830-i*69-380*t,472+i*18+28*sin(i*36+t*2.3),19+hash1(i)*15,9*t+i*12,.52,.079,s.id=="V110",.85);
 }
 captions(cr,idx);
 cairo_destroy(cr);cairo_surface_destroy(surface);
}
int main(int argc,char** argv){
 setup();
 vector<int> frames;
 if(argc==1){for(int i=0;i<5400;i++)frames.push_back(i);}
 else if(string(argv[1])=="board"){for(auto &s:shots)frames.push_back((s.start+s.end)/2);}
 else for(int i=1;i<argc;i++)frames.push_back(atoi(argv[i]));
 for(int k=0;k<(int)frames.size();k+=8){
  vector<thread> jobs;vector<vector<byte4>> buf(min(8,(int)frames.size()-k),vector<byte4>(W*H));
  for(int i=0;i<(int)buf.size();i++)jobs.emplace_back([&,i](){render(frames[k+i],buf[i].data());});
  for(int i=0;i<(int)buf.size();i++){jobs[i].join();if(fwrite(buf[i].data(),4,W*H,stdout)!=W*H)return 4;}
 }
 return 0;
}
