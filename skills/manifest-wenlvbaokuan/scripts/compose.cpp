// Adapted from the Yunnan project, VR-Jobs/GPT6.3Astra-AI-WenLv, e88ff3e.
#include <stdexcept>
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
  string name="assets/"+id+".png";
  auto im=cairo_image_surface_create_from_png(name.c_str());
  if(cairo_surface_status(im)){cerr<<"Plate missing: "<<name;exit(1);}
  w=cairo_image_surface_get_width(im);h=cairo_image_surface_get_height(im);
  auto *data=(byte4*)cairo_image_surface_get_data(im);
  if(w<16||h<9||fabs(double(w)/h-16./9)>.01)throw runtime_error(name+": expect 16:9");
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
struct Shot {int start,end,kind,dark;string id,zh,en,fx;float crest;bool video=false;};
vector<Shot> shots;
FT_Library engine;
FT_Face zhface,enface;
cairo_font_face_t *song,*din;
void setup(){
 for(int y=0;y<256;y++)for(int x=0;x<256;x++)lattice[y][x]=hash2(x,y);
 ifstream file("shots.tsv");string row;
 while(getline(file,row)){
  if(row.empty())continue;
  stringstream line(row);Shot s;string frame,crest;
  getline(line,frame,'\t');getline(line,s.id,'\t');getline(line,crest,'\t');getline(line,s.zh,'\t');getline(line,s.en,'\t');getline(line,s.fx,'\t');
  string d,k;getline(line,d,'\t');getline(line,k,'\t');s.dark=stoi(d);s.kind=stoi(k);
  s.start=stoi(frame);s.crest=stof(crest);s.end=0;
  if(!shots.empty())shots.back().end=s.start;
  s.video=s.id.find('.')!=string::npos;
  shots.push_back(s);
 }
 if(shots.empty())exit(2);
 ifstream count("frames.txt");count>>shots.back().end;
 if(FT_Init_FreeType(&engine)||FT_New_Face(engine,getenv("ZH_FONT"),atoi(getenv("FONT_INDEX")),&zhface)||
 FT_New_Face(engine,getenv("EN_FONT"),0,&enface)){cerr<<"Missing typeface\n";exit(3);}
 song=cairo_ft_font_face_create_for_ft_face(zhface,FT_LOAD_NO_HINTING);
 din=cairo_ft_font_face_create_for_ft_face(enface,FT_LOAD_NO_HINTING);
}
void lineText(cairo_t *cr,const string& text,cairo_font_face_t *face,double size,double space,double cx,double cy,bool dark){
 cairo_set_font_face(cr,face);cairo_set_font_size(cr,size);
 double x=0,lo=1e6,hi=-1e6,y0=1e6,y1=-1e6;vector<pair<double,string>> chars;
 for(size_t i=0;i<text.size();){
  unsigned char b=text[i];int len=b<128?1:b<224?2:b<240?3:4;string c=text.substr(i,len);i+=len;
  cairo_text_extents_t e;cairo_text_extents(cr,c.c_str(),&e);
  if(c!=" "){
   lo=min(lo,x+e.x_bearing);hi=max(hi,x+e.x_bearing+e.width);y0=min(y0,e.y_bearing);y1=max(y1,e.y_bearing+e.height);
   chars.emplace_back(x+(c=="·"&&face==song?size*.24-e.x_bearing-e.width*.5:0.),c);
  }
  x+=c==" "?(face==song?size*.215:size*.205):c=="·"&&face==song?size*.48:e.x_advance+space;
 }
 if(hi-lo>1660){double k=1650/(hi-lo);lineText(cr,text,face,size*k,space*k,cx,cy,dark);return;}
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
 auto &s=shots[j];bool hero=s.kind==2, ch=s.kind==1;double x=960;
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
void air(cairo_t *cr,const string& fx,float t){
 if(fx=="gulls")for(int i=0;i<7;i++){
  float phase=t*(9+hash1(i)*3)+i*1.53;
  bird(cr,1050-272*t+(i-3)*87,566+65*hash1(i+20)+20*sin(t*2+i),28+32*hash1(i+30),phase,.47,.06,true,.96);
 }
 if(fx=="snow"||fx=="sparks"||fx=="flower"){
  bool fire=fx=="sparks", bloom=fx=="flower";
  for(int i=0;i<(bloom?17:150);i++){
   float a=hash1(41*i+7),z=hash1(73*i+12),b=hash1(17*i+4);
   float x=frac(a+t*.054)*2120-100+25*sin(t*4+i),y=frac(b+t*(fire?-.35:.22)*(.4+z))*1100;
   if(y<426&&x>300&&x<1620)continue;
   float r=(.45+z*z)*(bloom?12:3);
   RGB c=fire?RGB{1,.51,.12}:bloom?RGB{1,.65,.66}:RGB{1,1,.98};
   if(fire)flare(cr,x,y,5*r,.29,c);
   ellipse(cr,x,y,r,r*(.23+.54*abs(sin(t*3+i))),t*3+i,c,.66);
  }
 }
}
struct Camera{
 float scale,dx,crest;
 Camera(int idx,float p,float t,bool hero){
  auto &s=shots[idx];crest=s.crest;
  if(hero){scale=1.06f+.026f*tanhf(t*.53);dx=.006*tanhf(t*.63);}
  else{
   float u=p+.04*sin(2*PI*p);
   scale=1.04f+(s.kind==1?.08f:.049f)*(idx%4<2?u:1-u);
   dx=.022f*(u-.5f)*(idx%2?1:-1);
  }
  scale=max(scale,max(.469f/crest,.533f/(1-crest)));
 }
 float u(float x)const{return (x-.5f)/scale+.5f+dx;}
 float v(float y)const{return (y-.468f)/scale+crest;}
};
inline RGB steam(RGB c,float x,float y,float t,int j){
 if(y>.82f)return c;
 float h=fb(x*5.5f+18,y*4.2f+t*.62f);
 float w=fb(17*x+h*3.1f-.9f*t,y*6+t*2.85f);
 float a=(ss(.47f,.9f,w)*.23f+ss(.66f,.9f,h)*.084f)*ss(.8f,.42f,y)*ss(-.13f,.47f,y);
 return mix(c,RGB{249,235,215},a*(j==13?.72f:1.f));
}
void render(int idx,int f,Picture* im,byte4 *pixels){
 auto &s=shots[idx];bool hero=idx==0||idx==int(shots.size())-1;
 float t=(idx==int(shots.size())-1?f-s.end:f-s.start)/30.f,p=(f-s.start)/float(s.end-s.start-1);
 Camera cam(idx,p,t,hero);
 vector<float> xs(W);
 for(int i=0;i<W;i++)xs[i]=cam.u((i+.5)/W);
 bool fog=s.fx=="mist", heat=s.fx=="steam",glint=s.fx=="glint",lamp=s.fx=="light",water=s.fx=="water",falls=s.fx=="drops";
 for(int h=0;h<H;h++){
  float y=(h+.5f)/H, v=cam.v(y);
  for(int w=0;w<W;w++){
   float x=(w+.5f)/W,u=xs[w];float vv=v;
   RGB c=im?im->sample(u,vv):unpack(pixels[h*W+w]);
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
   if(falls&&y>.485f){
    float a=noise(113*x,25*y-13*t);
    c=c*(1+.37f*(a-.5f)*ss(100,240,c.r));
   }
   if(heat)c=steam(c,x,y,t,0);
   if(glint){
    float l=ss(152,254,max(c.r,c.g)),d=x+.115f*y-.21f-p*.63f;
    c=c+RGB{25,23,19}*(l*ss(.162f,.005f,abs(d)));
   }
   if(y<.47f){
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
 air(cr,s.fx,t);
 captions(cr,idx);
 cairo_destroy(cr);cairo_surface_destroy(surface);
}
int main(){
 setup();
 for(int i=0;i<(int)shots.size();i++){
  auto &s=shots[i];
  unique_ptr<Picture> im;
  FILE *pipe=nullptr;
  if(s.video){
   if(s.id.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-")!=string::npos||s.id.find("..")!=string::npos)return 9;
   int offset=i==0?shots.back().end-shots.back().start:0;
   string cmd="ffmpeg -nostdin -loglevel error -i assets/"+s.id+" -vf fps=30,trim=start_frame="+to_string(offset)+",scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080 -frames:v "+to_string(s.end-s.start)+" -pix_fmt bgr0 -f rawvideo -";
   pipe=popen(cmd.c_str(),"r"); if(!pipe)return 7;
  }else im=make_unique<Picture>(s.id);
  for(int k=s.start;k<s.end;k+=4){
   vector<thread> jobs;vector<vector<byte4>> buf(min(4,s.end-k),vector<byte4>(W*H));
   if(pipe)for(auto &b:buf)if(fread(b.data(),4,W*H,pipe)!=W*H){cerr<<s.id<<": clip too short or decode failed\n";pclose(pipe);return 8;}
   for(int n=0;n<(int)buf.size();n++)jobs.emplace_back([&,n](){render(i,k+n,im.get(),buf[n].data());});
   for(int n=0;n<(int)buf.size();n++){jobs[n].join();if(fwrite(buf[n].data(),4,W*H,stdout)!=W*H)return 4;}
  }
  if(pipe&&pclose(pipe))return 6;
 }
}
