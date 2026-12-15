// Riders follow a measured spline in the plate coordinate system. The crank
// phase drives each knee, and a second projection casts the late-day shadow.
void cyclist(cairo_t *cr,const Camera &cam,float x,float phase,RGB jersey,float size){
 static const float ys[]={718,672,632,597,566,543,523,508,497,491,490,494,503,519,537,562,592,628,666,714};
 float f=(x-110)/75.f;int k=clamp(int(f),1,17);float t=f-k;
 float a=ys[k],b=ys[k+1],m=(b-ys[k-1])*.5,n=(ys[k+2]-a)*.5;
 float y=a+t*(m+t*(3*(b-a)-2*m-n+t*(2*(a-b)+m+n)));
 float slope=(m+t*(6*(b-a)-4*m-2*n+t*(6*(a-b)+3*m+3*n)))/75;
 float X=W*((x/1671-.5-cam.panX)*cam.scale+.50),Y=H*((y/940-cam.crest-cam.panY)*cam.scale+cam.top);
 float scale=size*cam.scale;
 float lit=.77f+.23f*noise(x/34,y/71);
 for(int sh=1;sh>=0;sh--){
  cairo_save(cr);cairo_translate(cr,X,Y+2);
  cairo_matrix_t mat;cairo_matrix_init(&mat,scale,scale*slope,scale*(sh?1.24:.03),scale*(sh?-1.46:.84),0,0);
  cairo_transform(cr,&mat);
  cairo_set_line_cap(cr,CAIRO_LINE_CAP_ROUND);
  if(sh)cairo_push_group(cr);
  RGB tire={.11,.098,.083},navy={.06,.09,.15},skin={.80,.52,.33},white={.95,.96,.91},sun={1,.74,.47};
  auto col=[&](RGB c){if(sh)cairo_set_source_rgb(cr,.043,.05,.057);else cairo_set_source_rgb(cr,c.r*lit,c.g*lit,c.b*lit);};
  auto line=[&](float u,float v,float w,float z,float l,RGB c){col(c);cairo_set_line_width(cr,l);cairo_move_to(cr,u,v);cairo_line_to(cr,w,z);cairo_stroke(cr);};
  for(float u:{-9.f,9.f}){
   col(tire);cairo_arc(cr,u,-5.1,5.1,0,PI*2);cairo_set_line_width(cr,1.63);cairo_stroke(cr);
   if(!sh){col(sun);cairo_arc(cr,u,-5.1,4.28,-1.41,-.28);cairo_set_line_width(cr,.63);cairo_stroke(cr);}
  }
  line(-9,-5,-2,-13,1.08,tire);line(-9,-5,0,-5,1.2,navy);line(-2,-12,6,-12,1.43,tire);
  line(0,-5,6,-12,1.17,jersey);line(-2,-12,0,-5,1.04,navy);line(9,-5,6,-15,1.2,tire);
  for(int side:{1,-1}){
   float px=2.56f*cos(phase)*side,py=-5.2f+2.73f*sin(phase)*side;
   float knee=2.69f+px*.61f+(-5-py)*.65f;
   line(-3,-14,knee,-10+py*.31,3.25,navy);
   line(knee,-10+py*.31,px,py,1.82,side>0?navy:skin);line(px-.67,py,px+1.62,py,1.4,tire);
  }
  float h=-21.6+.64*sin(phase*2);
  line(-3,-14.37,2,h+2,5.9,jersey);line(1.96,h+1,4.5,h-1,2.74,skin);
  line(1.2,h+2,3.83,-15.54,2.42,jersey);line(3.83,-15.54,7.2,-14.5,1.68,skin);
  line(4,h-1,5,h-2,4.1,tire);line(3.9,h-3.4,5.84,h-3.16,3.35,white);
  if(sh){cairo_pop_group_to_source(cr);cairo_paint_with_alpha(cr,.30);}
  cairo_restore(cr);
 }
}
void riders(cairo_t *cr,const Camera &cam,float s){
 cyclist(cr,cam,368+51*s,7.67*s,{1,.064,.042},1.19);
 cyclist(cr,cam,833+65*s,8.4*s+.52,{.998,.980,.88},1.20);
 cyclist(cr,cam,1348+49*s,6.5*s+.87,{1,.64,.058},1.09);
}
