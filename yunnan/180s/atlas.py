from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as pdf
from reportlab.lib.colors import HexColor
from pathlib import Path
import csv,sys,math,json
for fn,ff,i in [('song','Supplemental/Songti',4),('hei','STHeiti Light',1),('med','STHeiti Medium',1)]:
 pdf.registerFont(TTFont(fn,'/System/Library/Fonts/'+ff+'.ttc',subfontIndex=i))
W,H=1060,842
ink='#092f2f';teal='#00655e';pap='#faf7ee';terra='#ae3b1c';soft='#395f5d';rule='#c7cbbd';mint='#a2e1d6'
r=list(csv.DictReader(open('work/index.csv',encoding='utf-8-sig')))
def start(k):return int(r[k]['起始帧'])
def at(k):
 f=start(k) if k<len(r) else 5400
 return f'{f//1800:02d}:{f//30%60:02d}'+('.5' if f%30 else '')
groups=[i for i,x in enumerate(r) if x['类别']=='州市']+[146]
cv=canvas.Canvas('Yunnan.pdf',pagesize=(W,H),pageCompression=1)
cv.setTitle('这里是云南  /  三分钟分镜索引')
cv.setAuthor('YUNNAN');cv.setCreator('Yunnan Film Atlas');cv.setSubject('16 个州市 / 129 个县级行政区 / 成片逐镜索引')
def txt(x,y,s,font='hei',size=12,col=ink,right=False,limit=2000):
 while pdf.stringWidth(s,font,size)>limit:size-=.1
 cv.setFont(font,size)
 cv.setFillColor(HexColor(col))
 assert size>=8.5,(size,s)
 assert (x+pdf.stringWidth(s,font,size)<=W-23 if not right else x-pdf.stringWidth(s,font,size)>23),s
 (cv.drawRightString if right else cv.drawString)(x,H-y,s)
def box(x,y,w,h,col):
 cv.setFillColor(HexColor(col));cv.rect(x,H-y-h,w,h,stroke=0,fill=1)
def frame(k,x,y,w):
 fn=Path('thumbs')/('%03d.jpg'%(k+1))
 cv.drawImage(str(fn),x,H-y-w*9/16,width=w,height=w*9/16)
def mark(n,title):
 cv.bookmarkPage(str(n));cv.addOutlineEntry(title,str(n),level=0)
def go(k,x1,y1,x2,y2):
 cv.linkAbsolute('转到章节',str(k),(x1,H-y2,x2,H-y1),thickness=0)
def footer(n):
 box(40,796,980,1,rule)
 txt(40,821,'这里是云南     /     分镜索引', 'med',12,teal)
 txt(250,821,'点击返回目录','hei',11,soft);go(0,32,800,335,836)
 txt(1020,821,f'YUNNAN       /       {n:02d}     OF     17','Helvetica-Bold',11,teal,True)
def times(i,j):return at(i)+'  —  '+at(j)
mark(0,'目录')
box(0,0,W,H,ink)
frame(0,449,0,611)
txt(42,58,'Y U N N A N      /      F I L M   A T L A S','Helvetica-Bold',13,mint)
txt(38,154,'这里是云南','song',66,pap)
txt(43,205,'三分钟分镜索引','hei',24,pap)
txt(43,260,'16 个州市    /    129 个县级行政区','hei',17,mint)
txt(43,294,'03:00      /      148 SHOTS      /      30 FPS','Helvetica-Bold',13,mint)
box(40,366,980,1,soft)
txt(42,397,'选择州市查看成片画面和入点','med',17,pap)
txt(1018,397,'分秒计时，末尾的 .5 表示半秒。','hei',13,mint,True)
for j,a in enumerate(groups[:-1]):
 x=42+(j//8)*503;y=443+40*(j%8);b=groups[j+1]
 txt(x,y,'%02d'%(j+1),'Helvetica-Bold',13,mint)
 txt(x+39,y,r[a]['所属州市'],'song',19.5,pap)
 txt(x+329,y,f'{b-a-1} 个县级镜头','hei',12,mint,True)
 txt(x+464,y,at(a),'Helvetica-Bold',16,pap,True)
 box(x,y+12,464,.48,soft)
 go(j+1,x-2,y-24,x+475,y+14)
txt(42,794,'片头  00:00    洱海骑行                                  尾声  02:55    苍山明月    /    02:57    回到洱海','hei',14,pap)
txt(1015,795,'AI 概念画面与程序动画，非现场实拍。','hei',12,mint,True)
cv.showPage()
lines=[
'从鲜花饼的酥皮到斗南的玫瑰，再翻过东川层层起伏的红土地。',
'乌蒙云海散开，露出红苹果、青花椒和一碗凝住的蔗糖。',
'从蒸饵丝的热气，走进罗平花田和会泽鹤群。',
'峰林入水，三七结果，穿过坝美的水洞，露珠停在普者黑的荷叶上。',
'从滇越铁路到哈尼梯田，金属、陶土和水面依次接住光。',
'潜入抚仙湖，再从星云湖渔网的弧线回到岸上。',
'象群走过草坡，景洪灯火亮起，茶饼的圆弧又连上雨林的树冠。',
'循着茶马古道，经过茶园和傣寨，最后看一滴露水里的景迈山。',
'一片叶子泡出一盏滇红。镜头掠过镇康的琴弦，转向翁丁的茅草屋。',
'从孔雀羽毛、金塔到翡翠，最后把视线交给枝头的犀鸟。',
'高黎贡山的雾气接上热海的水汽，黄龙玉与咖啡果依次透出暖光。',
'火把连成一线，接到彝绣的针脚，再沿元谋土林走进禄丰的远古世界。',
'三塔从线稿中显色。靛蓝、银丝和木纹之后，是无量山的冬樱。',
'古城入夜，程海映天，从泸沽湖一轮红日切向玉龙雪山。',
'隔着峡谷看一座吊桥，再跟着怒江绕过丙中洛。',
'从青稞麦芒到滇金丝猴的银须，越过纳帕海，迎来梅里雪山的第一束光。']
for ix,a in enumerate(groups[:-1]):
 b=groups[ix+1];name=r[a]['所属州市'];n=b-a;page=ix+1
 mark(page,name);box(0,0,W,H,pap)
 txt(40,40,'Y U N N A N      /      '+r[a]['英文题字'].split(' · ')[0],'Helvetica-Bold',12,teal)
 txt(1019,40,f'{page:02d}    /    16','Helvetica-Bold',13,terra,True)
 txt(38,94,name,'song',41,ink)
 txt(1018,91,times(a,b),'Helvetica-Bold',24,teal,True)
 txt(40,128,lines[ix],'hei',15,soft)
 txt(1019,127,f'州市开篇  1 镜     /     县级  {n-1} 镜','med',13,soft,True)
 box(40,147,980,1,rule)
 cols=4 if n>9 else 3 if n>4 else 2; nr=math.ceil(n/cols)
 gap=16 if cols==4 else 23
 w=min((980-gap*(cols-1))/cols,((612/nr)-43)*16/9)
 x0=(W-w*cols-gap*(cols-1))/2
 ht=w*9/16
 pitch=min(616/nr,ht+63)
 y0=166+(610-(nr-1)*pitch-ht-42)*.38
 for h,k in enumerate(range(a,b)):
  x=x0+h%cols*(w+gap);y=y0+h//cols*pitch
  frame(k,x,y,w)
  unit=r[k]['行政区全称'] if k!=a else '州市开篇'
  topic=r[k]['特色']
  txt(x,y+ht+18,unit,'med',14.5 if cols<4 else 13.3,teal if k==a else ink,False,w-52)
  txt(x+w,y+ht+18,at(k),'Helvetica-Bold',11.6,terra,True)
  txt(x,y+ht+36,topic,'hei',13,soft)
  txt(x+w,y+ht+36,'#%03d'%(k+1),'Helvetica',10.5,soft,True)
  assert y+ht+36<794,(y+ht+36,name)
 footer(page);cv.showPage()
mark(17,'收尾与说明');box(0,0,W,H,pap)
txt(40,44,'Y U N N A N      /      E P I L O G U E','Helvetica-Bold',12,teal)
txt(40,110,'从苍山月色回到洱海','song',41,ink)
txt(1018,109,'02:55  —  03:00','Helvetica-Bold',22,teal,True)
for j in range(2):
 x=40+500*j;frame(146+j,x,151,480)
 txt(x,454,['这里是   /   苍山明月','云南   /   洱海岸线'][j],'song',20)
 txt(x+480,453,at(146+j),'Helvetica-Bold',15,terra,True)
box(40,494,980,1,rule)
txt(40,539,'怎么查找家乡','song',24)
txt(40,577,'在目录选择州市，或搜索县市区全称。图片右下方标明镜号和入点。','hei',14,soft)
txt(40,605,'例如 01:14.5 是澄江入点，即 74 秒加 15 帧。逐帧出入点见工程内的 index.csv。','hei',14,soft)
txt(40,645,'每张图都取自成片相应镜头的中段。建筑、地形和民俗细节均作了艺术化处理。','hei',14,soft)
txt(40,674,'地名按县级行政区划统计，另列 16 个州市的开篇镜头。开发区和景区不重复计数。','hei',14,soft)
txt(40,738,'核对资料','med',14,teal)
for x,label,url in [(153,'云南省行政区划 · 2026','https://www.xzqh.org/show/china/53/2026.html'),(416,'云南省民宗委 · 民族自治地方一览表','https://mzzj.yn.gov.cn/html/2015/dashiji_0626/9530.html'),(790,'原片风格参考 · X','https://x.com/Yj0029/status/2132316768463184161')]:
 txt(x,738,label,'hei',13,terra);width=pdf.stringWidth(label,'hei',13);box(x,744,width,.6,terra);cv.linkURL(url,(x,H-750,x+width,H-716),relative=0,thickness=0)
footer(17);cv.showPage();cv.save()
